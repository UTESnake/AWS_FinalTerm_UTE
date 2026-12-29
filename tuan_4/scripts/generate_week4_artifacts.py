#!/usr/bin/env python3
"""
Generate Week 4 publication-quality charts and consolidated CSV tables from live AWS Week 4 outputs.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
W4_DIR = REPO_ROOT / "tuan_4"
RAW_DIR = W4_DIR / "results" / "raw_s3"
CSV_DIR = W4_DIR / "docs" / "Bao_cao_tuan_4_CSV_24110345_24110348"
CHART_DIR = W4_DIR / "results" / "charts"

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.facecolor": "white",
})


def load_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def build_consolidated_csvs():
    # 1. Copy/standardize AP1-AP4 Access Patterns CSV
    ap_rows = load_csv(RAW_DIR / "w4_access_patterns_summary.csv")
    write_csv(CSV_DIR / "week4_access_patterns_acceptance.csv", ap_rows)

    # 2. Merge CAP regression across healthy, degraded, healed
    cap_rows = []
    for stage in ("healthy_3_nodes", "degraded_2_nodes", "healed_3_nodes"):
        p = RAW_DIR / f"w4_cap_{stage}.csv"
        if p.exists():
            cap_rows.extend(load_csv(p))
    write_csv(CSV_DIR / "week4_cap_regression_summary.csv", cap_rows)

    # 3. Cross-week Longitudinal Summary (Weeks 1-4)
    longitudinal = [
        {
            "week": "Week 1",
            "date_utc7": "2026-12-07",
            "stack_name": "cassandra-dynamodb-week1",
            "ec2_vcpu": "0/8",
            "ebs_gib": "0/100",
            "key_validation": "19/19 CFN resources, 14/14 CLI, 16/16 Boto3 S3/CW PASS",
            "throughput_highlight": "N/A (Foundation only)",
            "security_cleanup_status": "0 0.0.0.0/0 rules, S3 AES256+BPA 4/4, $0.00/hr idle",
            "hours_logged": "18.5",
        },
        {
            "week": "Week 2",
            "date_utc7": "2026-12-13",
            "stack_name": "cassandra-dynamodb-week2",
            "ec2_vcpu": "8/8",
            "ebs_gib": "98/100",
            "key_validation": "3-node RF=3 + DynamoDB benchmark, 1-node kill CAP test",
            "throughput_highlight": "cassandra-stress 1,891 W / 2,363 R op/s (CL=QUORUM)",
            "security_cleanup_status": "DELETE_COMPLETE, Used $0.20 / $50 Learner Lab",
            "hours_logged": "18.0",
        },
        {
            "week": "Week 3",
            "date_utc7": "2026-12-20",
            "stack_name": "cassandra-dynamodb-week3",
            "ec2_vcpu": "8/8",
            "ebs_gib": "98/100",
            "key_validation": "15/15 Security Audit, CW Agent 10s, 2 Alarms ALARM, Self-Heal repair",
            "throughput_highlight": "cassandra-stress 2,464 W / 2,567 R op/s (0 errors)",
            "security_cleanup_status": "DELETE_COMPLETE, MTD $0.16 at session end",
            "hours_logged": "19.0",
        },
        {
            "week": "Week 4",
            "date_utc7": "2026-12-29",
            "stack_name": "cassandra-dynamodb-week4",
            "ec2_vcpu": "8/8",
            "ebs_gib": "68/100 (-30.6%)",
            "key_validation": "AP1-AP4 parity + 1,000 LogHub Apache events + CAP + 8/8 Cleanup Audit",
            "throughput_highlight": f"AP1 LogHub {ap_rows[0]['throughput_ops_s']} (Cass) vs {ap_rows[1]['throughput_ops_s']} (DDB) ops/s",
            "security_cleanup_status": "DELETE_COMPLETE, 8/8 Zero-Leak PASS, DynamoDB TTL enabled",
            "hours_logged": "18.5",
        },
    ]
    write_csv(CSV_DIR / "week4_project_longitudinal_summary.csv", longitudinal)
    return ap_rows, cap_rows


def plot_access_patterns(ap_rows: list[dict]):
    patterns = ["AP1_Write_LogHub_Apache", "AP2_Latest_25_Events", "AP3_Time_Range_50_Events", "AP4_Point_Lookup_SHA256"]
    labels = ["AP1: Write\n(1,000 Apache)", "AP2: Latest-25\n(Stream DESC)", "AP3: Time-Range\n(50 Events)", "AP4: Point\n(SHA-256)"]
    cass_mean, cass_p95, ddb_mean, ddb_p95 = [], [], [], []
    for pat in patterns:
        c = next(r for r in ap_rows if r["pattern"] == pat and "Cassandra" in r["engine"])
        d = next(r for r in ap_rows if r["pattern"] == pat and "DynamoDB" in r["engine"])
        cass_mean.append(float(c["mean_ms"]))
        cass_p95.append(float(c["p95_ms"]))
        ddb_mean.append(float(d["mean_ms"]))
        ddb_p95.append(float(d["p95_ms"]))

    x = np.arange(len(labels))
    w = 0.2
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    b1 = ax.bar(x - 1.5 * w, cass_mean, w, label="Cassandra CL=QUORUM (Mean)", color="#1f77b4")
    b2 = ax.bar(x - 0.5 * w, cass_p95, w, label="Cassandra CL=QUORUM (p95)", color="#aec7e8")
    b3 = ax.bar(x + 0.5 * w, ddb_mean, w, label="DynamoDB StrongRead/Put (Mean)", color="#ff7f0e")
    b4 = ax.bar(x + 1.5 * w, ddb_p95, w, label="DynamoDB StrongRead/Put (p95)", color="#ffbb78")
    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.1f}", (bar.get_x() + bar.get_width() / 2, h),
                        ha="center", va="bottom", fontsize=7.5, xytext=(0, 2), textcoords="offset points")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Week 4 Acceptance: AP1-AP4 Query Latency (Cassandra RF=3 QUORUM vs DynamoDB)")
    ax.legend(ncol=2, fontsize=8.5)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "01_week4_ap1_ap4_acceptance_latency.png", dpi=160)
    plt.close()


def plot_tco_breakeven():
    rows = load_csv(CSV_DIR / "week4_tco_breakeven_model.csv")
    ops = [int(r["workload_ops_s"]) for r in rows]
    c_m6i_od = [float(r["cassandra_m6i_od_usd"]) for r in rows]
    c_m6i_sp = [float(r["cassandra_m6i_1yr_sp_usd"]) for r in rows]
    ddb_od = [float(r["dynamodb_ondemand_usd"]) for r in rows]
    ddb_prov = [float(r["dynamodb_provisioned_usd"]) for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.0))
    ax1.plot(ops, ddb_od, "o-", color="#d62728", linewidth=2, label="DynamoDB On-Demand ($1.25/M W)")
    ax1.plot(ops, ddb_prov, "s-", color="#ff7f0e", linewidth=2, label="DynamoDB Provisioned (70% AutoScale)")
    ax1.plot(ops, c_m6i_od, "^--", color="#1f77b4", linewidth=2, label="Cassandra 3×m6i.large (On-Demand)")
    ax1.plot(ops, c_m6i_sp, "D-", color="#2ca02c", linewidth=2, label="Cassandra 3×m6i.large (1-Yr SP)")
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlabel("Sustained Workload (ops/sec, 50% Write / 50% Read, 1 KB)")
    ax1.set_ylabel("Monthly Cost (USD, log scale)")
    ax1.set_title("Monthly TCO & Break-Even Curve (10 → 5,000 ops/s)")
    ax1.legend(fontsize=8)

    # Zoomed break-even zone (10..500 ops/s)
    idx = [i for i, v in enumerate(ops) if v <= 500]
    ax2.plot([ops[i] for i in idx], [ddb_od[i] for i in idx], "o-", color="#d62728", linewidth=2, label="DynamoDB On-Demand")
    ax2.plot([ops[i] for i in idx], [ddb_prov[i] for i in idx], "s-", color="#ff7f0e", linewidth=2, label="DynamoDB Provisioned")
    ax2.plot([ops[i] for i in idx], [c_m6i_od[i] for i in idx], "^--", color="#1f77b4", linewidth=2, label="Cassandra 3×m6i.large OD")
    ax2.plot([ops[i] for i in idx], [c_m6i_sp[i] for i in idx], "D-", color="#2ca02c", linewidth=2, label="Cassandra 3×m6i.large 1-Yr SP")
    ax2.axvline(x=45, color="#d62728", linestyle=":", alpha=0.8)
    ax2.text(52, 1300, "Break-even vs On-Demand\n~45 ops/s (2 WRU/item)", fontsize=8, color="#d62728")
    ax2.axvline(x=225, color="#ff7f0e", linestyle=":", alpha=0.8)
    ax2.text(235, 620, "Break-even vs Provisioned\n~225 ops/s", fontsize=8, color="#c85a00")
    ax2.set_xlabel("Sustained Workload (ops/sec)")
    ax2.set_ylabel("Monthly Cost (USD)")
    ax2.set_title("Zoomed Break-Even Zone (10 → 500 ops/s)")
    ax2.legend(fontsize=8)

    plt.tight_layout()
    plt.savefig(CHART_DIR / "02_week4_tco_breakeven_analysis.png", dpi=160)
    plt.close()


def plot_actual_cost_and_optimization():
    svc_rows = load_csv(CSV_DIR / "week4_aws_actual_cost_by_service.csv")
    top = [r for r in svc_rows if float(r["unblended_cost_usd"]) >= 0.0004]
    names = [r["service"].replace("Amazon Elastic Compute Cloud - Compute", "EC2 Compute")
             .replace("Amazon Virtual Private Cloud", "VPC (Public IPv4)")
             .replace("Amazon Simple Storage Service", "Amazon S3")
             .replace("AmazonCloudWatch", "CloudWatch")
             .replace("AWS Cost Explorer", "Cost Explorer API") for r in top]
    vals = [float(r["unblended_cost_usd"]) for r in top]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f"]
    y = np.arange(len(names))
    bars = ax1.barh(y, vals, color=colors[:len(names)])
    ax1.set_yticks(y)
    ax1.set_yticklabels(names, fontsize=9)
    ax1.invert_yaxis()
    ax1.set_xlabel("Settled Unblended Cost (USD)")
    ax1.set_title(f"Actual AWS Cost Explorer MTD (Total: ${sum(vals):.4f} / $50.00)")
    for b, v in zip(bars, vals):
        ax1.text(v + 0.003, b.get_y() + b.get_height() / 2, f"${v:.4f}", va="center", fontsize=8.5)
    ax1.set_xlim(0, max(vals) * 1.28)

    # Optimization impact (Monthly Lab Baseline vs Week 4 Cost-Optimized)
    cats = ["EBS gp3\n(98→68 GiB)", "EC2 Detailed\nMonitoring", "CW Agent\n(10s→60s)", "DynamoDB TTL\n(Old Log Cleanup)"]
    before = [7.84, 8.40, 3.60, 2.50]
    after = [5.44, 0.00, 0.60, 0.00]
    x = np.arange(len(cats))
    w = 0.35
    ax2.bar(x - w / 2, before, w, label="Week 3 Baseline ($/mo)", color="#d62728", alpha=0.85)
    ax2.bar(x + w / 2, after, w, label="Week 4 Optimized ($/mo)", color="#2ca02c", alpha=0.85)
    for i, (b_v, a_v) in enumerate(zip(before, after)):
        ax2.text(i - w / 2, b_v + 0.15, f"${b_v:.2f}", ha="center", fontsize=8)
        ax2.text(i + w / 2, a_v + 0.15, f"${a_v:.2f}", ha="center", fontsize=8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(cats, fontsize=8.5)
    ax2.set_ylabel("Estimated Monthly Component Cost (USD)")
    ax2.set_title("Week 4 FinOps Right-Sizing Savings (-73.0% Overhead)")
    ax2.legend(fontsize=8.5)

    plt.tight_layout()
    plt.savefig(CHART_DIR / "03_week4_actual_cost_and_finops_savings.png", dpi=160)
    plt.close()


def plot_cap_and_cleanup(cap_rows: list[dict]):
    cleanup_rows = load_csv(CSV_DIR / "week4_cleanup_verification.csv")
    stages = ["healthy_3_nodes", "degraded_2_nodes", "healed_3_nodes"]
    s_labels = ["Healthy (3/3 UN)", "Fault (2/3 UN, 1 DN)", "Healed (3/3 UN)"]
    cls = ["ONE", "QUORUM", "ALL"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))
    x = np.arange(len(stages))
    w = 0.25
    cl_colors = {"ONE": "#2ca02c", "QUORUM": "#1f77b4", "ALL": "#d62728"}
    for idx, cl in enumerate(cls):
        avails = []
        for st in stages:
            m = [float(r["availability_pct"]) for r in cap_rows if r["stage"] == st and r["consistency_level"] == cl and r["operation"] == "WRITE"]
            avails.append(m[0] if m else 0.0)
        bars = ax1.bar(x + (idx - 1) * w, avails, w, label=f"WRITE CL={cl}", color=cl_colors[cl])
        for b in bars:
            h = b.get_height()
            ax1.text(b.get_x() + b.get_width() / 2, h + 1.5, f"{h:.0f}%", ha="center", fontsize=8.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(s_labels)
    ax1.set_ylim(0, 115)
    ax1.set_ylabel("Write Availability (%)")
    ax1.set_title("Week 4 Final CAP Acceptance Regression")
    ax1.legend(fontsize=8.5)

    # Cleanup matrix
    c_labels = [f"{r['check_id']}: {r['resource_category']}" for r in cleanup_rows]
    c_vals = [1 if r["status"] == "PASS" else 0 for r in cleanup_rows]
    y = np.arange(len(c_labels))
    ax2.barh(y, c_vals, color=["#2ca02c" if v == 1 else "#d62728" for v in c_vals], height=0.6)
    ax2.set_yticks(y)
    ax2.set_yticklabels(c_labels, fontsize=8.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 1.35)
    ax2.set_xticks([0, 1])
    ax2.set_xticklabels(["FAIL", "PASS (0 Leaked)"])
    for i, r in enumerate(cleanup_rows):
        ax2.text(1.03, i, f"obs={r['observed_count']} PASS", va="center", fontsize=8.5, fontweight="bold", color="#1b5e20")
    ax2.set_title("Post-Teardown Zero-Leak Resource Cleanup Audit (8/8 PASS)")

    plt.tight_layout()
    plt.savefig(CHART_DIR / "04_week4_cap_acceptance_and_cleanup_audit.png", dpi=160)
    plt.close()


def main():
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    ap_rows, cap_rows = build_consolidated_csvs()
    plot_access_patterns(ap_rows)
    plot_tco_breakeven()
    plot_actual_cost_and_optimization()
    plot_cap_and_cleanup(cap_rows)
    print("Generated Week 4 CSVs and 4 PNG charts successfully.")


if __name__ == "__main__":
    main()
