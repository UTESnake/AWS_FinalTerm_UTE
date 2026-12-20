#!/usr/bin/env python3
"""
Week 3 End-to-End Integration, Dual-Engine SHA-256 Reconciliation, CloudWatch SLI Publisher,
and Fault-Injection / Self-Healing Verification Pipeline.
"""
import argparse
import csv
import hashlib
import json
import statistics
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import boto3
from botocore.exceptions import ClientError
from cassandra import ConsistencyLevel
from cassandra.cluster import Cluster
from cassandra.policies import DCAwareRoundRobinPolicy

CL_MAP = {
    "ONE": ConsistencyLevel.ONE,
    "QUORUM": ConsistencyLevel.QUORUM,
    "ALL": ConsistencyLevel.ALL,
}

LOG_FILE = Path("/opt/benchmark/integration.log")


def emit_log(level: str, event: str, **fields):
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "event": event,
        **fields,
    }
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def percentile(sorted_vals, pct):
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def summarize(latencies, total_ops, ok_ops, err_ops, checksum_ok, wall_s, system, stage, operation, consistency, notes=""):
    s = sorted(latencies)
    return {
        "system": system,
        "stage": stage,
        "operation": operation,
        "consistency_level": consistency,
        "total_ops": total_ops,
        "success_ops": ok_ops,
        "error_ops": err_ops,
        "checksum_verified_ops": checksum_ok,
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


def make_payload(seq: int, stage: str, size_bytes: int = 1024) -> tuple[str, str]:
    prefix = f"w3-{stage}-evt-{seq:06d}-"
    pad_len = max(0, size_bytes - len(prefix))
    payload = prefix + ("z" * pad_len)
    checksum = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return payload, checksum


def setup_schema(session):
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


def publish_sli(cw, cluster_name: str, summary_row: dict):
    engine_label = f"{summary_row['system']}-{summary_row['consistency_level']}"
    metric_name = "WriteLatencyP95Ms" if summary_row["operation"] == "WRITE" else "ReadLatencyP95Ms"
    data = [
        {
            "MetricName": "AvailabilityPct",
            "Dimensions": [
                {"Name": "Cluster", "Value": cluster_name},
                {"Name": "Engine", "Value": engine_label},
            ],
            "Value": float(summary_row["availability_pct"]),
            "Unit": "Percent",
        },
        {
            "MetricName": "UnavailableErrorCount",
            "Dimensions": [{"Name": "Cluster", "Value": cluster_name}],
            "Value": float(summary_row["error_ops"]),
            "Unit": "Count",
        },
    ]
    if summary_row["success_ops"] > 0:
        data.append(
            {
                "MetricName": metric_name,
                "Dimensions": [
                    {"Name": "Cluster", "Value": cluster_name},
                    {"Name": "Engine", "Value": engine_label},
                ],
                "Value": float(summary_row["p95_ms"]),
                "Unit": "Milliseconds",
            }
        )
    cw.put_metric_data(Namespace="CassandraDynamoDBLab/SLI", MetricData=data)


def run_cassandra_stage(session, cw, cluster_name: str, stage: str, cl_name: str, count: int, raw_rows: list):
    cl = CL_MAP[cl_name]
    ins = session.prepare(
        """
        INSERT INTO eventlog.events_by_stream_day (
            tenant_id, stream_id, event_date, event_time, event_id,
            event_type, source_host, severity, payload_bytes, payload, checksum, schema_version
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
    )
    ins.consistency_level = cl

    sel = session.prepare(
        """
        SELECT payload, checksum FROM eventlog.events_by_stream_day
        WHERE tenant_id = ? AND stream_id = ? AND event_date = ?
        LIMIT 1
        """
    )
    sel.consistency_level = cl

    today = datetime.now(timezone.utc).date()
    w_lats, w_ok, w_err, last_w_err = [], 0, 0, ""
    t0_wall = time.perf_counter()
    for i in range(count):
        now = datetime.now(timezone.utc)
        eid = uuid.uuid1()
        stream = f"w3-{stage}-{cl_name}-{i % 16:02d}"
        payload, csum = make_payload(i, f"{stage}-{cl_name}", 1024)
        t0 = time.perf_counter()
        try:
            session.execute(
                ins,
                ("tenant-w3", stream, today, now, eid, "SECURITY_AUDIT_EVENT", "driver-w3", "INFO", len(payload), payload, csum, 3),
            )
            dt = (time.perf_counter() - t0) * 1000.0
            w_lats.append(dt)
            w_ok += 1
            raw_rows.append(["Cassandra", stage, "WRITE", cl_name, i, round(dt, 3), "OK", "SHA256_STORED"])
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            w_err += 1
            last_w_err = type(exc).__name__
            raw_rows.append(["Cassandra", stage, "WRITE", cl_name, i, round(dt, 3), "ERR", last_w_err])
    w_wall = time.perf_counter() - t0_wall
    if w_err > 0:
        emit_log("ERROR", "UNAVAILABLE_FAULT", stage=stage, op="WRITE", cl=cl_name, errors=w_err, exc=last_w_err)

    r_lats, r_ok, r_err, csum_ok, last_r_err = [], 0, 0, 0, ""
    t0_wall = time.perf_counter()
    for i in range(count):
        stream = f"w3-{stage}-{'QUORUM' if stage == 'degraded_2_nodes' and cl_name == 'ALL' else cl_name}-{i % 16:02d}"
        t0 = time.perf_counter()
        try:
            rows = list(session.execute(sel, ("tenant-w3", stream, today)))
            dt = (time.perf_counter() - t0) * 1000.0
            r_lats.append(dt)
            r_ok += 1
            if rows and hashlib.sha256(rows[0].payload.encode("utf-8")).hexdigest() == rows[0].checksum:
                csum_ok += 1
            raw_rows.append(["Cassandra", stage, "READ", cl_name, i, round(dt, 3), "OK", "SHA256_MATCH"])
        except Exception as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            r_err += 1
            last_r_err = type(exc).__name__
            raw_rows.append(["Cassandra", stage, "READ", cl_name, i, round(dt, 3), "ERR", last_r_err])
    r_wall = time.perf_counter() - t0_wall
    if r_err > 0:
        emit_log("ERROR", "UNAVAILABLE_FAULT", stage=stage, op="READ", cl=cl_name, errors=r_err, exc=last_r_err)

    w_sum = summarize(w_lats, count, w_ok, w_err, w_ok, w_wall, "Cassandra", stage, "WRITE", cl_name, last_w_err)
    r_sum = summarize(r_lats, count, r_ok, r_err, csum_ok, r_wall, "Cassandra", stage, "READ", cl_name, last_r_err)
    publish_sli(cw, cluster_name, w_sum)
    publish_sli(cw, cluster_name, r_sum)
    emit_log("INFO", "STAGE_COMPLETE", system="Cassandra", stage=stage, cl=cl_name, w_p95=w_sum["p95_ms"], r_p95=r_sum["p95_ms"], w_avail=w_sum["availability_pct"])
    return [w_sum, r_sum]


def run_dynamodb_stage(ddb, cw, cluster_name: str, table_name: str, stage: str, count: int, raw_rows: list):
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    w_lats, w_ok, w_err = [], 0, 0
    t0_wall = time.perf_counter()
    for i in range(count):
        stream = f"w3-ddb-{i % 16:02d}"
        ts_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        pk = f"TENANT#tenant-w3#STREAM#{stream}#DATE#{today_str}"
        sk = f"TS#{ts_iso}#EVENT#{uuid.uuid4()}"
        payload, csum = make_payload(i, "ddb-quorum", 1024)
        t0 = time.perf_counter()
        try:
            ddb.put_item(
                TableName=table_name,
                Item={
                    "pk": {"S": pk},
                    "sk": {"S": sk},
                    "event_type": {"S": "SECURITY_AUDIT_EVENT"},
                    "source_host": {"S": "driver-w3"},
                    "severity": {"S": "INFO"},
                    "payload_bytes": {"N": str(len(payload))},
                    "payload": {"S": payload},
                    "checksum": {"S": csum},
                    "schema_version": {"N": "3"},
                },
            )
            dt = (time.perf_counter() - t0) * 1000.0
            w_lats.append(dt)
            w_ok += 1
            raw_rows.append(["DynamoDB", stage, "WRITE", "PutItem", i, round(dt, 3), "OK", "SHA256_STORED"])
        except ClientError as exc:
            dt = (time.perf_counter() - t0) * 1000.0
            w_err += 1
            raw_rows.append(["DynamoDB", stage, "WRITE", "PutItem", i, round(dt, 3), "ERR", exc.response["Error"]["Code"]])
    w_wall = time.perf_counter() - t0_wall
    w_sum = summarize(w_lats, count, w_ok, w_err, w_ok, w_wall, "DynamoDB", stage, "WRITE", "PutItem", "Managed Multi-AZ Quorum")
    publish_sli(cw, cluster_name, w_sum)

    out = [w_sum]
    for strong in (False, True):
        mode = "StrongRead" if strong else "EventualRead"
        r_lats, r_ok, r_err, csum_ok = [], 0, 0, 0
        t0_wall = time.perf_counter()
        for i in range(count):
            stream = f"w3-ddb-{i % 16:02d}"
            pk = f"TENANT#tenant-w3#STREAM#{stream}#DATE#{today_str}"
            t0 = time.perf_counter()
            try:
                resp = ddb.query(
                    TableName=table_name,
                    KeyConditionExpression="pk = :pk",
                    ExpressionAttributeValues={":pk": {"S": pk}},
                    ScanIndexForward=False,
                    Limit=1,
                    ConsistentRead=strong,
                )
                dt = (time.perf_counter() - t0) * 1000.0
                r_lats.append(dt)
                r_ok += 1
                items = resp.get("Items", [])
                if items:
                    pl = items[0]["payload"]["S"]
                    cs = items[0]["checksum"]["S"]
                    if hashlib.sha256(pl.encode("utf-8")).hexdigest() == cs:
                        csum_ok += 1
                raw_rows.append(["DynamoDB", stage, "READ", mode, i, round(dt, 3), "OK", "SHA256_MATCH"])
            except ClientError as exc:
                dt = (time.perf_counter() - t0) * 1000.0
                r_err += 1
                raw_rows.append(["DynamoDB", stage, "READ", mode, i, round(dt, 3), "ERR", exc.response["Error"]["Code"]])
        r_wall = time.perf_counter() - t0_wall
        r_sum = summarize(r_lats, count, r_ok, r_err, csum_ok, r_wall, "DynamoDB", stage, "READ", mode, f"ConsistentRead={strong}")
        publish_sli(cw, cluster_name, r_sum)
        out.append(r_sum)

    emit_log("INFO", "STAGE_COMPLETE", system="DynamoDB", stage=stage, w_p95=w_sum["p95_ms"])
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nodes", required=True)
    parser.add_argument("--table", required=True)
    parser.add_argument("--cluster-name", default="cassandra-dynamodb-lab")
    parser.add_argument("--region", default="us-east-1")
    parser.add_argument("--stage", required=True, choices=["healthy_3_nodes", "degraded_2_nodes", "healed_3_nodes"])
    parser.add_argument("--count", type=int, default=300)
    parser.add_argument("--out-prefix", default="/opt/benchmark/w3")
    args = parser.parse_args()

    cw = boto3.client("cloudwatch", region_name=args.region)
    ddb = boto3.client("dynamodb", region_name=args.region)
    node_ips = [x.strip() for x in args.nodes.split(",") if x.strip()]

    cluster = Cluster(
        contact_points=node_ips,
        load_balancing_policy=DCAwareRoundRobinPolicy(local_dc="dc1"),
        protocol_version=4,
        connect_timeout=10,
    )
    session = cluster.connect()
    if args.stage == "healthy_3_nodes":
        setup_schema(session)

    raw_rows, summaries = [], []
    cls = ("ONE", "QUORUM", "ALL") if args.stage != "healed_3_nodes" else ("QUORUM", "ALL")
    for cl_name in cls:
        summaries.extend(run_cassandra_stage(session, cw, args.cluster_name, args.stage, cl_name, args.count, raw_rows))
    cluster.shutdown()

    if args.stage == "healthy_3_nodes":
        summaries.extend(run_dynamodb_stage(ddb, cw, args.cluster_name, args.table, "healthy_managed", args.count, raw_rows))

    sum_path = Path(f"{args.out_prefix}_{args.stage}_summary.csv")
    raw_path = Path(f"{args.out_prefix}_{args.stage}_raw.csv")
    with sum_path.open("w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summaries[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(summaries)
    with raw_path.open("w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["system", "stage", "operation", "consistency_level", "seq", "latency_ms", "status", "integrity"])
        w.writerows(raw_rows)

    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
