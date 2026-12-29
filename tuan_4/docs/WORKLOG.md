# Nhật ký công việc Tuần 4 (Worklog)

**Giai đoạn:** Tuần 4 — Kiểm thử tổng thể, Tối ưu chi phí, Dọn dẹp tài nguyên & Hoàn thiện Báo cáo/Demo  
**Tổng thời lượng Tuần 4:** **18,5 giờ** (`9,5 giờ` Huỳnh Hồng Thủy + `9,0 giờ` Phạm Uyên Thư)  
**Tổng lũy kế toàn đồ án (Tuần 1–4):** **74,0 giờ** (`37,5 giờ` Huỳnh Hồng Thủy + `36,5 giờ` Phạm Uyên Thư)

| Sinh viên | MSSV | Hạng mục thực hiện | Minh chứng tương ứng | Giờ |
| --- | --- | --- | --- | ---: |
| Huỳnh Hồng Thủy | `24110345` | Thiết kế template CloudFormation tối ưu chi phí (`68 GiB` EBS gp3, Basic Monitoring, CWAgent `60s`, DynamoDB TTL `ttl_epoch`), triển khai `cassandra-dynamodb-week4`, tự động hóa SSM & teardown `DELETE_COMPLETE`, chạy kiểm toán Cost Explorer & Zero-Leak `8/8 PASS` | [week4-cost-optimized.yaml](../infrastructure/week4-cost-optimized.yaml) · [orchestrate_week4.ps1](../scripts/orchestrate_week4.ps1) · [collect_week4_finops.py](../scripts/collect_week4_finops.py) · [week4_cleanup_verification.csv](Bao_cao_tuan_4_CSV_24110345_24110348/week4_cleanup_verification.csv) | **9,5** |
| Phạm Uyên Thư | `24110348` | Xây dựng bộ kiểm thử nghiệm thu AP1–AP4 & 1.000 sự kiện LogHub Apache, hồi quy CAP, mô hình điểm hòa vốn TCO Break-Even, trình sinh 6 CSV & 4 biểu đồ PNG, unit tests Tuần 4, kịch bản demo `08:45` và biên soạn báo cáo tổng kết | [week4_overall_test.py](../scripts/week4_overall_test.py) · [generate_week4_artifacts.py](../scripts/generate_week4_artifacts.py) · [test_week4_acceptance_finops.py](../tests/test_week4_acceptance_finops.py) · [FINAL_REPORT.md](FINAL_REPORT.md) · [DEMO_SCRIPT.md](DEMO_SCRIPT.md) | **9,0** |
