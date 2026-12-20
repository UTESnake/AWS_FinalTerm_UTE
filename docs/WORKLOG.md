# Nhật ký công việc và phân công toàn dự án

**Học phần:** Điện toán đám mây — Cloud Computing Đợt 2, HK1 năm học 2026–2027  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Đề tài:** 3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB (Group: Databases)  
**Kho mã nguồn:** [https://github.com/UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE)

## 1. Bảng tổng hợp giờ công theo tuần

| Sinh viên | MSSV | Vai trò chuyên môn chính | Tuần 1 | Tuần 2 | Tuần 3 | Tổng đã xác nhận |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **Huỳnh Hồng Thủy** | `24110345` | CloudFormation IaC (nền tảng, cụm EC2/DynamoDB & bảo mật/giám sát), VPC 3 AZ, SG, CloudWatch Unified Agent/Dashboard/Alarms, tự động hóa SSM và teardown | **9,5 giờ** | **9,0 giờ** | **9,5 giờ** | **28,0 giờ** |
| **Phạm Uyên Thư** | `24110348` | Lược đồ CQL & PK/SK, pipeline tích hợp đối soát `SHA-256`, benchmark `cassandra-stress`, kiểm toán 15 chốt bảo mật, phân tích CAP/CloudWatch/FinOps, CSV/biểu đồ & báo cáo | **9,0 giờ** | **9,0 giờ** | **9,5 giờ** | **27,5 giờ** |
| **Toàn nhóm** | — | Thiết kế kiến trúc, triển khai & đo đạc trực tiếp trên AWS Learner Lab và hoàn thiện hồ sơ bảo vệ | **18,5 giờ** | **18,0 giờ** | **19,0 giờ** | **55,5 giờ** |

Nguồn dữ liệu máy đọc được: [worklog.csv](../worklog.csv), [tuan_1/worklog.csv](../tuan_1/worklog.csv), [tuan_2/worklog.csv](../tuan_2/worklog.csv) và [tuan_3/worklog.csv](../tuan_3/worklog.csv). Công cụ kiểm toán tự động [repository_audit.py](../tuan_1/scripts/repository_audit.py) đối chiếu tổng giờ công của từng thành viên đạt ngưỡng tối thiểu `≥ 8,0 giờ/tuần` và xác minh toàn bộ đường dẫn minh chứng đều tồn tại trong repository.

## 2. Truy vết sản phẩm theo thành viên (Tuần 1 – Tuần 3)

| Giai đoạn | Thành viên | Sản phẩm chính đã bàn giao | Tệp đối chiếu trong repository |
| --- | --- | --- | --- |
| **Tuần 1** | **Huỳnh Hồng Thủy (`24110345`)** | Template CloudFormation 19 tài nguyên, quy ước 6 thẻ tag (`Owner=24110345-24110348`), script triển khai/kiểm chứng/thu hồi và JSON đọc lại từ AWS `us-east-1` | [week1-foundation.yaml](../tuan_1/infrastructure/week1-foundation.yaml) · [deploy.ps1](../tuan_1/scripts/deploy.ps1) · [verify.ps1](../tuan_1/scripts/verify.ps1) · [week1-live-verification.json](../tuan_1/results/week1-live-verification.json) |
| **Tuần 1** | **Phạm Uyên Thư (`24110348`)** | Lược đồ Cassandra CQL (`RF=3`, `TWCS`), thiết kế bảng DynamoDB (`pk`/`sk`), ma trận Quorum CAP, mô hình FinOps, 6 bảng CSV, 6 biểu đồ PNG và báo cáo Tuần 1 | [cassandra-schema.cql](../tuan_1/infrastructure/cassandra-schema.cql) · [dynamodb-eventlog-schema.json](../tuan_1/infrastructure/dynamodb-eventlog-schema.json) · [6 CSV Tuần 1](../tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) · [FINAL_REPORT.md](../tuan_1/docs/FINAL_REPORT.md) |
| **Tuần 2** | **Huỳnh Hồng Thủy (`24110345`)** | Template `week2-cluster.yaml` dựng `3 × t3.large` (Cassandra `4.1.7`, `RF=3`) + `1 × t3.medium` + DynamoDB, điều phối qua SSM, dừng Node 3 kiểm thử chịu lỗi và teardown stack | [week2-cluster.yaml](../tuan_2/infrastructure/week2-cluster.yaml) · [week2_cluster_inventory.csv](../tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv) · [8 ảnh minh chứng](../tuan_2/results/screenshots/) |
| **Tuần 2** | **Phạm Uyên Thư (`24110348`)** | Trình benchmark `run_benchmark.py`, đo `cassandra-stress` (`CL=QUORUM`), 6 bảng CSV, 4 biểu đồ PNG, phân tích chuyên sâu `CL=ALL` & hướng dẫn chọn Consistency Level theo workload | [run_benchmark.py](../tuan_2/scripts/run_benchmark.py) · [CONSISTENCY_AND_WORKLOAD_ANALYSIS.md](../tuan_2/docs/CONSISTENCY_AND_WORKLOAD_ANALYSIS.md) · [6 CSV Tuần 2](../tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/) · [FINAL_REPORT.md](../tuan_2/docs/FINAL_REPORT.md) |
| **Tuần 3** | **Huỳnh Hồng Thủy (`24110345`)** | Template `week3-monitoring-security.yaml` (IMDSv2, EBS KMS, DynamoDB SSE+PITR, CW Unified Agent, Dashboard 5 khung, 4 Alarms, Log MetricFilter), tự động hóa tự phục hồi `orchestrate_week3.ps1` và teardown | [week3-monitoring-security.yaml](../tuan_3/infrastructure/week3-monitoring-security.yaml) · [orchestrate_week3.ps1](../tuan_3/scripts/orchestrate_week3.ps1) · [week3_alarms_and_logs_audit.csv](../tuan_3/docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_alarms_and_logs_audit.csv) |
| **Tuần 3** | **Phạm Uyên Thư (`24110348`)** | Pipeline đối soát `SHA-256` & đẩy SLI `week3_integrated_pipeline.py`, kiểm toán 15 chốt bảo mật & trích xuất CloudWatch `collect_week3_telemetry.py`, 6 CSV, 6 PNG, unit tests và báo cáo phân tích Tuần 3 | [week3_integrated_pipeline.py](../tuan_3/scripts/week3_integrated_pipeline.py) · [collect_week3_telemetry.py](../tuan_3/scripts/collect_week3_telemetry.py) · [6 CSV Tuần 3](../tuan_3/docs/Bao_cao_tuan_3_CSV_24110345_24110348/) · [FINAL_REPORT.md](../tuan_3/docs/FINAL_REPORT.md) |
