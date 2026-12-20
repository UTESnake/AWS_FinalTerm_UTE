# Nhật ký công việc Tuần 3

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*Group: Databases*)  
**Sinh viên thực hiện:** Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`)  
**Tổng giờ công Tuần 3 đã xác nhận:** **19,0 giờ** (`9,5 giờ` + `9,5 giờ`)

| Mã việc | Nội dung công việc chi tiết | Phụ trách | Giờ công | Sản phẩm đối chiếu |
| --- | --- | --- | ---: | --- |
| `W3-01` | Thiết kế `week3-monitoring-security.yaml` tích hợp cứng hóa bảo mật (`IMDSv2`, `EBS gp3 Encrypted`, `DynamoDB SSE + PITR`) và `1-min Detailed Monitoring` | Huỳnh Hồng Thủy (`24110345`) | 3,5 | [week3-monitoring-security.yaml](../infrastructure/week3-monitoring-security.yaml) |
| `W3-02` | Cấu hình `amazon-cloudwatch-agent` (`10s` metrics + log streaming), CloudWatch Dashboard 5 khung, 4 CloudWatch Alarms và Log MetricFilter | Huỳnh Hồng Thủy (`24110345`) | 3,0 | [week3_alarms_and_logs_audit.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_alarms_and_logs_audit.csv) |
| `W3-03` | Xây dựng kịch bản tự động hóa Zero-SSH `orchestrate_week3.ps1` (tiêm lỗi dừng Node 3, tự phục hồi `nodetool repair -pr`, đồng bộ S3 và teardown stack) | Huỳnh Hồng Thủy (`24110345`) | 3,0 | [orchestrate_week3.ps1](../scripts/orchestrate_week3.ps1) · [week3_cost_and_finops_summary.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cost_and_finops_summary.csv) |
| `W3-04` | Phát triển `week3_integrated_pipeline.py` thực thi đối soát `SHA-256` hai chiều qua 3 chặng `Healthy → Degraded → Healed` và xuất bản custom SLI lên CloudWatch | Phạm Uyên Thư (`24110348`) | 3,5 | [week3_integrated_pipeline.py](../scripts/week3_integrated_pipeline.py) · [week3_e2e_integration_summary.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_e2e_integration_summary.csv) |
| `W3-05` | Xây dựng `collect_week3_telemetry.py` kiểm toán trực tiếp 15 chốt bảo mật (`15/15 PASS`), trích xuất 47 chuỗi chỉ số và kết xuất đồ thị gốc từ AWS CloudWatch API | Phạm Uyên Thư (`24110348`) | 3,0 | [collect_week3_telemetry.py](../scripts/collect_week3_telemetry.py) · [week3_cloudwatch_metrics.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cloudwatch_metrics.csv) |
| `W3-06` | Viết `generate_week3_artifacts.py`, bộ unit tests `test_week3_monitoring_security.py` và biên soạn báo cáo phân tích cơ chế hệ thống `FINAL_REPORT.md` | Phạm Uyên Thư (`24110348`) | 3,0 | [generate_week3_artifacts.py](../scripts/generate_week3_artifacts.py) · [test_week3_monitoring_security.py](../tests/test_week3_monitoring_security.py) · [FINAL_REPORT.md](FINAL_REPORT.md) |
