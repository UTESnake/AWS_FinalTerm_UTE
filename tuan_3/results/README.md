# Kết quả đo đạc, kiểm toán bảo mật và telemetry CloudWatch Tuần 3

Thư mục `tuan_3/results/` lưu trữ toàn bộ dữ liệu gốc đồng bộ từ `s3://cassandra-dynamodb-lab-263713650682-us-east-1-evidence/week3/` trong phiên thực nghiệm ngày `20/12/2026`:

- [raw_s3/](raw_s3/) — Dữ liệu raw từng thao tác qua 3 giai đoạn (`w3_healthy_3_nodes_raw.csv`, `w3_degraded_2_nodes_raw.csv`, `w3_healed_3_nodes_raw.csv`), 2 tệp log `cassandra-stress` (`10.000` ops `CL=QUORUM`), log sự kiện JSON `integration.log` và thư mục `telemetry/` chứa JSON Dashboard sống, manifest `SHA-256` (`week3_s3_manifest.json`) cùng dữ liệu CloudWatch.
- [charts/](charts/) — Sáu hình phân tích PNG (4 biểu đồ Matplotlib tổng hợp từ CSV + 2 đồ thị thời gian thực kết xuất trực tiếp từ máy chủ Amazon CloudWatch qua API `GetMetricWidgetImage`).
- [screenshots/](screenshots/) — Năm ảnh chụp màn hình AWS Console (`Account ID: 2637-1365-0682`, `us-east-1`, `20/12/2026`) xác nhận S3 `week3/` (14 objects), 4 luồng CloudWatch Logs, CloudFormation `DELETE_COMPLETE`, 4 máy EC2 `Terminated` và Billing Console (`$0.16` MTD).
- [aws_cost_explorer_week3.json](aws_cost_explorer_week3.json) — Kết quả truy vấn trực tiếp AWS Cost Explorer API trước khi thu hồi stack `cassandra-dynamodb-week3`.
