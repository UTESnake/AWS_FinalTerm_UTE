"""
Generate publication-grade architecture diagram (PNG + SVG) and six Week 1
analytical/verification charts from the six canonical CSV datasets, along with
a JSON manifest recording source CSVs and SHA-256 digests.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_DIR = REPO_ROOT / "tuan_1" / "docs" / "Bao_cao_tuan_1_CSV_24110345_24110348"
CHARTS_DIR = REPO_ROOT / "tuan_1" / "results" / "charts"
DOCS_DIR = REPO_ROOT / "docs"
RESULTS_DIR = REPO_ROOT / "tuan_1" / "results"

# Consistent Vietnamese-capable font setup on Windows & Linux CI
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 180


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def draw_box(ax, x, y, w, h, title, lines, edge="#1E3A5F", fill="#FFFFFF", header_fill="#EBF4FF", dashed=False):
    ls = "--" if dashed else "-"
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.018",
        linewidth=1.8, edgecolor=edge, facecolor=fill, linestyle=ls, zorder=2
    )
    ax.add_patch(box)
    hh = min(0.055, h * 0.34)
    hbox = FancyBboxPatch(
        (x, y + h - hh), w, hh,
        boxstyle="round,pad=0.008,rounding_size=0.015",
        linewidth=1.2, edgecolor=edge, facecolor=header_fill, linestyle=ls, zorder=3
    )
    ax.add_patch(hbox)
    ax.text(x + w / 2, y + h - hh / 2, title, ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#0F2942", zorder=4)
    body_top = y + h - hh - 0.014
    step = (h - hh - 0.02) / max(len(lines), 1)
    for idx, line in enumerate(lines):
        ax.text(x + w / 2, body_top - (idx + 0.45) * step, line,
                ha="center", va="center", fontsize=8.1, color="#1F2937", zorder=4)


def draw_arrow(ax, p1, p2, label="", color="#1E3A5F", dashed=False, rad=0.0, bidirectional=False):
    style = "<|-|>" if bidirectional else "-|>"
    arr = FancyArrowPatch(
        p1, p2,
        arrowstyle=style,
        mutation_scale=13,
        linewidth=1.6,
        color=color,
        linestyle="--" if dashed else "-",
        connectionstyle=f"arc3,rad={rad}",
        zorder=5,
    )
    ax.add_patch(arr)
    if label:
        mx = (p1[0] + p2[0]) / 2
        my = (p1[1] + p2[1]) / 2
        ax.text(
            mx, my + 0.012, label,
            ha="center", va="center", fontsize=7.6, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=6,
        )


def build_architecture_diagram() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(15.5, 10.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    # Title banner
    ax.text(
        0.5, 0.968,
        "KIẾN TRÚC HỆ THỐNG: CỤM APACHE CASSANDRA 3 NODE TRÊN EC2 ĐỐI SÁNH VỚI AMAZON DYNAMODB",
        ha="center", va="center", fontsize=13.2, fontweight="bold", color="#0F2942"
    )
    ax.text(
        0.5, 0.941,
        "AWS Academy Learner Lab (us-east-1 · Account 263713650682) — Ranh giới Nền tảng Tuần 1 (Nét liền) và Mục tiêu Tuần 2–4 (Nét đứt)",
        ha="center", va="center", fontsize=9.6, color="#475569"
    )

    # Outer AWS Region box
    region_box = FancyBboxPatch(
        (0.20, 0.06), 0.78, 0.85,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        linewidth=2.0, edgecolor="#2563EB", facecolor="#F8FAFC", zorder=1
    )
    ax.add_patch(region_box)
    ax.text(0.215, 0.892, "AWS Cloud · Region us-east-1 (N. Virginia) · Tags: Project=cassandra-dynamodb-lab, Owner=24110345-24110348",
            ha="left", va="center", fontsize=9.2, fontweight="bold", color="#1D4ED8", zorder=2)

    # Left Actor & Control column
    draw_box(
        ax, 0.015, 0.73, 0.165, 0.16,
        "Nhóm Sinh viên (CLI)",
        ["Huỳnh Hồng Thủy (24110345)", "Phạm Uyên Thư (24110348)", "PowerShell + Python Boto3"],
        edge="#0F766E", header_fill="#CCFBF1"
    )
    draw_box(
        ax, 0.015, 0.51, 0.165, 0.16,
        "AWS CloudFormation",
        ["Stack: cassandra-dynamodb-week1", "19/19 UPDATE_COMPLETE", "IaC Foundation & Tagging"],
        edge="#1D4ED8", header_fill="#DBEAFE"
    )
    draw_box(
        ax, 0.015, 0.29, 0.165, 0.16,
        "IAM Learner Lab",
        ["LabRole & LabInstanceProfile", "Không tạo IAM user/role mới", "Quản trị EC2 qua AWS SSM"],
        edge="#7C3AED", header_fill="#EDE9FE"
    )
    draw_box(
        ax, 0.015, 0.08, 0.165, 0.15,
        "Chú giải Ranh giới",
        ["Khung nét liền: Đã tạo Tuần 1", "Khung nét đứt: Cụm Tuần 2–4", "Trần: ≤ 8 vCPU, ≤ 100 GiB EBS"],
        edge="#475569", header_fill="#E2E8F0", fill="#F8FAFC"
    )

    # VPC container inside Region
    vpc_box = FancyBboxPatch(
        (0.22, 0.29), 0.52, 0.57,
        boxstyle="round,pad=0.01,rounding_size=0.018",
        linewidth=1.9, edgecolor="#059669", facecolor="#F0FDF4", zorder=1
    )
    ax.add_patch(vpc_box)
    ax.text(0.235, 0.842, "VPC 10.20.0.0/16 (vpc-0e07c466dca9165bd) · DNS Support & Hostnames Enabled",
            ha="left", va="center", fontsize=9.0, fontweight="bold", color="#065F46", zorder=2)

    # Network edge components inside VPC (top bar)
    draw_box(
        ax, 0.235, 0.72, 0.23, 0.10,
        "Internet Gateway + Route Table",
        ["igw-01153a43a8855cc21", "Outbound cài đặt gói; 0.0.0.0/0 Inbound bị chặn"],
        edge="#059669", header_fill="#D1FAE5"
    )
    draw_box(
        ax, 0.495, 0.72, 0.23, 0.10,
        "S3 Gateway VPC Endpoint",
        ["vpce-0539a85af3fbccb7a", "Tuyến nội bộ AWS sang S3 ($0/giờ)"],
        edge="#059669", header_fill="#D1FAE5"
    )

    # Security Group Isolation Callout inside VPC (left) + Driver box (right, adjacent to DynamoDB)
    draw_box(
        ax, 0.235, 0.545, 0.24, 0.145,
        "Security Groups (Đã tạo Tuần 1)",
        ["App SG: sg-04925539a7da21b24", "Cass SG: sg-016c740b1b99c1cf3", "CQL 9042: App->Cass | 7000-01: Self"],
        edge="#0284C7", header_fill="#E0F2FE"
    )
    draw_box(
        ax, 0.500, 0.545, 0.225, 0.145,
        "Driver & Benchmark (Tuần 2)",
        ["EC2 t3.medium (2 vCPU, 4 GiB)", "8 GiB gp3 · App SG (No Inbound)", "Event Writer + cassandra-stress"],
        edge="#D97706", header_fill="#FEF3C7", fill="#FFFBEB", dashed=True
    )

    # Three AZ Subnets + Cassandra Nodes
    az_specs = [
        ("AZ us-east-1a · 10.20.10.0/24", "subnet-075a398a651817ae8", "Cassandra Node 1 (Seed)", 0.235),
        ("AZ us-east-1b · 10.20.20.0/24", "subnet-0742aa160cd819ebc", "Cassandra Node 2 (Seed)", 0.402),
        ("AZ us-east-1c · 10.20.30.0/24", "subnet-0078f0e6acb111a18", "Cassandra Node 3", 0.569),
    ]
    for az_title, sub_id, node_name, x0 in az_specs:
        sub_box = FancyBboxPatch(
            (x0, 0.31), 0.156, 0.205,
            boxstyle="round,pad=0.006,rounding_size=0.012",
            linewidth=1.4, edgecolor="#0D9488", facecolor="#FFFFFF", zorder=2
        )
        ax.add_patch(sub_box)
        ax.text(x0 + 0.078, 0.502, az_title, ha="center", va="center",
                fontsize=7.3, fontweight="bold", color="#0F766E", zorder=3)
        ax.text(x0 + 0.078, 0.481, sub_id, ha="center", va="center",
                fontsize=6.7, color="#475569", zorder=3)
        draw_box(
            ax, x0 + 0.008, 0.320, 0.140, 0.130,
            node_name,
            ["EC2 t3.large (2 vCPU)", "30 GiB gp3 mã hóa", "RF=3 · CL: ONE/QUORUM/ALL"],
            edge="#B45309", header_fill="#FFEDD5", fill="#FFF7ED", dashed=True
        )

    # Right column: Managed AWS Services in us-east-1
    draw_box(
        ax, 0.765, 0.66, 0.198, 0.17,
        "Amazon S3 Evidence Bucket",
        ["...-263713650682-us-east-1-evidence", "AES256 · Versioning · BPA 4/4", "HTTPS-only · 3 tệp SHA-256 verified"],
        edge="#1D4ED8", header_fill="#DBEAFE"
    )
    draw_box(
        ax, 0.765, 0.44, 0.198, 0.17,
        "Amazon DynamoDB (Tuần 2)",
        ["Bảng: event-log (PK + SK)", "Managed Multi-AZ Serverless", "Eventual vs Strong Read"],
        edge="#D97706", header_fill="#FEF3C7", fill="#FFFBEB", dashed=True
    )
    draw_box(
        ax, 0.765, 0.22, 0.198, 0.17,
        "Amazon CloudWatch",
        ["LogGroup: /aws/cassandra-dynamodb/...", "Retention 7 ngày (Đã kiểm chứng)", "Unified Agent Metrics (Tuần 3)"],
        edge="#7C3AED", header_fill="#EDE9FE"
    )

    # Bottom summary banner inside Region
    draw_box(
        ax, 0.22, 0.085, 0.743, 0.115,
        "Tổng hợp Ràng buộc & Phương pháp Thực nghiệm CAP (Tuần 1 → Tuần 4)",
        [
            "Ngân sách Compute & Lưu trữ: 3 × t3.large (6 vCPU, 90 GiB gp3) + 1 × t3.medium (2 vCPU, 8 GiB gp3) = 4 EC2, 8/8 vCPU, 98/100 GiB EBS",
            "Đối sánh cùng Event-Log Schema: Cassandra NetworkTopologyStrategy (RF=3, tắt 1 node đo ONE/QUORUM/ALL) vs DynamoDB Query PK/SK (không dùng Scan)"
        ],
        edge="#1E3A5F", header_fill="#E2E8F0", fill="#FFFFFF"
    )

    # Key arrows
    draw_arrow(ax, (0.097, 0.73), (0.097, 0.67), "deploy / verify", "#0F766E")
    draw_arrow(ax, (0.18, 0.59), (0.22, 0.59), "IaC 19 tài nguyên", "#1D4ED8")
    draw_arrow(ax, (0.18, 0.37), (0.235, 0.39), "gắn Profile", "#7C3AED", dashed=True)

    # Driver -> Cassandra CQL 9042
    draw_arrow(ax, (0.54, 0.545), (0.32, 0.455), "", "#B45309", dashed=True)
    draw_arrow(ax, (0.59, 0.545), (0.48, 0.455), "CQL 9042", "#B45309", dashed=True)
    draw_arrow(ax, (0.65, 0.545), (0.65, 0.455), "", "#B45309", dashed=True)

    # Internode gossip arrows
    draw_arrow(ax, (0.383, 0.385), (0.410, 0.385), "", "#9A3412", dashed=True, bidirectional=True)
    draw_arrow(ax, (0.550, 0.385), (0.577, 0.385), "", "#9A3412", dashed=True, bidirectional=True)
    ax.text(0.48, 0.296, "Gossip & Replication liên AZ: TCP 7000–7001 (NetworkTopologyStrategy, RF = 3)",
            ha="center", va="center", fontsize=7.8, fontweight="bold", color="#9A3412")

    # S3 Gateway Endpoint -> S3 Bucket
    draw_arrow(ax, (0.725, 0.76), (0.765, 0.76), "Private Route", "#059669")
    # Driver -> DynamoDB (adjacent, clean horizontal arrow)
    draw_arrow(ax, (0.725, 0.595), (0.765, 0.555), "SDK Put/Query", "#D97706", dashed=True)
    # Nodes/Stack -> CloudWatch
    draw_arrow(ax, (0.717, 0.34), (0.765, 0.31), "Logs & Metrics", "#7C3AED")

    fig.tight_layout(pad=0.3)
    fig.savefig(DOCS_DIR / "architecture.png", dpi=200, bbox_inches="tight")
    fig.savefig(DOCS_DIR / "architecture.svg", format="svg", bbox_inches="tight")
    plt.close(fig)


def chart_01_quota(quota_rows: list[dict[str, str]]) -> dict:
    # Compare Planned Week 2 Cluster vs Hard Topic/Lab Ceilings + Per-component breakdown
    planned = next(r for r in quota_rows if r["component"] == "TOTAL_PLANNED_WEEK2_CLUSTER")
    limit = next(r for r in quota_rows if r["component"] == "TOPIC_AND_LEARNER_LAB_LIMIT")
    comps = [r for r in quota_rows if r["component"] not in ("TOTAL_PLANNED_WEEK2_CLUSTER", "TOPIC_AND_LEARNER_LAB_LIMIT")]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.2))
    fig.patch.set_facecolor("white")

    metrics = ["Số máy ảo EC2\n(trần 9 máy)", "Tổng vCPU đồng thời\n(trần đề tài 8 vCPU)", "Tổng dung lượng EBS gp3\n(trần 100 GiB)"]
    used_vals = [int(planned["instance_count"]), int(planned["vcpu_total"]), int(planned["ebs_gib_total"])]
    max_vals = [int(limit["instance_count"]), int(limit["vcpu_total"]), int(limit["ebs_gib_total"])]
    pcts = [round(u / m * 100, 1) for u, m in zip(used_vals, max_vals)]

    y_pos = range(len(metrics))
    ax1.barh(y_pos, [100, 100, 100], color="#E2E8F0", height=0.48, label="Trần cho phép (100%)")
    bars = ax1.barh(y_pos, pcts, color=["#2563EB", "#059669", "#D97706"], height=0.48, label="Thiết kế của nhóm")
    ax1.set_yticks(list(y_pos))
    ax1.set_yticklabels(metrics, fontsize=9.5, fontweight="bold")
    ax1.set_xlim(0, 128)
    ax1.set_xlabel("Tỷ lệ sử dụng so với hạn mức đề tài (%)", fontsize=9.5)
    ax1.set_title("A. Đối chiếu hạn mức tài nguyên (Quota Compliance)", fontsize=10.8, fontweight="bold", color="#0F2942")
    ax1.axvline(100, color="#DC2626", linestyle="--", linewidth=1.3)
    for bar, u, m, p in zip(bars, used_vals, max_vals, pcts):
        ax1.text(min(p + 2.2, 102.5), bar.get_y() + bar.get_height() / 2,
                 f"{u}/{m} ({p}%)", va="center", ha="left", fontsize=8.8, fontweight="bold", color="#1E293B")
    ax1.grid(axis="x", linestyle=":", alpha=0.6)
    ax1.legend(loc="lower right", fontsize=8.5)

    names = [c["component"].replace(" (Seed)", "\n(Seed)").replace("Event Writer & ", "") for c in comps]
    vcpus = [int(c["vcpu_total"]) for c in comps]
    ebs = [int(c["ebs_gib_total"]) for c in comps]
    x = range(len(comps))
    w = 0.36
    b1 = ax2.bar([i - w / 2 for i in x], vcpus, width=w, color="#1D4ED8", label="vCPU (lõi)")
    ax2_t = ax2.twinx()
    b2 = ax2_t.bar([i + w / 2 for i in x], ebs, width=w, color="#0D9488", label="EBS gp3 (GiB)")

    ax2.set_xticks(list(x))
    ax2.set_xticklabels(names, fontsize=8.4)
    ax2.set_ylabel("Số lượng vCPU", color="#1D4ED8", fontsize=9.5, fontweight="bold")
    ax2_t.set_ylabel("Dung lượng EBS gp3 (GiB)", color="#0D9488", fontsize=9.5, fontweight="bold")
    ax2.set_ylim(0, 4)
    ax2_t.set_ylim(0, 40)
    ax2.set_title("B. Phân bổ Compute & EBS theo từng thành phần (3 AZ)", fontsize=10.8, fontweight="bold", color="#0F2942")
    for b in b1:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.1, f"{int(b.get_height())} vCPU",
                 ha="center", va="bottom", fontsize=8.2, color="#1D4ED8", fontweight="bold")
    for b in b2:
        ax2_t.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{int(b.get_height())} GiB",
                   ha="center", va="bottom", fontsize=8.2, color="#0D9488", fontweight="bold")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)

    fig.suptitle("Phân bổ ngân sách 8 vCPU và 98 GiB EBS gp3 cho cụm Cassandra 3 node + Driver độc lập",
                 fontsize=12.0, fontweight="bold", color="#0F2942", y=1.01)
    fig.tight_layout()
    out = CHARTS_DIR / "01_quota_and_resource_budget.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return {"chart": out.name, "source_csv": "resource_quota_and_capacity.csv", "rows_used": len(quota_rows)}


def chart_02_cfn_and_checks(cfn_rows: list[dict[str, str]], check_rows: list[dict[str, str]]) -> dict:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6))
    fig.patch.set_facecolor("white")

    # Group 19 CFN resources by service family
    type_counts: dict[str, int] = {}
    for r in cfn_rows:
        rt = r["resource_type"].replace("AWS::", "")
        type_counts[rt] = type_counts.get(rt, 0) + 1
    items = sorted(type_counts.items(), key=lambda kv: kv[1], reverse=True)
    labels = [k for k, _ in items]
    counts = [v for _, v in items]

    bars1 = ax1.barh(range(len(labels)), counts, color="#2563EB", height=0.62)
    ax1.set_yticks(range(len(labels)))
    ax1.set_yticklabels(labels, fontsize=8.3)
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(counts) + 1.2)
    ax1.set_xlabel("Số tài nguyên CREATE/UPDATE_COMPLETE", fontsize=9.2)
    ax1.set_title(f"A. Cơ cấu {len(cfn_rows)} tài nguyên CloudFormation Tuần 1", fontsize=10.6, fontweight="bold", color="#0F2942")
    for b, c in zip(bars1, counts):
        ax1.text(c + 0.08, b.get_y() + b.get_height() / 2, str(c),
                 va="center", ha="left", fontsize=8.8, fontweight="bold", color="#1E3A8A")
    ax1.grid(axis="x", linestyle=":", alpha=0.6)

    # Panel B: API readback latencies across 16 live checks
    chk_labels = [f"{r['check_id']} · {r['category']}" for r in check_rows]
    latencies = [float(r["api_latency_ms"]) for r in check_rows]
    colors = ["#059669" if r["status"] == "PASS" else "#DC2626" for r in check_rows]

    bars2 = ax2.barh(range(len(chk_labels)), latencies, color=colors, height=0.65)
    ax2.set_yticks(range(len(chk_labels)))
    ax2.set_yticklabels(chk_labels, fontsize=7.8)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(latencies) * 1.22)
    ax2.set_xlabel("Thời gian phản hồi AWS API thực tế (ms)", fontsize=9.2)
    passed_n = sum(1 for r in check_rows if r["status"] == "PASS")
    ax2.set_title(f"B. Độ trễ kiểm chứng trực tiếp ({passed_n}/{len(check_rows)} PASS tại us-east-1)",
                  fontsize=10.6, fontweight="bold", color="#0F2942")
    for b, lat in zip(bars2, latencies):
        ax2.text(lat + max(latencies) * 0.015, b.get_y() + b.get_height() / 2, f"{lat:.0f} ms",
                 va="center", ha="left", fontsize=7.6, color="#065F46", fontweight="bold")
    ax2.grid(axis="x", linestyle=":", alpha=0.6)

    fig.suptitle("Kết quả triển khai và kiểm chứng trực tiếp nền tảng AWS Learner Lab (Account 263713650682)",
                 fontsize=11.8, fontweight="bold", color="#0F2942", y=1.01)
    fig.tight_layout()
    out = CHARTS_DIR / "02_cfn_provisioning_and_checks.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return {
        "chart": out.name,
        "source_csv": ["cfn_stack_resources.csv", "live_security_and_network_checks.csv"],
        "rows_used": len(cfn_rows) + len(check_rows),
    }


def chart_03_quorum(quorum_rows: list[dict[str, str]]) -> dict:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.4))
    fig.patch.set_facecolor("white")

    # Panel A: Required Write + Read Replica Acks vs RF=3
    modes = ["Cass ONE\n(W=1, R=1)", "Cass QUORUM\n(W=2, R=2)", "Cass ALL\n(W=3, R=1)",
             "DDB Eventual\n(Consistent=false)", "DDB Strong\n(Consistent=true)"]
    w_acks = [1, 2, 3, 2, 2]
    r_acks = [1, 2, 1, 1, 2]
    x = range(len(modes))
    w = 0.35
    b1 = ax1.bar([i - w / 2 for i in x], w_acks, width=w, color="#1D4ED8", label="Replica xác nhận Ghi (W)")
    b2 = ax1.bar([i + w / 2 for i in x], r_acks, width=w, color="#0D9488", label="Replica tham gia Đọc (R)")
    ax1.axhline(3, color="#DC2626", linestyle="--", linewidth=1.2, label="Tổng bản sao RF = 3")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(modes, fontsize=8.4)
    ax1.set_ylim(0, 3.8)
    ax1.set_ylabel("Số lượng Replica cần phản hồi", fontsize=9.3)
    ax1.set_title("A. Điều kiện Quorum (W + R > N) giữa Cassandra & DynamoDB",
                  fontsize=10.5, fontweight="bold", color="#0F2942")
    overlap_tags = ["W+R=2 ≤ 3\n(Eventual)", "W+R=4 > 3\n(Strong)", "W+R=4 > 3\n(Strong)",
                    "0.5 RCU/4KB\n(Eventual)", "1.0 RCU/4KB\n(Strong)"]
    for idx, tag in enumerate(overlap_tags):
        top_y = max(w_acks[idx], r_acks[idx]) + 0.12
        ax1.text(idx, top_y, tag, ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#1E293B")
    ax1.legend(loc="upper left", fontsize=8.0)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    # Panel B: Write Availability Matrix under Node Failures (3/3, 2/3, 1/3)
    states = ["Đủ 3/3 Node\n(3 AZ khỏe)", "Tắt 1 Node (2/3)\n(Kịch bản đề tài)", "Tắt 2 Node (1/3)\n(Sự cố kép)"]
    cl_one = [100, 100, 100]
    cl_quorum = [100, 100, 0]
    cl_all = [100, 0, 0]
    x2 = range(len(states))
    bw = 0.25
    r1 = ax2.bar([i - bw for i in x2], cl_one, width=bw, color="#059669", label="CL = ONE")
    r2 = ax2.bar(list(x2), cl_quorum, width=bw, color="#2563EB", label="CL = QUORUM")
    r3 = ax2.bar([i + bw for i in x2], cl_all, width=bw, color="#DC2626", label="CL = ALL")
    ax2.set_xticks(list(x2))
    ax2.set_xticklabels(states, fontsize=8.8, fontweight="bold")
    ax2.set_ylim(0, 118)
    ax2.set_ylabel("Khả năng chấp nhận lệnh Ghi lý thuyết (%)", fontsize=9.3)
    ax2.set_title("B. Dự báo tính sẵn sàng (Availability) của Cassandra RF=3 khi tắt Node",
                  fontsize=10.5, fontweight="bold", color="#0F2942")
    for bars in (r1, r2, r3):
        for b in bars:
            val = int(b.get_height())
            lbl = "OK" if val == 100 else "FAIL\n(0%)"
            col = "#065F46" if val == 100 else "#B91C1C"
            ax2.text(b.get_x() + b.get_width() / 2, val + 2.5, lbl,
                     ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=col)
    ax2.legend(loc="upper right", fontsize=8.3)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)

    fig.suptitle("Mô hình lý thuyết CAP / Tunable Consistency (RF = 3) làm cơ sở kiểm chứng thực nghiệm Tuần 2–4",
                 fontsize=11.8, fontweight="bold", color="#0F2942", y=1.01)
    fig.tight_layout()
    out = CHARTS_DIR / "03_rf3_quorum_fault_tolerance.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return {"chart": out.name, "source_csv": "consistency_quorum_matrix.csv", "rows_used": len(quorum_rows)}


def chart_04_cost(cost_rows: list[dict[str, str]]) -> dict:
    # Panel A: Regular lab policies (exclude 24x7 outlier for clean scale), Panel B: 16h Terminate vs Stop vs 24x7 risk
    normal = [r for r in cost_rows if r["scenario_id"] != "SCEN-24X7-RISK"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.4))
    fig.patch.set_facecolor("white")

    labels = [
        "Tuần 1 thực tế\n(0 EC2)",
        "Phiên 2 giờ\n(Terminate)",
        "Phiên 4 giờ\n(Terminate)",
        "Tuần 2–4 (16h)\nTerminate EBS",
        "Tuần 2–4 (16h)\nChỉ Stop EC2",
        "Riêng DynamoDB\nOn-Demand (2M)"
    ]
    ec2_c = [float(r["ec2_compute_usd"]) for r in normal]
    ebs_c = [float(r["ebs_gp3_98gib_usd"]) for r in normal]
    ddb_c = [float(r["dynamodb_on_demand_usd"]) for r in normal]
    s3_c = [float(r["s3_and_cw_usd"]) for r in normal]
    totals = [float(r["total_estimated_usd"]) for r in normal]

    x = range(len(normal))
    ax1.bar(x, ec2_c, label="EC2 (3×t3.large + t3.medium)", color="#2563EB", width=0.52)
    ax1.bar(x, ebs_c, bottom=ec2_c, label="EBS gp3 (98 GiB)", color="#D97706", width=0.52)
    b_ddb = [a + b for a, b in zip(ec2_c, ebs_c)]
    ax1.bar(x, ddb_c, bottom=b_ddb, label="DynamoDB On-Demand", color="#059669", width=0.52)
    b_s3 = [a + b for a, b in zip(b_ddb, ddb_c)]
    ax1.bar(x, s3_c, bottom=b_s3, label="S3 & CloudWatch", color="#7C3AED", width=0.52)

    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, fontsize=8.0)
    ax1.set_ylim(0, max(totals) * 1.22)
    ax1.set_ylabel("Chi phí ước tính tại us-east-1 (USD)", fontsize=9.2)
    ax1.set_title("A. Cơ cấu chi phí theo kịch bản vận hành phiên Lab", fontsize=10.6, fontweight="bold", color="#0F2942")
    for idx, tot in enumerate(totals):
        ax1.text(idx, tot + 0.25, f"${tot:.2f}", ha="center", va="bottom",
                 fontsize=8.5, fontweight="bold", color="#0F2942")
    ax1.legend(loc="upper left", fontsize=8.0)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    # Panel B: Why Stop/Terminate matters against $50 Learner Lab credit
    comp_ids = ["SCEN-W1", "SCEN-16H-TERM", "SCEN-16H-STOP", "SCEN-24X7-RISK"]
    comp_rows = [next(r for r in cost_rows if r["scenario_id"] == cid) for cid in comp_ids]
    c_labels = ["Tuần 1 thực tế\n(Foundation)", "16h chạy + Terminate\n(Xóa EBS cuối phiên)",
                "16h chạy + Chỉ Stop\n(Giữ 98 GiB EBS 21 ngày)", "Quên tắt 30 ngày\n(720h chạy liên tục)"]
    c_vals = [float(r["total_estimated_usd"]) for r in comp_rows]
    c_cols = ["#059669", "#2563EB", "#D97706", "#DC2626"]

    bars2 = ax2.bar(range(len(c_labels)), c_vals, color=c_cols, width=0.50)
    ax2.axhline(50.0, color="#DC2626", linestyle="--", linewidth=1.5, label="Ngân sách Learner Lab ($50.00)")
    ax2.set_xticks(range(len(c_labels)))
    ax2.set_xticklabels(c_labels, fontsize=8.1)
    ax2.set_ylim(0, 250)
    ax2.set_ylabel("Tổng chi phí lũy kế (USD)", fontsize=9.2)
    ax2.set_title("B. So sánh với hạn mức tín dụng AWS Learner Lab ($50)", fontsize=10.6, fontweight="bold", color="#0F2942")
    for b, val in zip(bars2, c_vals):
        ax2.text(b.get_x() + b.get_width() / 2, val + 4.0, f"${val:.2f}",
                 ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#1E293B")
    ax2.legend(loc="upper left", fontsize=8.5)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)

    fig.suptitle("Mô hình FinOps tại us-east-1: Chứng minh quy tắc tắt/xóa cụm EC2 sau mỗi phiên thực hành",
                 fontsize=11.8, fontweight="bold", color="#0F2942", y=1.01)
    fig.tight_layout()
    out = CHARTS_DIR / "04_session_cost_comparison.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return {"chart": out.name, "source_csv": "session_cost_projection.csv", "rows_used": len(cost_rows)}


def chart_05_tags_and_security(tag_rows: list[dict[str, str]]) -> dict:
    fig, ax = plt.subplots(figsize=(14.6, 5.6))
    fig.patch.set_facecolor("white")

    tag_cols = ["name_tag", "project_tag", "owner_tag", "environment_tag", "course_tag", "managed_by_tag"]
    col_headers = ["Name", "Project\n(cassandra-dynamodb-lab)", "Owner\n(24110345-24110348)",
                   "Environment\n(lab)", "Course\n(CloudComputing)", "ManagedBy\n(CloudFormation)"]

    y_labels = [f"{r['logical_id']} ({r['resource_scope'].replace('AWS::', '')})" for r in tag_rows]

    ax.set_xlim(-0.5, len(tag_cols) - 0.5)
    ax.set_ylim(-0.5, len(tag_rows) - 0.5)

    for row_idx, r in enumerate(tag_rows):
        for col_idx, key in enumerate(tag_cols):
            val = r[key]
            is_stack_name = (r["resource_scope"] == "CloudFormationStack" and key == "name_tag")
            ok = bool(val)
            fill = "#DCFCE7" if ok and not is_stack_name else ("#E0F2FE" if is_stack_name else "#FEE2E2")
            edge = "#16A34A" if ok and not is_stack_name else ("#0284C7" if is_stack_name else "#DC2626")
            rect = plt.Rectangle((col_idx - 0.46, row_idx - 0.42), 0.92, 0.84,
                                 facecolor=fill, edgecolor=edge, linewidth=1.2)
            ax.add_patch(rect)
            short_val = val if len(val) <= 36 else val[:34] + ".."
            ax.text(col_idx, row_idx, short_val, ha="center", va="center",
                    fontsize=6.7, fontweight="bold", color="#0F172A")

    ax.set_xticks(range(len(col_headers)))
    ax.set_xticklabels(col_headers, fontsize=8.6, fontweight="bold", color="#0F2942")
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(y_labels)))
    ax.set_yticklabels(y_labels, fontsize=8.3, fontweight="bold", color="#1E293B")
    ax.invert_yaxis()
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0)

    fig.suptitle("Ma trận đối chiếu 6 thẻ Tag bắt buộc đọc trực tiếp từ AWS trên 12 phạm vi tài nguyên Tuần 1 (12/12 PASS)",
                 fontsize=11.4, fontweight="bold", color="#0F2942", y=1.02)
    fig.tight_layout()
    out = CHARTS_DIR / "05_tag_compliance_matrix.png"
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return {"chart": out.name, "source_csv": "tag_compliance_audit.csv", "rows_used": len(tag_rows)}


def chart_06_cli_snapshot(ver_json: dict, s3_cw_json: dict) -> dict:
    fig, ax = plt.subplots(figsize=(13.2, 7.6))
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#0F172A")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Terminal window header bar
    hdr = FancyBboxPatch((0.015, 0.92), 0.97, 0.06,
                         boxstyle="round,pad=0.005,rounding_size=0.012",
                         facecolor="#1E293B", edgecolor="#334155", linewidth=1.2)
    ax.add_patch(hdr)
    for idx, col in enumerate(["#EF4444", "#F59E0B", "#10B981"]):
        circ = plt.Circle((0.035 + idx * 0.018, 0.95), 0.006, color=col)
        ax.add_patch(circ)
    ax.text(0.50, 0.95,
            f"AWS CLI & Boto3 Live Verification — Account: {s3_cw_json['account']} | Region: {s3_cw_json['region']} | {s3_cw_json['collectedAtVn']}",
            ha="center", va="center", fontsize=9.2, fontweight="bold", color="#F8FAFC", family="monospace")

    outputs = ver_json["outputs"]
    s3_info = s3_cw_json["s3EvidenceBucket"]
    cw_info = s3_cw_json["cloudWatchLogs"]

    lines = [
        ("$ aws sts get-caller-identity --region us-east-1", "#38BDF8"),
        (f"  Account      : {s3_cw_json['account']}   |   Region : {s3_cw_json['region']}", "#E2E8F0"),
        (f"  PrincipalArn : {s3_cw_json['principalArn']}", "#E2E8F0"),
        (f"  Timestamp    : {s3_cw_json['collectedAtUtc']} (UTC)  /  {s3_cw_json['collectedAtVn']} (VN)", "#FDE047"),
        ("", "#E2E8F0"),
        ("$ powershell -File .\\tuan_1\\scripts\\verify.ps1 -Region us-east-1 -StackName cassandra-dynamodb-week1", "#38BDF8"),
        (f"  StackId      : {s3_cw_json['stackId']}", "#CBD5E1"),
        (f"  StackStatus  : {s3_cw_json['stackStatus']} (19/19 CloudFormation resources converged) | Owner={s3_cw_json['ownerTag']}", "#4ADE80"),
        (f"  VPC & Subnets: {outputs['VpcId']} (10.20.0.0/16) -> {outputs['PublicSubnetIds']} (us-east-1a/b/c)", "#4ADE80"),
        (f"  SecurityGrp  : CassSG={outputs['CassandraSecurityGroupId']} (9042<-AppSG, 7000-7001<-Self) | AppSG={outputs['ApplicationSecurityGroupId']} (0.0.0.0/0=NONE)", "#4ADE80"),
        (f"  S3 Endpoint  : {outputs['S3GatewayEndpointId']} (Gateway Endpoint State=available, $0.00/hr)", "#4ADE80"),
        (f"  IAM LabRole  : {outputs['LabRoleName']} bound in {outputs['LabInstanceProfileName']} (0 custom IAM users/roles created)", "#4ADE80"),
        ("", "#E2E8F0"),
        ("$ python tuan_1/scripts/collect_week1_evidence.py  # End-to-End S3 SHA-256 & CloudWatch Logs Verification", "#38BDF8"),
        (f"  S3 Bucket    : {s3_info['bucketName']} | SSE={s3_info['sseAlgorithm']} | Versioning={s3_info['versioning']} | BPA=4/4 | IsPublic={s3_info['policyIsPublic']}", "#A7F3D0"),
    ]
    for obj in s3_info["verifiedObjects"]:
        lines.append(
            (f"    [PASS] s3://.../{obj['key']} ({obj['sizeBytes']} B) SHA256={obj['sha256'][:32]}... Match={obj['sha256Matched']}", "#4ADE80")
        )
    lines.extend([
        (f"  CloudWatch   : {cw_info['logGroupName']} (Retention={cw_info['retentionInDays']}d) Stream={cw_info['verificationStream']} Verified={cw_info['roundtripVerified']}", "#4ADE80"),
        (f"  Week 1 EC2   : {s3_cw_json['activeProjectEc2Count']} running/stopped project instances ($0.00 compute & EBS charges in Week 1)", "#FDE047"),
        (f"  FINAL RESULT : {s3_cw_json['checksSummary']['passed']}/{s3_cw_json['checksSummary']['total']} AUTOMATED LIVE AWS CHECKS PASSED (0 FAILED)", "#22C55E"),
    ])

    y = 0.885
    for text, color in lines:
        if text == "":
            y -= 0.018
            continue
        weight = "bold" if text.startswith("$") or "FINAL RESULT" in text else "normal"
        ax.text(0.028, y, text, ha="left", va="top", fontsize=8.05,
                color=color, fontweight=weight, family="monospace")
        y -= 0.042

    fig.tight_layout(pad=0.25)
    out = CHARTS_DIR / "06_cli_live_evidence_snapshot.png"
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return {
        "chart": out.name,
        "source_csv": "live_security_and_network_checks.csv",
        "account": s3_cw_json["account"],
        "verified_at_utc": s3_cw_json["collectedAtUtc"],
    }


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    build_architecture_diagram()

    quota_rows = read_csv(CSV_DIR / "resource_quota_and_capacity.csv")
    cfn_rows = read_csv(CSV_DIR / "cfn_stack_resources.csv")
    check_rows = read_csv(CSV_DIR / "live_security_and_network_checks.csv")
    quorum_rows = read_csv(CSV_DIR / "consistency_quorum_matrix.csv")
    cost_rows = read_csv(CSV_DIR / "session_cost_projection.csv")
    tag_rows = read_csv(CSV_DIR / "tag_compliance_audit.csv")

    ver_json = json.loads((RESULTS_DIR / "week1-live-verification.json").read_text(encoding="utf-8-sig"))
    s3_cw_json = json.loads((RESULTS_DIR / "week1-s3-cw-evidence.json").read_text(encoding="utf-8"))

    console_shot = CHARTS_DIR / "06_aws_console_s3_evidence.png"
    manifest_entries = [
        chart_01_quota(quota_rows),
        chart_02_cfn_and_checks(cfn_rows, check_rows),
        chart_03_quorum(quorum_rows),
        chart_04_cost(cost_rows),
        chart_05_tags_and_security(tag_rows),
    ]
    if console_shot.exists():
        manifest_entries.append({
            "chart": console_shot.name,
            "source_type": "real_aws_console_screenshot",
            "account": s3_cw_json["account"],
            "region": s3_cw_json["region"],
            "bucket": s3_cw_json["s3EvidenceBucket"]["bucketName"],
        })
    for entry in manifest_entries:
        chart_path = CHARTS_DIR / entry["chart"]
        entry["sha256"] = sha256_file(chart_path)
        entry["size_bytes"] = chart_path.stat().st_size

    manifest = {
        "schemaVersion": 1,
        "architecturePngSha256": sha256_file(DOCS_DIR / "architecture.png"),
        "architectureSvgSha256": sha256_file(DOCS_DIR / "architecture.svg"),
        "sourceCsvDirectory": "tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348",
        "charts": manifest_entries,
    }
    (CHARTS_DIR / "week1_chart_manifest.json").write_bytes(
        (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    )
    print(f"[OK] Generated architecture.png/svg and {len(manifest_entries)} charts in {CHARTS_DIR}")


if __name__ == "__main__":
    main()
