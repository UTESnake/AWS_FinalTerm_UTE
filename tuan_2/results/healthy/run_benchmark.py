#!/usr/bin/env python3
"""
Week 2 Experimental Benchmark: Apache Cassandra (RF=3) vs Amazon DynamoDB
Measures write/read latency distributions (p50, p95, p99, mean) and availability/consistency
across CL=ONE, CL=QUORUM, CL=ALL and DynamoDB (PutItem, Eventual Read, Strong Read).
"""
import argparse
import csv
import hashlib
import json
import statistics
import time
import uuid
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError
from cassandra import ConsistencyLevel
from cassandra.cluster import Cluster, NoHostAvailable
from cassandra.policies import DCAwareRoundRobinPolicy
from cassandra.query import SimpleStatement

CL_MAP = {
    "ONE": ConsistencyLevel.ONE,
    "QUORUM": ConsistencyLevel.QUORUM,
    "ALL": ConsistencyLevel.ALL,
}


def percentile(sorted_vals, pct):
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def summarize(latencies, total_ops, ok_ops, err_ops, wall_s, system, phase, operation, consistency, notes=""):
    s = sorted(latencies)
    return {
        "system": system,
        "phase": phase,
        "operation": operation,
        "consistency_level": consistency,
        "total_ops": total_ops,
        "success_ops": ok_ops,
        "error_ops": err_ops,
        "availability_pct": round((ok_ops / total_ops) * 100.0, 2) if total_ops else 0.0,
        "wall_time_s": round(wall_s, 3),
        "throughput_ops_s": round(ok_ops / wall_s, 2) if wall_s > 0 else 0.0,
        "min_ms": round(s[0], 3) if s else 0.0,
        "mean_ms": round(statistics.mean(s), 3) if s else 0.0,
        "p50_ms": round(percentile(s, 50), 3),
        "p95_ms": round(percentile(s, 95), 3),
        "p99_ms": round(percentile(s, 99), 3),
        "max_ms": round(s[-1], 3) if s else 0.0,
        "notes": notes,
    }


def make_payload(seq: int, size_bytes: int = 1024) -> tuple[str, str]:
    prefix = f"event-{seq:06d}-"
    pad_len = max(0, size_bytes - len(prefix))
    payload = prefix + ("x" * pad_len)
    checksum = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return payload, checksum


def setup_cassandra_schema(session):
    session.execute(
        """
        CREATE KEYSPACE IF NOT EXISTS eventlog
        WITH replication = {'class': 'NetworkTopologyStrategy', 'dc1': 3}
        AND durable_writes = true
        """
    )
    session.execute(
        """
        CREATE TABLE IF NOT EXISTS eventlog.events_by_stream_day (
            tenant_id      text,
            stream_id      text,
            event_date     date,
            event_time     timestamp,
            event_id       timeuuid,
            event_type     text,
            source_host    text,
            severity       text,
            payload_bytes  int,
            payload        text,
            checksum       text,
            schema_version int,
            PRIMARY KEY ((tenant_id, stream_id, event_date), event_time, event_id)
        ) WITH CLUSTERING ORDER BY (event_time DESC, event_id DESC)
          AND compaction = {
              'class': 'org.apache.cassandra.db.compaction.TimeWindowCompactionStrategy',
              'compaction_window_unit': 'DAYS',
              'compaction_window_size': '1'
          }
          AND gc_grace_seconds = 86400
        """
    )


def run_cassandra_bench(session, phase: str, cl_name: str, count: int, raw_rows: list):
    cl = CL_MAP[cl_name]
    insert_cql = session.prepare(
        """
        INSERT INTO eventlog.events_by_stream_day (
            tenant_id, stream_id, event_date, event_time, event_id,
            event_type, source_host, severity, payload_bytes, payload, checksum, schema_version
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
    )
    insert_cql.consistency_level = cl

    select_cql = session.prepare(
        """
        SELECT tenant_id, stream_id, event_date, event_time, event_id, checksum
        FROM eventlog.events_by_stream_day
        WHERE tenant_id = ? AND stream_id = ? AND event_date = ?
        LIMIT 10
        """
    )
    select_cql.consistency_level = cl

    today = datetime.now(timezone.utc).date()
    write_lats = []
    w_ok = 0
    w_err = 0
    last_err = ""
    t_start = time.perf_counter()
    for i in range(count):
        now = datetime.now(timezone.utc)
        eid = uuid.uuid1()
        stream = f"stream-{i % 10:02d}"
        payload, csum = make_payload(i, 1024)
        t0 = time.perf_counter()
        try:
            session.execute(
                insert_cql,
                ("tenant-01", stream, today, now, eid, "USER_ACTION", "driver-node", "INFO", len(payload), payload, csum, 1),
            )
            dt = (time.perf_counter() - t0) * 1000.0
            write_lats.append(dt)
            w_ok += 1
            raw_rows.append(["Cassandra", phase, "WRITE", cl_name, i, round(dt, 3), "OK", ""])
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            w_err += 1
            last_err = type(exc).__name__
            raw_rows.append(["Cassandra", phase, "WRITE", cl_name, i, round(dt, 3), "ERR", last_err])
    w_wall = time.perf_counter() - t_start

    read_lats = []
    r_ok = 0
    r_err = 0
    r_last_err = ""
    t_start = time.perf_counter()
    for i in range(count):
        stream = f"stream-{i % 10:02d}"
        t0 = time.perf_counter()
        try:
            list(session.execute(select_cql, ("tenant-01", stream, today)))
            dt = (time.perf_counter() - t0) * 1000.0
            read_lats.append(dt)
            r_ok += 1
            raw_rows.append(["Cassandra", phase, "READ", cl_name, i, round(dt, 3), "OK", ""])
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            r_err += 1
            r_last_err = type(exc).__name__
            raw_rows.append(["Cassandra", phase, "READ", cl_name, i, round(dt, 3), "ERR", r_last_err])
    r_wall = time.perf_counter() - t_start

    return [
        summarize(write_lats, count, w_ok, w_err, w_wall, "Cassandra", phase, "WRITE", cl_name, last_err),
        summarize(read_lats, count, r_ok, r_err, r_wall, "Cassandra", phase, "READ", cl_name, r_last_err),
    ]


def run_dynamodb_bench(table_name: str, region: str, count: int, raw_rows: list):
    ddb = boto3.client("dynamodb", region_name=region)
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    write_lats = []
    w_ok = 0
    w_err = 0
    keys_written = []
    t_start = time.perf_counter()
    for i in range(count):
        stream = f"stream-{i % 10:02d}"
        ts_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        eid = str(uuid.uuid4())
        pk = f"TENANT#tenant-01#STREAM#{stream}#DATE#{today_str}"
        sk = f"TS#{ts_iso}#EVENT#{eid}"
        payload, csum = make_payload(i, 1024)
        t0 = time.perf_counter()
        try:
            ddb.put_item(
                TableName=table_name,
                Item={
                    "pk": {"S": pk},
                    "sk": {"S": sk},
                    "event_type": {"S": "USER_ACTION"},
                    "source_host": {"S": "driver-node"},
                    "severity": {"S": "INFO"},
                    "payload_bytes": {"N": str(len(payload))},
                    "payload": {"S": payload},
                    "checksum": {"S": csum},
                    "schema_version": {"N": "1"},
                },
            )
            dt = (time.perf_counter() - t0) * 1000.0
            write_lats.append(dt)
            w_ok += 1
            keys_written.append(pk)
            raw_rows.append(["DynamoDB", "baseline_managed", "WRITE", "QUORUM_MANAGED", i, round(dt, 3), "OK", ""])
        except ClientError as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            w_err += 1
            raw_rows.append(["DynamoDB", "baseline_managed", "WRITE", "QUORUM_MANAGED", i, round(dt, 3), "ERR", str(exc)])
    w_wall = time.perf_counter() - t_start

    summaries = [
        summarize(write_lats, count, w_ok, w_err, w_wall, "DynamoDB", "baseline_managed", "WRITE", "QUORUM_MANAGED", "AWS managed quorum PutItem")
    ]

    for strong in (False, True):
        mode = "STRONG_READ" if strong else "EVENTUAL_READ"
        read_lats = []
        r_ok = 0
        r_err = 0
        t_start = time.perf_counter()
        for i in range(count):
            stream = f"stream-{i % 10:02d}"
            pk = f"TENANT#tenant-01#STREAM#{stream}#DATE#{today_str}"
            t0 = time.perf_counter()
            try:
                ddb.query(
                    TableName=table_name,
                    KeyConditionExpression="pk = :pk",
                    ExpressionAttributeValues={":pk": {"S": pk}},
                    ScanIndexForward=False,
                    Limit=10,
                    ConsistentRead=strong,
                )
                dt = (time.perf_counter() - t0) * 1000.0
                read_lats.append(dt)
                r_ok += 1
                raw_rows.append(["DynamoDB", "baseline_managed", "READ", mode, i, round(dt, 3), "OK", ""])
            except ClientError as exc:
                dt = (time.perf_counter() - t0) * 1000.0
                r_err += 1
                raw_rows.append(["DynamoDB", "baseline_managed", "READ", mode, i, round(dt, 3), "ERR", str(exc)])
        r_wall = time.perf_counter() - t_start
        summaries.append(
            summarize(read_lats, count, r_ok, r_err, r_wall, "DynamoDB", "baseline_managed", "READ", mode, f"ConsistentRead={strong}")
        )

    return summaries


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nodes", required=True, help="Comma-separated Cassandra node IPs")
    parser.add_argument("--table", required=True, help="DynamoDB table name")
    parser.add_argument("--region", default="us-east-1")
    parser.add_argument("--phase", default="healthy_3_nodes", help="healthy_3_nodes or degraded_2_nodes or dynamodb_only")
    parser.add_argument("--count", type=int, default=300)
    parser.add_argument("--out-prefix", default="/opt/benchmark/results")
    args = parser.parse_args()

    node_ips = [x.strip() for x in args.nodes.split(",") if x.strip()]
    raw_rows = []
    summaries = []

    if args.phase != "dynamodb_only":
        cluster = Cluster(
            contact_points=node_ips,
            load_balancing_policy=DCAwareRoundRobinPolicy(local_dc="dc1"),
            protocol_version=4,
            connect_timeout=10,
        )
        session = cluster.connect()
        if args.phase == "healthy_3_nodes":
            setup_cassandra_schema(session)
        for cl_name in ("ONE", "QUORUM", "ALL"):
            summaries.extend(run_cassandra_bench(session, args.phase, cl_name, args.count, raw_rows))
        cluster.shutdown()

    if args.phase in ("healthy_3_nodes", "dynamodb_only"):
        summaries.extend(run_dynamodb_bench(args.table, args.region, args.count, raw_rows))

    summary_csv = f"{args.out_prefix}_{args.phase}_summary.csv"
    raw_csv = f"{args.out_prefix}_{args.phase}_raw.csv"
    with open(summary_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0].keys()))
        writer.writeheader()
        writer.writerows(summaries)

    with open(raw_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["system", "phase", "operation", "consistency_level", "seq", "latency_ms", "status", "error"])
        writer.writerows(raw_rows)

    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
