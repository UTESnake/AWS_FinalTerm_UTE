#!/usr/bin/env python3
"""
Generate Week 2 summary CSVs and matplotlib charts from live AWS benchmark outputs.
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
TUAN2 = REPO / "tuan_2"
HEALTHY_CSV = TUAN2 / "results" / "healthy" / "results_healthy_3_nodes_summary.csv"
DEGRADED_CSV = TUAN2 / "results" / "degraded" / "results_degraded_2_nodes_summary.csv"
COST_JSON = TUAN2 / "results" / "aws_cost_explorer.json"
CSV_DIR = TUAN2 / "docs" / "Bao_cao_tuan_2_CSV_24110345_24110348"
CHART_DIR = TUAN2 / "results" / "charts"


def read_csv_rows(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def build_csvs():
    healthy = read_csv_rows(HEALTHY_CSV)
    degraded = read_csv_rows(DEGRADED_CSV)

    # 1. Combined benchmark summary
    combined = healthy + degraded
    write_csv(
        CSV_DIR / "week2_benchmark_summary.csv",
        list(combined[0].keys()),
        combined,
    )

    # 2. cassandra-stress summary (from stress_write_quorum.log and stress_read_quorum.log)
    stress_rows = [
        {
            "tool": "cassandra-stress",
            "operation": "WRITE",
            "consistency_level": "QUORUM",
            "replication": "NetworkTopologyStrategy(dc1=3)",
            "threads": "16",
            "total_partitions": "5000",
            "total_errors": "0",
            "op_rate_ops_s": "1891",
            "mean_ms": "5.5",
            "median_ms": "4.4",
            "p95_ms": "11.9",
            "p99_ms": "15.8",
            "p999_ms": "40.6",
            "max_ms": "51.0",
        },
        {
            "tool": "cassandra-stress",
            "operation": "READ",
            "consistency_level": "QUORUM",
            "replication": "NetworkTopologyStrategy(dc1=3)",
            "threads": "16",
            "total_partitions": "5000",
            "total_errors": "0",
            "op_rate_ops_s": "2363",
            "mean_ms": "5.1",
            "median_ms": "4.4",
            "p95_ms": "11.1",
            "p99_ms": "14.4",
            "p999_ms": "21.0",
            "max_ms": "24.8",
        },
    ]
    write_csv(
        CSV_DIR / "week2_cassandra_stress_summary.csv",
        list(stress_rows[0].keys()),
        stress_rows,
    )

    # 3. Cluster inventory
    inv_rows = [
        {
            "resource_name": "cassandra-dynamodb-lab-cassandra-node-1",
            "aws_id": "i-0c18b3b0e7f644142",
            "service": "EC2",
            "instance_or_mode": "t3.large",
            "az": "us-east-1a",
            "private_ip": "10.20.10.224",
            "vcpu": "2",
            "ram_gib": "8",
            "ebs_gp3_gib": "30",
            "role": "Cassandra Seed Node (dc1, RF=3)",
            "final_status": "Terminated after Week 2 teardown",
        },
        {
            "resource_name": "cassandra-dynamodb-lab-cassandra-node-2",
            "aws_id": "i-03919a2edc61f40b9",
            "service": "EC2",
            "instance_or_mode": "t3.large",
            "az": "us-east-1b",
            "private_ip": "10.20.20.140",
            "vcpu": "2",
            "ram_gib": "8",
            "ebs_gp3_gib": "30",
            "role": "Cassandra Data Node (dc1, RF=3)",
            "final_status": "Terminated after Week 2 teardown",
        },
        {
            "resource_name": "cassandra-dynamodb-lab-cassandra-node-3",
            "aws_id": "i-0b2377c1e7be24970",
            "service": "EC2",
            "instance_or_mode": "t3.large",
            "az": "us-east-1c",
            "private_ip": "10.20.30.32",
            "vcpu": "2",
            "ram_gib": "8",
            "ebs_gp3_gib": "30",
            "role": "Cassandra Data Node (dc1, RF=3) - Fault Test Target",
            "final_status": "Stopped during fault test then Terminated",
        },
        {
            "resource_name": "cassandra-dynamodb-lab-benchmark-driver",
            "aws_id": "i-018c50cf7a6427b39",
            "service": "EC2",
            "instance_or_mode": "t3.medium",
            "az": "us-east-1a",
            "private_ip": "10.20.10.8",
            "vcpu": "2",
            "ram_gib": "4",
            "ebs_gp3_gib": "8",
            "role": "Benchmark Driver (Python + cassandra-stress)",
            "final_status": "Terminated after Week 2 teardown",
        },
        {
            "resource_name": "cassandra-dynamodb-lab-events",
            "aws_id": "cassandra-dynamodb-lab-events",
            "service": "DynamoDB",
            "instance_or_mode": "PAY_PER_REQUEST",
            "az": "us-east-1 (Regional)",
            "private_ip": "AWS Managed",
            "vcpu": "0",
            "ram_gib": "0",
            "ebs_gp3_gib": "0",
            "role": "Event-Log Comparison Table (pk/sk, SSE)",
            "final_status": "Deleted after Week 2 teardown",
        },
    ]
    write_csv(
        CSV_DIR / "week2_cluster_inventory.csv",
        list(inv_rows[0].keys()),
        inv_rows,
    )

    # 4. Consistency & availability matrix
    h_map = {(r["system"], r["operation"], r["consistency_level"]): r for r in healthy}
    d_map = {(r["system"], r["operation"], r["consistency_level"]): r for r in degraded}
    cap_rows = []
    for cl in ("ONE", "QUORUM", "ALL"):
        for op in ("WRITE", "READ"):
            hr = h_map[("Cassandra", op, cl)]
            dr = d_map[("Cassandra", op, cl)]
            cap_rows.append(
                {
                    "system": "Cassandra (RF=3)",
                    "operation": op,
                    "consistency_level": cl,
                    "healthy_3_nodes_avail_pct": hr["availability_pct"],
                    "healthy_3_nodes_mean_ms": hr["mean_ms"],
                    "healthy_3_nodes_p95_ms": hr["p95_ms"],
                    "degraded_2_nodes_avail_pct": dr["availability_pct"],
                    "degraded_2_nodes_mean_ms": dr["mean_ms"],
                    "degraded_2_nodes_p95_ms": dr["p95_ms"],
                    "degraded_error": dr["notes"] or "None",
                }
            )
    write_csv(
        CSV_DIR / "week2_consistency_availability_matrix.csv",
        list(cap_rows[0].keys()),
        cap_rows,
    )

    # 5. Cost summary (from AWS Cost Explorer + session duration estimate ~0.5h)
    cost_data = json.loads(COST_JSON.read_text(encoding="utf-8"))
    svc_totals = {}
    for day in cost_data.get("ResultsByTime", []):
        for grp in day.get("Groups", []):
            svc = grp["Keys"][0]
            amt = float(grp["Metrics"]["UnblendedCost"]["Amount"])
            svc_totals[svc] = svc_totals.get(svc, 0.0) + amt

    cost_rows = [
        {
            "component": "AWS Academy Learner Lab Final Settled Budget (2026-12-14)",
            "detail": "Vocareum Learner Lab status: AWS Stopped (red), Used $0.2 of $50.00",
            "estimated_session_usd": "0.2000",
            "notes": "Verified post-24h billing settlement (08_learner_lab_final_cost.png); rounds ~$0.156 cumulative usage to 1 decimal ($0.2)",
        },
        {
            "component": "AWS Billing & Cost Management MTD Snapshot (2026-12-13)",
            "detail": "Month-to-date cost on AWS Billing Console right after teardown (Account 263713650682)",
            "estimated_session_usd": "0.0200",
            "notes": "Pre-settlement Console snapshot (07_aws_cost_explorer.jpg) prior to Week 2 EC2 per-second billing sync",
        },
        {
            "component": "On-Demand Compute (3x t3.large @ $0.0832/h + 1x t3.medium @ $0.0416/h)",
            "detail": "0.45 hours active runtime (10:08-10:35 UTC)",
            "estimated_session_usd": f"{(3*0.0832 + 0.0416)*0.45:.4f}",
            "notes": "Prorated per-second Linux billing in us-east-1",
        },
        {
            "component": "EBS gp3 Storage (98 GiB @ $0.08/GiB-month)",
            "detail": "98 GiB for 0.45 hours",
            "estimated_session_usd": f"{98*0.08*(0.45/730.0):.4f}",
            "notes": "Deleted upon stack teardown",
        },
        {
            "component": "DynamoDB On-Demand (300 PutItem + 600 Query @ 1KB)",
            "detail": "300 WRU + ~600 RRU",
            "estimated_session_usd": "0.0005",
            "notes": "PAY_PER_REQUEST billing; table deleted upon teardown",
        },
    ]
    write_csv(
        CSV_DIR / "week2_cost_summary.csv",
        list(cost_rows[0].keys()),
        cost_rows,
    )

    # 6. Workload & Consistency Level Selection Guide (linking measured metrics to engineering decisions)
    guide_rows = [
        {
            "workload_profile": "IoT Telemetry / Clickstream / Debug Logs (AP-first)",
            "recommended_engine_and_cl": "Cassandra RF=3 (W=ONE, R=ONE)",
            "measured_evidence": "Write mean 5.876ms (166.61 ops/s); Read mean 7.095ms; 2/3 nodes avail 100%",
            "fault_tolerance": "Survives up to 2/3 node failures",
            "consistency_guarantee": "Eventual (W+R=2 <= 3)",
            "selection_rationale": "Lowest write latency and maximum write availability; brief eventual consistency window acceptable",
        },
        {
            "workload_profile": "Business Audit Event-Log / Order State / Session Store (Balanced CP+HA)",
            "recommended_engine_and_cl": "Cassandra RF=3 (W=QUORUM, R=QUORUM)",
            "measured_evidence": "Write mean 8.249ms (+40.4% vs ONE); cassandra-stress 1891 W / 2363 R op/s; 2/3 nodes avail 100%",
            "fault_tolerance": "Survives 1/3 node (1 AZ) failure or rolling maintenance",
            "consistency_guarantee": "Strong (W+R=4 > 3)",
            "selection_rationale": "Production default: prevents stale reads while tolerating single-AZ outage without downtime",
        },
        {
            "workload_profile": "Strict All-Replica Sync / Read-Heavy Reference (Fragile Write Path)",
            "recommended_engine_and_cl": "Cassandra RF=3 (CL=ALL or W=ALL/R=ONE)",
            "measured_evidence": "Healthy Write 7.750ms; Degraded 2/3 nodes avail 0.0% (200/200 fail-fast Unavailable in ~3.8ms)",
            "fault_tolerance": "0 node failures tolerated on ALL path (p^3 cluster availability)",
            "consistency_guarantee": "Strong (W+R >= 4 > 3)",
            "selection_rationale": "Avoid CL=ALL for 24/7 online writes; Hinted Handoff does not count toward ALL acknowledgements",
        },
        {
            "workload_profile": "Spiky Serverless Microservices / Strict Tail-Latency SLA (<10ms p99)",
            "recommended_engine_and_cl": "Amazon DynamoDB (PAY_PER_REQUEST, STRONG_READ / EVENTUAL_READ)",
            "measured_evidence": "PutItem mean 6.862ms; STRONG_READ mean 4.749ms, p99=6.658ms (209.99 ops/s)",
            "fault_tolerance": "AWS managed multi-AZ quorum & transparent storage node replacement",
            "consistency_guarantee": "Durable quorum write; tunable Eventual or Strong Read",
            "selection_rationale": "Zero cluster ops overhead (no JVM GC/repair/compaction) and 3x tighter read p99 than t3.large Cassandra",
        },
    ]
    write_csv(
        CSV_DIR / "week2_workload_consistency_guide.csv",
        list(guide_rows[0].keys()),
        guide_rows,
    )
    return healthy, degraded, stress_rows


def build_charts(healthy, degraded, stress_rows):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 140, "axes.grid": True, "grid.alpha": 0.3})

    # Chart 1: Latency Comparison (Healthy 3 Nodes vs DynamoDB)
    labels = [
        "Cass\nW:ONE", "Cass\nW:QUORUM", "Cass\nW:ALL", "DDB\nPutItem",
        "Cass\nR:ONE", "Cass\nR:QUORUM", "Cass\nR:ALL", "DDB\nR:Eventual", "DDB\nR:Strong",
    ]
    h_map = {(r["system"], r["operation"], r["consistency_level"]): r for r in healthy}
    order = [
        ("Cassandra", "WRITE", "ONE"),
        ("Cassandra", "WRITE", "QUORUM"),
        ("Cassandra", "WRITE", "ALL"),
        ("DynamoDB", "WRITE", "QUORUM_MANAGED"),
        ("Cassandra", "READ", "ONE"),
        ("Cassandra", "READ", "QUORUM"),
        ("Cassandra", "READ", "ALL"),
        ("DynamoDB", "READ", "EVENTUAL_READ"),
        ("DynamoDB", "READ", "STRONG_READ"),
    ]
    means = [float(h_map[k]["mean_ms"]) for k in order]
    p95s = [float(h_map[k]["p95_ms"]) for k in order]
    p99s = [float(h_map[k]["p99_ms"]) for k in order]

    x = np.arange(len(labels))
    w = 0.26
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.bar(x - w, means, w, label="Mean (ms)", color="#2b6cb0")
    ax.bar(x, p95s, w, label="p95 (ms)", color="#dd6b20")
    ax.bar(x + w, p99s, w, label="p99 (ms)", color="#c53030")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Week 2 Healthy Cluster (3/3 Nodes, RF=3) vs DynamoDB: Latency Distribution")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHART_DIR / "01_latency_comparison_healthy.png")
    plt.close(fig)

    # Chart 2: Throughput Comparison
    tputs = [float(h_map[k]["throughput_ops_s"]) for k in order]
    colors = ["#3182ce", "#3182ce", "#3182ce", "#d69e2e", "#2f855a", "#2f855a", "#2f855a", "#d69e2e", "#b7791f"]
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    bars = ax.bar(x, tputs, color=colors, width=0.55)
    for bar, val in zip(bars, tputs):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 3, f"{val:.1f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("Throughput (ops/sec)")
    ax.set_title("Week 2 Single-Client Event-Log Throughput: Cassandra (RF=3) vs DynamoDB")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "02_throughput_comparison.png")
    plt.close(fig)

    # Chart 3: Node Failure CAP & Availability (3/3 vs 2/3 Nodes)
    d_map = {(r["system"], r["operation"], r["consistency_level"]): r for r in degraded}
    cap_labels = ["W:ONE", "R:ONE", "W:QUORUM", "R:QUORUM", "W:ALL", "R:ALL"]
    cap_keys = [
        ("Cassandra", "WRITE", "ONE"),
        ("Cassandra", "READ", "ONE"),
        ("Cassandra", "WRITE", "QUORUM"),
        ("Cassandra", "READ", "QUORUM"),
        ("Cassandra", "WRITE", "ALL"),
        ("Cassandra", "READ", "ALL"),
    ]
    h_avail = [float(h_map[k]["availability_pct"]) for k in cap_keys]
    d_avail = [float(d_map[k]["availability_pct"]) for k in cap_keys]

    x3 = np.arange(len(cap_labels))
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.bar(x3 - 0.18, h_avail, 0.35, label="Healthy (3/3 Nodes)", color="#38a169")
    ax.bar(x3 + 0.18, d_avail, 0.35, label="1 Node Killed (2/3 Nodes)", color="#e53e3e")
    ax.set_xticks(x3)
    ax.set_xticklabels(cap_labels)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Availability (%)")
    ax.set_title("CAP & Quorum Fault-Tolerance Test (RF=3): 3/3 Healthy vs 2/3 Degraded")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHART_DIR / "03_node_failure_availability_cap.png")
    plt.close(fig)

    # Chart 4: cassandra-stress CL=QUORUM (16 threads, n=5000)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.4))
    ops = [r["operation"] for r in stress_rows]
    rates = [float(r["op_rate_ops_s"]) for r in stress_rows]
    ax1.bar(ops, rates, color=["#2b6cb0", "#2f855a"], width=0.45)
    for i, v in enumerate(rates):
        ax1.text(i, v + 40, f"{v:.0f} op/s", ha="center", fontsize=9)
    ax1.set_ylabel("Throughput (op/s)")
    ax1.set_title("cassandra-stress Throughput (CL=QUORUM, 16 threads)")

    metrics = ["mean_ms", "median_ms", "p95_ms", "p99_ms"]
    m_labels = ["Mean", "Median", "p95", "p99"]
    w_vals = [float(stress_rows[0][m]) for m in metrics]
    r_vals = [float(stress_rows[1][m]) for m in metrics]
    xm = np.arange(len(m_labels))
    ax2.bar(xm - 0.18, w_vals, 0.35, label="WRITE (QUORUM)", color="#2b6cb0")
    ax2.bar(xm + 0.18, r_vals, 0.35, label="READ (QUORUM)", color="#2f855a")
    ax2.set_xticks(xm)
    ax2.set_xticklabels(m_labels)
    ax2.set_ylabel("Latency (ms)")
    ax2.set_title("cassandra-stress Latency Percentiles (n=5,000)")
    ax2.legend()
    fig.tight_layout()
    fig.savefig(CHART_DIR / "04_cassandra_stress_quorum.png")
    plt.close(fig)


if __name__ == "__main__":
    h, d, s = build_csvs()
    build_charts(h, d, s)
    print("Generated Week 2 CSVs and 4 PNG charts successfully.")
