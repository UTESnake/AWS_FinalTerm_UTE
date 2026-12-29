#!/usr/bin/env python3
"""
Week 4 FinOps Cost Analysis, Multi-Scale TCO / Break-Even Calculator,
and Post-Teardown Zero-Leak Resource Cleanup Auditor (uses AWS CLI, zero third-party deps).
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_DIR = REPO_ROOT / "tuan_4" / "docs" / "Bao_cao_tuan_4_CSV_24110345_24110348"
RAW_DIR = REPO_ROOT / "tuan_4" / "results" / "raw_s3"


def aws_json(*args: str) -> dict:
    cmd = ["aws", *args, "--output", "json"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def query_cost_explorer(region: str, start_date: str, end_date: str) -> dict:
    monthly = aws_json(
        "ce", "get-cost-and-usage",
        "--region", region,
        "--time-period", f"Start={start_date},End={end_date}",
        "--granularity", "MONTHLY",
        "--metrics", "UnblendedCost", "UsageQuantity",
        "--group-by", "Type=DIMENSION,Key=SERVICE",
    )
    daily = aws_json(
        "ce", "get-cost-and-usage",
        "--region", region,
        "--time-period", f"Start={start_date},End={end_date}",
        "--granularity", "DAILY",
        "--metrics", "UnblendedCost",
    )
    return {"monthly_by_service": monthly["ResultsByTime"], "daily_total": daily["ResultsByTime"]}


def build_tco_breakeven_rows() -> list[dict]:
    """
    Monthly TCO comparison (us-east-1 public on-demand & 1-yr SP pricing, 730 hrs/month)
    for 1 KB payload event-log (~1.35 KB total DynamoDB item -> 2 WRU/write, 1 RRU/StrongRead,
    50% WRITE / 50% READ, CL=QUORUM, RF=3).
    """
    sec_per_month = 730 * 3600  # 2,628,000 s
    cass_w3_fixed = (3 * 0.0832 + 0.0416) * 730 + (98 * 0.08) + (4 * 0.005 * 730) + 8.40
    cass_w4_fixed = (3 * 0.0832 + 0.0416) * 730 + (68 * 0.08) + (4 * 0.005 * 730)
    cass_m6i_od = (3 * 0.096) * 730 + (300 * 0.08)
    cass_m6i_sp = (3 * 0.0605) * 730 + (300 * 0.08)

    rows = []
    for total_ops_s in (10, 25, 50, 100, 250, 500, 1000, 2500, 5000):
        w_ops_s = total_ops_s * 0.5
        r_ops_s = total_ops_s * 0.5
        monthly_writes = w_ops_s * sec_per_month
        monthly_reads = r_ops_s * sec_per_month
        # Inter-AZ replication for RF=3: 2 cross-AZ copies per ~1.35 KB write ($0.02/GB round-trip)
        inter_az_gb = (monthly_writes * 2 * 1380) / (1024 ** 3)
        inter_az_cost = inter_az_gb * 0.02

        # Observed in Week 4 live test: 1 KB payload + metadata = ~1.35 KB -> 2 WRU per PutItem, 1 RRU per StrongRead
        ddb_od = ((monthly_writes * 2) / 1e6) * 1.25 + (monthly_reads / 1e6) * 0.25 + 5.00
        ddb_prov = (((w_ops_s * 2) / 0.70) * 0.00065 + (r_ops_s / 0.70) * 0.00013) * 730 + 5.00

        rows.append({
            "workload_ops_s": total_ops_s,
            "monthly_ops_millions": round((monthly_writes + monthly_reads) / 1e6, 2),
            "cassandra_w3_baseline_usd": round(cass_w3_fixed + inter_az_cost, 2),
            "cassandra_w4_optimized_usd": round(cass_w4_fixed + inter_az_cost, 2),
            "cassandra_m6i_od_usd": round(cass_m6i_od + inter_az_cost, 2),
            "cassandra_m6i_1yr_sp_usd": round(cass_m6i_sp + inter_az_cost, 2),
            "dynamodb_ondemand_usd": round(ddb_od, 2),
            "dynamodb_provisioned_usd": round(ddb_prov, 2),
            "cheapest_option": min(
                [
                    ("DynamoDB_OnDemand", ddb_od),
                    ("DynamoDB_Provisioned", ddb_prov),
                    ("Cassandra_m6i_1YrSP", cass_m6i_sp + inter_az_cost),
                ],
                key=lambda x: x[1],
            )[0],
        })
    return rows


def audit_post_teardown_cleanup(region: str) -> list[dict]:
    ec2_res = aws_json(
        "ec2", "describe-instances", "--region", region,
        "--filters", "Name=instance-state-name,Values=pending,running,stopping,stopped",
    )
    active_ec2 = [i["InstanceId"] for r in ec2_res.get("Reservations", []) for i in r.get("Instances", [])]

    ebs_res = aws_json("ec2", "describe-volumes", "--region", region, "--filters", "Name=status,Values=available")
    unattached_ebs = [v["VolumeId"] for v in ebs_res.get("Volumes", [])]

    eips = [a.get("PublicIp", "") for a in aws_json("ec2", "describe-addresses", "--region", region).get("Addresses", [])]
    nats = [
        n["NatGatewayId"]
        for n in aws_json("ec2", "describe-nat-gateways", "--region", region, "--filter", "Name=state,Values=pending,available").get("NatGateways", [])
    ]
    tables = aws_json("dynamodb", "list-tables", "--region", region).get("TableNames", [])
    alarms = [
        a["AlarmName"]
        for a in aws_json("cloudwatch", "describe-alarms", "--region", region).get("MetricAlarms", [])
        if "cassandra-dynamodb" in a["AlarmName"]
    ]
    dashboards = [
        d["DashboardName"]
        for d in aws_json("cloudwatch", "list-dashboards", "--region", region).get("DashboardEntries", [])
        if "cassandra-dynamodb" in d["DashboardName"]
    ]
    active_stacks = [
        s["StackName"]
        for s in aws_json(
            "cloudformation", "list-stacks", "--region", region,
            "--stack-status-filter", "CREATE_COMPLETE", "UPDATE_COMPLETE", "ROLLBACK_COMPLETE",
        ).get("StackSummaries", [])
        if s["StackName"].startswith("cassandra-dynamodb")
    ]

    checks = [
        ("CLEAN-01", "Active/Stopped EC2 Instances", len(active_ec2), 0, "PASS" if len(active_ec2) == 0 else "FAIL", "0 billable EC2 compute"),
        ("CLEAN-02", "Unattached EBS Volumes", len(unattached_ebs), 0, "PASS" if len(unattached_ebs) == 0 else "FAIL", "0 orphaned gp3 volumes"),
        ("CLEAN-03", "Unassociated Elastic IPs", len(eips), 0, "PASS" if len(eips) == 0 else "FAIL", "0 idle IPv4 charges ($0.005/hr)"),
        ("CLEAN-04", "Active NAT Gateways", len(nats), 0, "PASS" if len(nats) == 0 else "FAIL", "0 NAT Gateway hourly charges ($0.045/hr)"),
        ("CLEAN-05", "Project DynamoDB Tables", len(tables), 0, "PASS" if len(tables) == 0 else "FAIL", "0 DynamoDB tables / PITR charges"),
        ("CLEAN-06", "Project CloudWatch Alarms", len(alarms), 0, "PASS" if len(alarms) == 0 else "FAIL", "0 recurring Alarm charges ($0.10/mo)"),
        ("CLEAN-07", "Project CloudWatch Dashboards", len(dashboards), 0, "PASS" if len(dashboards) == 0 else "FAIL", "0 recurring Dashboard charges ($3.00/mo)"),
        ("CLEAN-08", "Billable Compute Stacks (w2/w3/w4)", sum(1 for s in active_stacks if s != "cassandra-dynamodb-week1"), 0,
         "PASS" if all(s == "cassandra-dynamodb-week1" for s in active_stacks) else "FAIL",
         f"Remaining foundation stack: {active_stacks} ($0.00/hr idle)"),
    ]
    return [
        {
            "check_id": cid,
            "resource_category": cat,
            "observed_count": obs,
            "expected_count": exp,
            "status": st,
            "notes": notes,
        }
        for cid, cat, obs, exp, st, notes in checks
    ]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--region", default="us-east-1")
    p.add_argument("--start-date", default="2026-12-01")
    p.add_argument("--end-date", default="2026-12-30")
    args = p.parse_args()

    CSV_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    ce_data = query_cost_explorer(args.region, args.start_date, args.end_date)
    (RAW_DIR / "week4_cost_explorer_raw.json").write_text(
        json.dumps(ce_data, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    svc_rows = []
    for g in ce_data["monthly_by_service"][0]["Groups"]:
        amt = float(g["Metrics"]["UnblendedCost"]["Amount"])
        qty = float(g["Metrics"]["UsageQuantity"]["Amount"])
        svc_rows.append({
            "service": g["Keys"][0],
            "unblended_cost_usd": round(amt, 6),
            "usage_quantity": round(qty, 4),
            "period": f"{args.start_date}..{args.end_date}",
        })
    svc_rows.sort(key=lambda r: r["unblended_cost_usd"], reverse=True)
    with (CSV_DIR / "week4_aws_actual_cost_by_service.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(svc_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(svc_rows)

    tco_rows = build_tco_breakeven_rows()
    with (CSV_DIR / "week4_tco_breakeven_model.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(tco_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(tco_rows)

    cleanup_rows = audit_post_teardown_cleanup(args.region)
    with (CSV_DIR / "week4_cleanup_verification.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(cleanup_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(cleanup_rows)

    summary = {
        "audited_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_settled_mtd_usd": round(sum(r["unblended_cost_usd"] for r in svc_rows), 6),
        "cleanup_passed": sum(1 for r in cleanup_rows if r["status"] == "PASS"),
        "cleanup_total": len(cleanup_rows),
    }
    (RAW_DIR / "week4_finops_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
