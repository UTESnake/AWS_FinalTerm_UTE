# Phân công công việc Tuần 4 — Kiểm thử tổng thể, Tối ưu chi phí, Dọn dẹp tài nguyên & Hoàn thiện Báo cáo/Demo

**Nhóm thực hiện:** Huỳnh Hồng Thủy (`24110345`) · Phạm Uyên Thư (`24110348`)  
**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 2026–2027)  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Tổng giờ công Tuần 4:** **18,5 giờ** (`9,5 giờ` Huỳnh Hồng Thủy + `9,0 giờ` Phạm Uyên Thư) · **Lũy kế toàn đồ án (Tuần 1–4): 74,0 giờ**.

| Sinh viên | MSSV | Vai trò & Hạng mục phụ trách chính trong Tuần 4 | Hạng mục phối hợp chung | Giờ Tuần 4 |
| --- | --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy** | `24110345` | Thiết kế template tối ưu chi phí [week4-cost-optimized.yaml](../infrastructure/week4-cost-optimized.yaml) (giảm EBS `98 → 68 GiB`, tắt Detailed Monitoring, CWAgent `60s`, bật DynamoDB TTL `ttl_epoch`); điều phối triển khai & teardown [orchestrate_week4.ps1](../scripts/orchestrate_week4.ps1); kiểm toán dọn dẹp `8/8` Zero-Leak & Cost Explorer [collect_week4_finops.py](../scripts/collect_week4_finops.py) | Kịch bản demo [DEMO_SCRIPT.md](DEMO_SCRIPT.md), chụp minh chứng AWS Console Tuần 4, cập nhật [BAO_CAO.md](../../BAO_CAO.md) và [README.md](../../README.md) | **9,5** |
| **Phạm Uyên Thư** | `24110348` | Xây dựng bộ kiểm thử nghiệm thu đầu-cuối AP1–AP4 & LogHub Apache [week4_overall_test.py](../scripts/week4_overall_test.py); mô hình hóa điểm hòa vốn TCO (Break-Even) Cassandra vs DynamoDB; viết trình sinh 6 CSV & 4 biểu đồ [generate_week4_artifacts.py](../scripts/generate_week4_artifacts.py), unit tests [test_week4_acceptance_finops.py](../tests/test_week4_acceptance_finops.py) và báo cáo tổng kết [FINAL_REPORT.md](FINAL_REPORT.md) | Rà soát phân tích chuyên sâu FinOps/CAP, kiểm tra `repository_audit.py --check`, `cfn-lint` 4 templates và khớp toàn bộ liên kết minh chứng | **9,0** |

## Tiêu chí nghiệm thu cá nhân Tuần 4
- Cả hai thành viên đều vượt mức tối thiểu `8,0 giờ/tuần` (`9,5h` và `9,0h`).
- Mọi kết quả đo đạc, kiểm toán chi phí, kiểm toán dọn dẹp tài nguyên và báo cáo tổng kết đều nằm gọn trong `tuan_4/`, có commit tách bạch theo từng giai đoạn (`feat`, `data`, `test`, `docs`) và vượt qua CI tự động trên GitHub Actions.
