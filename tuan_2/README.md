# Tuần 2 — Triển khai cụm Cassandra 3 Node (`RF=3`, `CL=QUORUM`), đo đạc đối sánh với DynamoDB & Teardown

Thư mục `tuan_2/` chứa toàn bộ mã nguồn IaC, script benchmark, dữ liệu đo đạc thực nghiệm (CSV/log), biểu đồ trực quan hóa và báo cáo học thuật của **Tuần 2**.

## Điều hướng nhanh Tuần 2

| Hạng mục | Tệp / Thư mục | Mô tả |
| --- | --- | --- |
| **Báo cáo Tuần 2** | [tuan_2/docs/FINAL_REPORT.md](docs/FINAL_REPORT.md) | Báo cáo kết quả đo đạc thực nghiệm Tuần 2 (không lặp lại số Tuần 1) |
| **Hạ tầng IaC Tuần 2** | [tuan_2/infrastructure/week2-cluster.yaml](infrastructure/week2-cluster.yaml) | CloudFormation triển khai `3 × t3.large` + `1 × t3.medium` + bảng DynamoDB |
| **Script Benchmark** | [tuan_2/scripts/run_benchmark.py](scripts/run_benchmark.py) | Đo latency (`mean`, `p50`, `p95`, `p99`), throughput và availability trên Cassandra & DynamoDB |
| **Script Biểu đồ & CSV** | [tuan_2/scripts/generate_week2_artifacts.py](scripts/generate_week2_artifacts.py) | Tổng hợp 5 tệp CSV báo cáo và 4 biểu đồ PNG |
| **Bộ CSV kết quả Tuần 2** | [tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/](docs/Bao_cao_tuan_2_CSV_24110345_24110348/) | 5 tệp CSV tổng hợp benchmark, `cassandra-stress`, CAP matrix, inventory, chi phí |
| **Dữ liệu thô & Log** | [tuan_2/results/healthy/](results/healthy/) · [tuan_2/results/degraded/](results/degraded/) | Dữ liệu raw từng request và log `cassandra-stress` |
| **Biểu đồ PNG Tuần 2** | [tuan_2/results/charts/](results/charts/) | 4 biểu đồ đối sánh latency, throughput, `cassandra-stress` và test tắt 1 node |
| **Ảnh chụp AWS Console** | [tuan_2/results/screenshots/](results/screenshots/) | 7 ảnh chụp S3 `week2/`, EC2 `Terminated`, DynamoDB `0` bảng, CFN `DELETE_COMPLETE`, Cost Explorer |
| **Nhật ký giờ công Tuần 2** | [tuan_2/worklog.csv](worklog.csv) | Ghi nhận phân công và giờ công Tuần 2 của 2 thành viên |
