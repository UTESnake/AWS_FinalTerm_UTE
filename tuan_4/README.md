# Tuần 4: Kiểm thử Tổng thể (AP1–AP4 & LogHub Apache), Tối ưu Chi phí FinOps, Dọn dẹp Tài nguyên Zero-Leak & Hoàn thiện Báo cáo/Demo

**Huỳnh Hồng Thủy (`24110345`)**, **Phạm Uyên Thư (`24110348`)** — Học phần Điện toán đám mây (Cloud Computing Đợt 2, HK1 2026–2027). GVHD: **ThS. Huỳnh Xuân Phụng**.

[Báo cáo Tuần 4](docs/FINAL_REPORT.md) · [Video Demo ≤ 10 phút (Google Drive)](https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing) · [Kịch bản Demo](docs/DEMO_SCRIPT.md) · [Báo cáo Tổng hợp Toàn Đồ án](../BAO_CAO.md) · [Tổng quan dự án](../README.md) · [Danh mục minh chứng](../docs/EVIDENCE_INDEX.md)

## Mục tiêu và phần đã thực hiện trong Tuần 4

Tuần 4 hoàn thiện **Phase 1** của đồ án trên **AWS Academy Learner Lab** (`Account 263713650682`, `us-east-1`) gồm 4 hạng mục trọng tâm:
1. **Triển khai stack tối ưu chi phí [week4-cost-optimized.yaml](infrastructure/week4-cost-optimized.yaml):** Giảm EBS `gp3` từ `98 GiB → 68 GiB` (`-30,6%`, giữ nguyên `3.000 IOPS` và mã hóa KMS), chuyển EC2 về Basic Monitoring `$0`, giảm tần suất `CWAgent` từ `10s → 60s` (`-83%` API metric) và bật **DynamoDB TTL (`ttl_epoch`)** kết hợp CQL `default_time_to_live = 2592000`.
2. **Kiểm thử nghiệm thu tổng thể đầu-cuối ([week4_overall_test.py](scripts/week4_overall_test.py)):** Kiểm chứng `100%` độ tương đương chức năng và toàn vẹn `SHA-256` trên cả **4 mẫu truy vấn `AP1–AP4`** với `1.000` sự kiện định dạng **LogHub Apache**, kèm hồi quy chịu lỗi CAP (`Healthy → Dừng Node 3 → nodetool repair -pr → Healed`).
3. **Đánh giá chi phí thực tế & Điểm hòa vốn TCO ([collect_week4_finops.py](scripts/collect_week4_finops.py)):** Truy vấn trực tiếp **AWS Cost Explorer API** (chốt MTD `$0,3436 / $50,00`), mô hình hóa điểm hòa vốn giữa Cassandra `3 × m6i.large` và DynamoDB (`~45 ops/s` vs On-Demand; `~225 ops/s` vs Provisioned).
4. **Dọn dẹp tài nguyên Zero-Leak & Chuẩn bị Demo:** Teardown sạch `cassandra-dynamodb-week4` (`DELETE_COMPLETE`), kiểm toán **`8/8 PASS`** (`0` EC2, `0` EBS mồ côi, `0` Elastic IP, `0` NAT Gateway, `0` DynamoDB, `0` Alarm/Dashboard treo phí) và hoàn thiện kịch bản video demo `08:45` ([DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)).

## Phân công và thời gian thực hiện

| Sinh viên | Phần chuyên môn chính | Phần phối hợp chung | Giờ Tuần 4 |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy (`24110345`)** | Template tối ưu chi phí [week4-cost-optimized.yaml](infrastructure/week4-cost-optimized.yaml), runbook [orchestrate_week4.ps1](scripts/orchestrate_week4.ps1), kiểm toán Cost Explorer & Zero-Leak [collect_week4_finops.py](scripts/collect_week4_finops.py) | Kịch bản demo [DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md), chụp minh chứng AWS Console và cập nhật tổng kết toàn đồ án | **9,5** |
| **Phạm Uyên Thư (`24110348`)** | Bộ kiểm thử AP1–AP4 & LogHub Apache [week4_overall_test.py](scripts/week4_overall_test.py), mô hình Break-Even TCO, trình sinh CSV/biểu đồ [generate_week4_artifacts.py](scripts/generate_week4_artifacts.py), unit tests [test_week4_acceptance_finops.py](tests/test_week4_acceptance_finops.py) và báo cáo [FINAL_REPORT.md](docs/FINAL_REPORT.md) | Rà soát phân tích kỹ thuật, kiểm toán `repository_audit.py --check` và CI GitHub Actions | **9,0** |

Tổng **18,5 giờ** trong Tuần 4 đã được hai thành viên thống nhất xác nhận (**lũy kế 4 tuần: 74,0 giờ**). Xem [Nhật ký Tuần 4](docs/WORKLOG.md) · [CSV giờ công](worklog.csv) · [Phân công Tuần 4](docs/PHAN_CONG.md).

## Kết quả triển khai, tối ưu chi phí, nghiệm thu và dọn dẹp thực tế trên AWS (`29/12/2026`)

| Nhóm hạng mục | Định danh thực tế trên AWS (`us-east-1`) | Trạng thái / Chỉ số đo đạc trực tiếp |
| --- | --- | --- |
| **CloudFormation Stack** | `cassandra-dynamodb-week4` | `CREATE_COMPLETE` (11 tài nguyên tối ưu chi phí), cuối phiên đã thu hồi **`DELETE_COMPLETE`** |
| **Cụm Cassandra (`3 × t3.large`)** | `i-0df58747426a1fdbc` (`10.20.10.234`, `1a`), `i-0dff8ce945e28e1c2` (`10.20.20.125`, `1b`), `i-06eb71708f8119b3e` (`10.20.30.142`, `1c`) | `IMDSv2=required`, **`3 × 20 GiB gp3 Encrypted`** (`68/100 GiB`, `-30,6%` EBS), Basic Monitoring (`$0`), CW Agent `60s`, cả 3 đạt `UN` |
| **Driver & DynamoDB** | `i-0ad905ae00e4015ba` (`t3.medium`, `us-east-1a`, `8 GiB gp3 Encrypted`) · `cassandra-dynamodb-lab-events` | DynamoDB bật `SSE=ENABLED` + `PITR=ENABLED` + **`TTL=ENABLED (ttl_epoch)`**; tiêu thụ `2.000,0 WCU` (`2 WCU/ghi` do Item `~1,35 KB > 1 KB`) và `970,0 RCU` |
| **Nghiệm thu `AP1–AP4` & LogHub Apache** | `1.000` ghi `AP1` + `30` `AP2` (`DESC 25`) + `30` `AP3` (dải `50`) + `100` `AP4` ([week4_access_patterns_acceptance.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_access_patterns_acceptance.csv)) | **`100% PASS`** cả 8 tổ hợp (`0` lệnh `Scan`, `100%` khớp `SHA-256`); Cassandra thắng `AP1` (`197,27 ops/s`) & `AP3` (`12,36 ms`), DynamoDB thắng `AP4` (`6,21 ms`) & `p99` ghi (`9,46 ms`) |
| **Hồi quy CAP (`Healthy → Fault → Healed`)** | `100` ops/mức (`3/3`) → dừng Node 3 `100` ops (`2/3`) → bật lại + `nodetool repair -pr` `100` ops (`3/3`) | `ONE` & `QUORUM` giữ **`100% → 100% → 100%`**; `ALL` biến thiên **`100% → 0% (fail-fast 4,0–4,8 ms) → 100%`** (`repair` xong `< 1s`) |
| **Chi phí thực tế & Điểm hòa vốn TCO** | AWS Cost Explorer (`01/12–30/12/2026`) & Billing Console ([week4_tco_breakeven_model.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_tco_breakeven_model.csv)) | Tổng chốt MTD **`$0,3436 / $50,00`** (`0,69%` ngân sách, Billing `$0.34`); điểm hòa vốn Cassandra `3×m6i.large` (1-Yr SP) tại **`~45 ops/s`** (On-Demand) và **`~225 ops/s`** (Provisioned) |
| **Kiểm toán Dọn dẹp Zero-Leak** | `CLEAN-01` → `CLEAN-08` ([week4_cleanup_verification.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_cleanup_verification.csv)) | **`8/8 PASS`** (`0` EC2, `0` EBS mồ côi, `0` Elastic IP, `0` NAT Gateway, `0` DynamoDB, `0` Alarm/Dashboard; chỉ giữ `week1` `$0,00/giờ`) |

![Độ trễ nghiệm thu 4 mẫu truy vấn AP1-AP4](results/charts/01_week4_ap1_ap4_acceptance_latency.png)

![Kho minh chứng S3 week4/ ngày 29/12/2026](results/screenshots/01_s3_week4_objects.jpg)

![Đường cong TCO và điểm hòa vốn Cassandra vs DynamoDB](results/charts/02_week4_tco_breakeven_analysis.png)

![Phân rã chi phí thực tế AWS Cost Explorer và tiết kiệm tối ưu Tuần 4](results/charts/03_week4_actual_cost_and_finops_savings.png)

![AWS Billing Console ngày 29/12/2026 chốt Month-to-date cost $0.34](results/screenshots/04_aws_billing_mtd_0_34.jpg)

![Hồi quy CAP và kiểm toán dọn dẹp tài nguyên Zero-Leak 8/8 PASS](results/charts/04_week4_cap_acceptance_and_cleanup_audit.png)

![CloudFormation DELETE_COMPLETE và 4 máy ảo EC2 Tuần 4 Terminated](results/screenshots/02_cfn_week4_delete_complete.jpg)

![Toàn bộ 4 máy EC2 Tuần 4 đã Terminated](results/screenshots/03_ec2_week4_terminated.jpg)

## Phân tích cơ chế kỹ thuật và ý nghĩa vận hành rút ra từ số đo Tuần 4

1. **Vì sao `1.000` lệnh `PutItem` payload `1 KB` lại tiêu tốn đúng `2.000,0 WCU` (`2 WCU/bản ghi`) trên Amazon DynamoDB?**
   - DynamoDB tính đơn vị ghi (`WCU/WRU`) theo **tổng kích thước toàn bộ Item** (bao gồm tên thuộc tính UTF-8 + giá trị của `pk`, `sk`, `checksum` 64 byte, `event_time`, `source_host`, `ttl_epoch`,...) rồi **làm tròn lên theo bội số `1 KB`**. Dù phần `payload` đúng `1.024 byte`, tổng kích thước bản ghi thực tế đạt `~1,35 KB > 1,00 KB`, khiến mỗi lượt ghi bị tính thành `2 WCU`, làm tăng gấp đôi chi phí ghi so với ước tính thô theo payload.
   - *Ý nghĩa vận hành (So What):* Khi đưa hệ thống event-log lên DynamoDB Production, cần rút gọn tên thuộc tính (ví dụ `p`, `cs`, `ts`) hoặc nén `payload` (`gzip`/`zstd`) để giữ tổng kích thước Item dưới ngưỡng `1.024 byte` — tối ưu này cắt giảm ngay **50% hóa đơn ghi DynamoDB**.
2. **Vì sao Cassandra (`CL=QUORUM`) nhanh hơn ở `AP1` (ghi) và `AP3` (dải 50 sự kiện), còn DynamoDB (`StrongRead`) thắng ở `AP4` (tra cứu điểm) và độ trễ đuôi `p99` ghi?**
   - Trên Cassandra, đường ghi chỉ ghi nối tiếp (*append-only*) vào `CommitLog` + chèn vào `Memtable` trên RAM nên đạt `197,27 ops/s` (`mean 5,067 ms`), nhưng `p99` (`15,208 ms`) rộng hơn DynamoDB (`9,464 ms`) do nhiễu GC JVM và độ trễ đồng bộ liên AZ. Ở `AP3` (đọc dải 50 bản ghi liên tiếp trong cùng phân vùng ngày), Cassandra đọc tuần tự trên cùng khối Memtable/SSTable theo thứ tự clustering `event_time DESC` nên nhanh hơn **28,1%** (`12,364 ms` so với `15,840 ms` của DynamoDB `Query` phải đọc nhiều trang 4 KB và giải mã JSON HTTP). Ngược lại, ở `AP4` (`GetItem` 1 bản ghi), tầng định tuyến phân tán quản lý của DynamoDB (`6,205 ms`) nhanh hơn Cassandra `CL=QUORUM` (`8,497 ms`, phải đọc digest từ 2 replica và kiểm tra read-repair).
3. **Vì sao tối ưu EBS `98 → 68 GiB`, tắt Detailed Monitoring, giãn CWAgent `10s → 60s` và bật DynamoDB TTL giảm `73,0%` chi phí phụ trợ mà không ảnh hưởng hiệu năng, và đâu là điểm hòa vốn TCO?**
   - Mọi ổ `EBS gp3` đều cấp sẵn baseline `3.000 IOPS` & `125 MB/s` độc lập với dung lượng (`20 GiB` hay `30 GiB`), nên giảm dung lượng đĩa tiết kiệm ngay `30,6%` phí lưu trữ mà không suy giảm I/O ghi `CommitLog`/SSTable. DynamoDB TTL (`ttl_epoch`) tự động xóa log quá hạn 30 ngày ở hậu trường với **`0 WCU`**, còn `TWCS` + `default_time_to_live = 2592000` trên Cassandra cho phép drop nguyên file SSTable mà không sinh *Tombstone* nặng đĩa.
   - *Quy tắc chọn kiến trúc theo điểm hòa vốn TCO:* Dưới **`~45 ops/s`** (hoặc tải đột biến *spiky*), ưu tiên **DynamoDB On-Demand**; từ **`45 – 225 ops/s`** tải đều, ưu tiên **DynamoDB Provisioned (Auto Scaling 70%)**; từ **`> 225 ops/s`** liên tục 24/7 (điển hình `2.500 ops/s`), cụm **Cassandra `3 × m6i.large` (1-Yr Savings Plan, `$325,37/tháng`)** rẻ hơn **`5,7×` đến `27,8×`** so với DynamoDB (`$1.869 – $9.038/tháng`).

## Sáu bảng CSV và bốn biểu đồ Tuần 4

| Tệp CSV nguồn | Quy mô | Nội dung đối chiếu |
| --- | --- | --- |
| [week4_access_patterns_acceptance.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_access_patterns_acceptance.csv) | 8 dòng | Nghiệm thu AP1–AP4 với 1.000 sự kiện LogHub Apache trên Cassandra `CL=QUORUM` và DynamoDB `StrongRead` |
| [week4_cap_regression_summary.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_cap_regression_summary.csv) | 18 dòng | Hồi quy CAP qua 3 chặng `Healthy → Degraded → Healed` ở `ONE`, `QUORUM`, `ALL` |
| [week4_aws_actual_cost_by_service.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_aws_actual_cost_by_service.csv) | 14 dòng | Chi phí thực tế chốt từ AWS Cost Explorer API (`2026-12-01..2026-12-30`, tổng `$0,343603`) |
| [week4_tco_breakeven_model.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_tco_breakeven_model.csv) | 9 dòng | Mô hình TCO hàng tháng từ `10` đến `5.000 ops/s` giữa Cassandra (`t3.large`/`m6i.large`) và DynamoDB (`On-Demand`/`Provisioned`) |
| [week4_cleanup_verification.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_cleanup_verification.csv) | 8 dòng | Kiểm toán Zero-Leak sau teardown (`CLEAN-01` → `CLEAN-08`, `8/8 PASS`) |
| [week4_project_longitudinal_summary.csv](docs/Bao_cao_tuan_4_CSV_24110345_24110348/week4_project_longitudinal_summary.csv) | 4 dòng | Tổng hợp lũy tiến kết quả, hạ tầng, chi phí và giờ công qua cả 4 tuần (`74,0h`) |

## Chạy kiểm thử, tối ưu và dọn dẹp tài nguyên

```powershell
# 1. Kiểm toán ngoại tuyến toàn bộ CSV SHA-256 catalog, unit tests 4 tuần và cfn-lint 4 templates
python tuan_1/scripts/repository_audit.py --check
python -m unittest discover -s tuan_4/tests -v
cfn-lint --template tuan_4/infrastructure/week4-cost-optimized.yaml --regions us-east-1

# 2. Tái tạo bảng CSV tổng hợp và 4 biểu đồ PNG Tuần 4
python tuan_4/scripts/generate_week4_artifacts.py

# 3. Chạy kiểm toán Cost Explorer & Zero-Leak Cleanup sau teardown
python tuan_4/scripts/collect_week4_finops.py --region us-east-1
```

## Definition of Done (Tiêu chí hoàn thành Tuần 4)

- [x] Triển khai stack tối ưu chi phí `cassandra-dynamodb-week4` (`68 GiB` EBS gp3 Encrypted, Basic Monitoring `$0`, CWAgent `60s`, DynamoDB `SSE + PITR + TTL`), `cfn-lint` đạt exit code `0`.
- [x] Nghiệm thu **`100% PASS`** cả 4 mẫu truy vấn `AP1–AP4` với `1.000` sự kiện định dạng LogHub Apache (`0` lệnh `Scan` trên DynamoDB, `100%` khớp `SHA-256`) và hồi quy chịu lỗi CAP (`QUORUM 100%`, `ALL 100% → 0% → 100%` sau `nodetool repair -pr`).
- [x] Hoàn thiện đánh giá chi phí thực tế từ AWS Cost Explorer (`$0,3436 / $50,00` MTD) và mô hình TCO Break-Even (`~45 ops/s` vs On-Demand, `~225 ops/s` vs Provisioned) kèm phân tích cơ chế kỹ thuật *Why & So What*.
- [x] Dọn dẹp hoàn toàn tài nguyên tính phí (`DELETE_COMPLETE`, kiểm toán Zero-Leak **`8/8 PASS`**, `0` EC2/EBS/EIP/NAT/DynamoDB/Alarm/Dashboard tồn dư) kèm 4 ảnh chụp AWS Console nhúng inline.
- [x] Hoàn thiện báo cáo tổng kết toàn đồ án ([BAO_CAO.md](../BAO_CAO.md), [README.md](../README.md)), kịch bản video demo `08:45` ([DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)), kiểm toán `46` CSV khớp `SHA-256`, `20/20` unit tests PASS và ghi nhận `18,5 giờ` Tuần 4 (`74,0 giờ` lũy kế 4 tuần).

## Liên kết minh chứng để sao chép

- **Báo cáo Kiểm thử Tổng thể, FinOps & Tổng kết Tuần 4 (`FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/FINAL_REPORT.md).
- **Trang tổng quan Tuần 4 (`tuan_4/README.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/README.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/README.md).
- **Video Demo Đồ án (≤ 10 phút, Google Drive):** [https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing](https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing).
- **Kịch bản Video Demo ≤ 10 phút (`DEMO_SCRIPT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/DEMO_SCRIPT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/DEMO_SCRIPT.md).
- **Template CloudFormation Tối ưu Chi phí (`week4-cost-optimized.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/infrastructure/week4-cost-optimized.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/infrastructure/week4-cost-optimized.yaml).
- **Sáu bảng CSV kết quả Tuần 4:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/docs/Bao_cao_tuan_4_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/docs/Bao_cao_tuan_4_CSV_24110345_24110348).
- **Bốn biểu đồ PNG phân tích Tuần 4:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/charts).
- **Bốn ảnh chụp AWS Console Tuần 4 (S3 `week4/`, CFN `DELETE_COMPLETE`, EC2 `Terminated`, Billing `$0.34`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/screenshots](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/screenshots).
- **Nhật ký và phân công Tuần 4 (18,5 giờ; lũy kế 74,0 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/WORKLOG.md).
