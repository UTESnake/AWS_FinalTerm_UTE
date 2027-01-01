# Báo cáo Tuần 4 — Kiểm thử Tổng thể, Tối ưu Chi phí (FinOps), Dọn dẹp Tài nguyên & Tổng kết Đồ án

**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 năm học 2026–2027)  
**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*Group: Databases*)  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Sinh viên thực hiện:** Huỳnh Hồng Thủy (`24110345`) · Phạm Uyên Thư (`24110348`)  
**Video Demo Đồ án (≤ 10 phút):** [https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing](https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing)  
**Phiên kiểm thử trực tiếp trên AWS:** Ngày **29/12/2026** tại **Account `263713650682`**, Region **`us-east-1`** (`cassandra-dynamodb-week4`, cuối phiên đã thu hồi `DELETE_COMPLETE`).

---

## 1. Mục tiêu và kiến trúc tối ưu chi phí Tuần 4

Tuần 4 khép lại **Phase 1** của đồ án với bốn trọng tâm kỹ thuật bắt buộc: **(1) Kiểm thử nghiệm thu tổng thể đầu-cuối (*Overall Acceptance Testing*)** cho toàn bộ 4 mẫu truy vấn `AP1–AP4` trên tập dữ liệu nhật ký thực tế định dạng **LogHub Apache** (`1.000` sự kiện chuẩn hóa `1 KB`, tỷ lệ `NOTICE/ERROR` theo bộ `Apache.tar.gz`) kèm hồi quy chịu lỗi CAP; **(2) Tối ưu chi phí (*Cost Optimization / FinOps*)** trực tiếp trên template CloudFormation [week4-cost-optimized.yaml](../infrastructure/week4-cost-optimized.yaml) và xây dựng mô hình **Tổng chi phí sở hữu (TCO) & Điểm hòa vốn (*Break-Even Point*)** giữa cụm Cassandra tự quản lý và Amazon DynamoDB; **(3) Dọn dẹp tài nguyên & kiểm toán Zero-Leak**; và **(4) Hoàn thiện báo cáo tổng kết cùng kịch bản demo dưới 10 phút** ([DEMO_SCRIPT.md](DEMO_SCRIPT.md)).

### Những tối ưu hạ tầng đã áp dụng thực tế trong `week4-cost-optimized.yaml`

| Thành phần tối ưu | Cấu hình Tuần 3 (Baseline) | Cấu hình Tuần 4 (Cost-Optimized) | Mức tiết kiệm & Ý nghĩa kỹ thuật |
| --- | --- | --- | --- |
| **EBS gp3 trên 3 node Cassandra** | `3 × 30 GiB + 8 GiB` = `98 GiB` (`$7,84/tháng`) | `3 × 20 GiB + 8 GiB` = **`68 GiB`** (`$5,44/tháng`, vẫn giữ `Encrypted=true`) | **Giảm 30,6% chi phí EBS** mà **không mất IOPS** vì mọi ổ `gp3` đều có sẵn baseline `3.000 IOPS` & `125 MB/s` bất kể dung lượng `20 GiB` hay `30 GiB`. |
| **EC2 Monitoring Tier** | Detailed Monitoring `1 phút` (`4 × $2,10 = $8,40/tháng`) | **Basic Monitoring `5 phút` (`$0,00/tháng`)** kết hợp `CWAgent` | **Giảm 100% phụ phí Detailed Monitoring**; mọi cảnh báo sự cố tầng ứng dụng vẫn phản hồi trong `60s` nhờ custom SLI Alarm. |
| **CloudWatch Agent Interval** | `10s` (`6` lần gửi metric/phút/node) | **`60s`** (`1` lần gửi metric/phút/node) | **Giảm 6× số lượng lời gọi API `PutMetricData`**, cắt giảm ~83% chi phí custom metric cho vận hành dài hạn. |
| **Vòng đời dữ liệu (TTL)** | Không bật TTL tự động trên DynamoDB | Bật **`TimeToLiveSpecification` (`ttl_epoch`, 30 ngày)** + CQL `default_time_to_live = 2592000` | Tự động xóa log hết hạn ở hậu trường trên DynamoDB với **chi phí `0 WCU`**, kết hợp `TWCS` (1 ngày/SSTable) trên Cassandra cho phép drop nguyên file SSTable mà không sinh *Tombstone* nặng đĩa. |

---

## 2. Kết quả Kiểm thử Nghiệm thu Tổng thể (`AP1–AP4` & LogHub Apache)

Cụm tối ưu chi phí `cassandra-dynamodb-week4` gồm 3 node Cassandra `4.1.7` (`10.20.10.234` tại `us-east-1a`, `10.20.20.125` tại `us-east-1b`, `10.20.30.142` tại `us-east-1c` — cả 3 đạt `UN`) và bảng DynamoDB `cassandra-dynamodb-lab-events` (bật `SSE + PITR + TTL`) đã chạy trọn vẹn bộ kiểm thử [week4_overall_test.py](../scripts/week4_overall_test.py):

| Mẫu truy vấn (Access Pattern) | Động cơ (Engine) | Số lượt | Đạt | Throughput (`ops/s`) | Mean (`ms`) | p50 (`ms`) | p95 (`ms`) | p99 (`ms`) | Consumed Capacity |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **AP1: Ghi 1.000 sự kiện LogHub Apache** | Cassandra (`CL=QUORUM`) | 1.000 | **100%** | **197,27** | **5,067** | 4,513 | 9,118 | 15,208 | `—` |
| **AP1: Ghi 1.000 sự kiện LogHub Apache** | DynamoDB (`PAY_PER_REQUEST`) | 1.000 | **100%** | 170,73 | 5,854 | 5,600 | **7,177** | **9,464** | **`2.000,0 WCU`** |
| **AP2: Đọc 25 sự kiện mới nhất (`DESC`)** | Cassandra (`CL=QUORUM`) | 30 | **100%** | 84,40 | 11,848 | 9,093 | 23,320 | 27,608 | `—` |
| **AP2: Đọc 25 sự kiện mới nhất (`DESC`)** | DynamoDB (`StrongRead`) | 30 | **100%** | **105,36** | **9,492** | 7,638 | **16,528** | 29,862 | `970,0 RCU` (gộp AP2–4) |
| **AP3: Truy vấn dải thời gian (50 bản ghi)** | Cassandra (`CL=QUORUM`) | 30 | **100%** | **80,88** | **12,364** | 11,433 | **23,743** | **32,706** | `—` |
| **AP3: Truy vấn dải thời gian (50 bản ghi)** | DynamoDB (`StrongRead`) | 30 | **100%** | 63,13 | 15,840 | 12,565 | 27,793 | 37,118 | *(không dùng `Scan`)* |
| **AP4: Tra cứu điểm + đối soát `SHA-256`** | Cassandra (`CL=QUORUM`) | 100 | **100%** | 117,70 | 8,497 | 7,002 | 16,630 | 20,801 | `—` |
| **AP4: Tra cứu điểm + đối soát `SHA-256`** | DynamoDB (`StrongRead`) | 100 | **100%** | **161,16** | **6,205** | 4,567 | **14,259** | 27,040 | *(đã xác nhận `ttl_epoch`)* |

![Độ trễ nghiệm thu 4 mẫu truy vấn AP1-AP4 giữa Cassandra RF=3 và DynamoDB](../results/charts/01_week4_ap1_ap4_acceptance_latency.png)

*Hình 1. Độ trễ `Mean` và `p95` trên cả 4 mẫu truy vấn nghiệp vụ AP1–AP4. Nguồn: [week4_access_patterns_acceptance.csv](Bao_cao_tuan_4_CSV_24110345_24110348/week4_access_patterns_acceptance.csv).*

![Kho minh chứng S3 week4/ chứa 8 đối tượng đồng bộ ngày 29/12/2026](../results/screenshots/01_s3_week4_objects.jpg)

*Hình 1b. Ảnh chụp AWS S3 Console (`Account ID: 2637-1365-0682`, `us-east-1`, `December 29, 2026, 19:36:08 UTC+07:00`) xác nhận các tệp kết quả nghiệm thu AP1–AP4 và CAP được đẩy trực tiếp từ máy Driver EC2 lên `week4/`.*

### Phân tích cơ chế bên dưới số đo AP1–AP4 (*Why & So What*)

1. **Vì sao `1.000` lệnh `PutItem` payload `1 KB` lại tiêu tốn đúng `2.000,0 WCU` (tức `2 WCU/bản ghi`) trên DynamoDB?**
   - DynamoDB tính đơn vị ghi (WCU/WRU) theo **tổng kích thước toàn bộ Item** (bao gồm tên thuộc tính UTF-8 + giá trị của `pk`, `sk`, `checksum` 64 byte, `event_time`, `ttl_epoch`, `source_host`,...) và **làm tròn lên theo bội số 1 KB**. Khi payload đạt `1.024 byte`, tổng kích thước Item rơi vào khoảng `~1,35 KB > 1,00 KB`, khiến mỗi lượt ghi bị làm tròn lên **2 WCU**, làm **tăng gấp đôi chi phí ghi DynamoDB** so với ước tính thô theo kích thước payload!
   - *Hàm ý thực tiễn (So What):* Khi thiết kế bảng DynamoDB cho hệ thống event-log, kỹ sư cần rút gọn tên thuộc tính (ví dụ `p`, `cs`, `ts`) hoặc nén payload (`gzip`/`zstd`) để giữ tổng kích thước Item nằm chặt dưới ngưỡng `1.024 byte` — chỉ riêng tối ưu này đã cắt giảm ngay **50% hóa đơn ghi DynamoDB**.
2. **Vì sao Cassandra nhanh hơn ở `AP1` (ghi) và `AP3` (dải 50 bản ghi), trong khi DynamoDB vượt trội ở `AP4` (tra cứu điểm) và `p99` ghi?**
   - Trên Cassandra, mỗi lệnh ghi chỉ ghi nối tiếp (*append-only*) vào `CommitLog` và chèn vào `Memtable` trên RAM nên độ trễ trung bình rất thấp (`5,067 ms`, `197,27 ops/s`), nhưng đuôi `p99` (`15,208 ms`) rộng hơn DynamoDB (`9,464 ms`) do nhiễu GC JVM và độ trễ gửi bản sao liên AZ.
   - Ở `AP3` (đọc dải 50 bản ghi liên tiếp ~`68 KB`), Cassandra lưu toàn bộ các hàng cùng phân vùng ngày sát nhau trên cùng khối bộ nhớ Memtable/SSTable nên đọc tuần tự chỉ mất `12,364 ms` (`p95 = 23,743 ms`), nhanh hơn **28,1%** so với `Query` `StrongRead` trên DynamoDB (`15,840 ms`, phải đọc nhiều trang 4 KB qua tầng Storage Node + giải mã JSON HTTP). Ngược lại, ở `AP4` (`GetItem` 1 bản ghi duy nhất), kiến trúc bộ định tuyến phân tán quản lý của DynamoDB (`6,205 ms`) nhanh hơn Cassandra `CL=QUORUM` (`8,497 ms`, phải đọc digest từ 2 replica và kiểm tra read-repair).

---

## 3. Hồi quy Chịu lỗi CAP & Kiểm toán Dọn dẹp Zero-Leak (`8/8 PASS`)

Trước khi teardown stack `cassandra-dynamodb-week4`, cụm tiếp tục trải qua vòng kiểm thử hồi quy CAP (`100` write + `100` read cho mỗi mức `ONE`/`QUORUM`/`ALL` qua 3 chặng `Healthy → Dừng Node 3 → Bật lại & nodetool repair -pr`):

| Chặng kiểm thử | `CL=ONE` (W / R) | `CL=QUORUM` (W / R) | `CL=ALL` (W / R) | Độ trễ trung bình `QUORUM` W (`ms`) | Kết luận cơ chế |
| --- | :---: | :---: | :---: | ---: | --- |
| **Healthy (`3/3 UN`)** | `100%` / `100%` | `100%` / `100%` | `100%` / `100%` | `4,506` | Cả 3 replica đồng thuận đầy đủ |
| **Degraded (`2/3 UN, 1 DN`)** | **`100%` / `100%`** | **`100%` / `100%`** | **`0%` / `0%`** *(fail-fast `4,0–4,8 ms`)* | `5,131` | `QUORUM` giữ $W+R=4>3$; `ALL` bị chặn tại RAM Coordinator |
| **Healed (`3/3 UN` + `repair -pr`)** | `100%` / `100%` | `100%` / `100%` | **`100%` / `100%`** | `4,266` | Merkle Tree hội tụ toàn bộ 16 dải token trong `< 1s` |

Ngay sau khi đồng bộ bằng chứng lên `s3://cassandra-dynamodb-lab-263713650682-us-east-1-evidence/week4/`, kịch bản [orchestrate_week4.ps1](../scripts/orchestrate_week4.ps1) đã thực thi `delete-stack cassandra-dynamodb-week4` (`DELETE_COMPLETE`) và chạy [collect_week4_finops.py](../scripts/collect_week4_finops.py) kiểm toán 8 hạng mục rò rỉ tài nguyên:

| Mã kiểm toán | Nhóm tài nguyên AWS kiểm tra | Số lượng tồn dư | Kỳ vọng | Trạng thái | Ý nghĩa FinOps |
| --- | --- | ---: | ---: | :---: | --- |
| `CLEAN-01` | EC2 Instances (`pending/running/stopping/stopped`) | `0` | `0` | **PASS** | `$0,00/giờ` phí compute |
| `CLEAN-02` | Ổ đĩa EBS `available` (mồ côi) | `0` | `0` | **PASS** | Không còn ổ `gp3` bị bỏ quên sau khi xóa EC2 |
| `CLEAN-03` | Elastic IP chưa gắn | `0` | `0` | **PASS** | Tránh phí IPv4 công cộng `$0,005/giờ` |
| `CLEAN-04` | NAT Gateway đang chạy | `0` | `0` | **PASS** | Tránh phí cố định `$0,045/giờ` (~`$32,85/tháng`) |
| `CLEAN-05` | Bảng Amazon DynamoDB | `0` | `0` | **PASS** | Không phát sinh phí lưu trữ/PITR nền |
| `CLEAN-06` | CloudWatch Alarms của dự án | `0` | `0` | **PASS** | Tránh phí `$0,10/alarm/tháng` |
| `CLEAN-07` | CloudWatch Dashboards của dự án | `0` | `0` | **PASS** | Tránh phí `$3,00/dashboard/tháng` |
| `CLEAN-08` | Stack tính phí (`week2`/`week3`/`week4`) | `0` | `0` | **PASS** | Chỉ giữ `cassandra-dynamodb-week1` (`$0,00/giờ`) cho S3 Evidence |

![Hồi quy chịu lỗi CAP và kiểm toán dọn dẹp tài nguyên Zero-Leak 8/8 PASS](../results/charts/04_week4_cap_acceptance_and_cleanup_audit.png)

*Hình 2. Khả năng sẵn sàng qua 3 chặng CAP (trái) và kết quả kiểm toán `8/8 PASS` không tồn dư tài nguyên tính phí sau teardown (phải). Nguồn: [week4_cap_regression_summary.csv](Bao_cao_tuan_4_CSV_24110345_24110348/week4_cap_regression_summary.csv) và [week4_cleanup_verification.csv](Bao_cao_tuan_4_CSV_24110345_24110348/week4_cleanup_verification.csv).*

![CloudFormation Console xác nhận cả 3 stack tính phí week2/week3/week4 đều DELETE_COMPLETE](../results/screenshots/02_cfn_week4_delete_complete.jpg)

![EC2 Console xác nhận toàn bộ 4 máy ảo Tuần 4 đã Terminated](../results/screenshots/03_ec2_week4_terminated.jpg)

*Hình 2b–2c. Ảnh chụp AWS CloudFormation Console (`cassandra-dynamodb-week4`, `week3`, `week2` đều đạt `DELETE_COMPLETE`) và EC2 Console (4 máy ảo `i-0ad905ae00e4015ba`, `i-0df58747426a1fdbc`, `i-0dff8ce945e28e1c2`, `i-06eb71708f8119b3e` đều `Terminated`).*

---

## 4. Đánh giá Chi phí Thực tế (AWS Cost Explorer) & Mô hình Điểm hòa vốn TCO

### 4.1. Chi phí thực tế chốt từ AWS Cost Explorer (`01/12/2026 – 30/12/2026`)

| Dịch vụ AWS (từ AWS Cost Explorer API) | Chi phí thực tế (`USD`) | Tỷ trọng | Lượng sử dụng | Giải thích nguyên nhân phát sinh |
| --- | ---: | ---: | ---: | --- |
| **Amazon EC2 - Compute** | **`$0,233006`** | `67,8%` | `3,6289` giờ máy | Chi phí chạy 3 phiên cụm `3×t3.large + 1×t3.medium` (luôn teardown ngay sau khi đo xong) |
| **Amazon CloudWatch** | `$0,042992` | `12,5%` | `297,14` đơn vị | Detailed Monitoring `1 phút`, Dashboard & custom metric Agent Tuần 3 |
| **AWS Cost Explorer API** | `$0,040000` | `11,6%` | `4` truy vấn | Mỗi lời gọi API `ce:GetCostAndUsage` có giá cố định `$0,01` |
| **Amazon VPC (Public IPv4)** | `$0,016321` | `4,7%` | `3,2642` giờ IP | Chính sách AWS tính `$0,005/giờ` cho mỗi địa chỉ Public IPv4 gắn trên EC2 |
| **EC2 - Other (EBS gp3 & Data)** | `$0,009722` | `2,8%` | `0,2129` GB-mo | Dung lượng đĩa `gp3` trong thời gian cụm chạy |
| **Amazon DynamoDB** | **`$0,001031`** | **`0,3%`** | `3.450` WCU/RCU | Chế độ `PAY_PER_REQUEST`: không có tải = `$0`, cực rẻ cho môi trường Lab |
| **Amazon S3 & KMS & Events** | `$0,000531` | `0,2%` | `276` req | Lưu trữ toàn bộ minh chứng `week1/`–`week4/` kèm mã hóa `AES256`/KMS |
| **Tổng cộng chốt MTD (Tuần 1–3, trước khi hạch toán phiên Tuần 4)** | **`$0,343603`** | **`100%`** | — | **Chỉ dùng `0,69%` ngân sách `$50,00` của Learner Lab** (ước tính cộng thêm phiên Tuần 4 ~25 phút là `~$0,12` → tổng cả 4 tuần **`< $0,50`**) |

![Phân rã chi phí thực tế AWS Cost Explorer và mức tiết kiệm tối ưu Tuần 4](../results/charts/03_week4_actual_cost_and_finops_savings.png)

*Hình 3. Cơ cấu chi phí thực tế từ AWS Cost Explorer (trái) và hiệu quả cắt giảm `73,0%` chi phí phụ trợ hàng tháng nhờ tối ưu EBS `98→68 GiB`, tắt Detailed Monitoring, giảm tần suất CWAgent `10s→60s` và bật DynamoDB TTL (phải). Nguồn: [week4_aws_actual_cost_by_service.csv](Bao_cao_tuan_4_CSV_24110345_24110348/week4_aws_actual_cost_by_service.csv).*

![AWS Billing and Cost Management Console ngày 29/12/2026: Month-to-date cost $0.34](../results/screenshots/04_aws_billing_mtd_0_34.jpg)

*Hình 3b. Ảnh chụp AWS Billing and Cost Management Console (`Account ID: 2637-1365-0682`, `Dec 2026`) chốt `Month-to-date cost = $0.34` (`Total forecasted cost = $0.35`), khớp hoàn toàn với số liệu truy vấn từ AWS Cost Explorer API (`$0,343603`).*

### 4.2. Mô hình TCO & Điểm hòa vốn (*Break-Even Point*) cho Hệ thống Production

Hiệu chỉnh đúng theo thực nghiệm Tuần 4 (**`2 WCU/ghi`** cho bản ghi `~1,35 KB`, `1 RCU/StrongRead`, tỷ lệ `50%` Ghi / `50%` Đọc, `730 giờ/tháng` tại `us-east-1`, đã tính cả cước truyền tải liên AZ `$0,02/GB` cho `RF=3` của Cassandra):

| Lưu lượng liên tục (`ops/s`) | Tổng thao tác/tháng (triệu) | Cassandra `3×m6i.large` OD (`$/tháng`) | Cassandra `3×m6i.large` 1-Yr SP (`$/tháng`) | DynamoDB On-Demand (`$/tháng`) | DynamoDB Provisioned 70% (`$/tháng`) | Phương án tối ưu chi phí |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `10` | `26,28` | `$234,92` | `$157,17` | `$41,14` | **`$12,46`** | **DynamoDB Provisioned** |
| `50` | `131,40` | `$237,62` | `$159,87` | `$185,68` | **`$42,28`** | **DynamoDB Provisioned** |
| `100` | `262,80` | `$241,00` | `$163,25` | `$366,35` | **`$79,56`** | **DynamoDB Provisioned** |
| `250` | `657,00` | `$251,13` | **`$173,38`** | `$908,38` | `$191,41` | **Cassandra `3×m6i.large` 1-Yr SP** |
| `1.000` | `2.628,00` | `$301,79` | **`$224,05`** | `$3.618,50` | `$750,64` | **Cassandra `3×m6i.large` 1-Yr SP** |
| `2.500` | `6.570,00` | `$403,12` | **`$325,37`** | `$9.038,75` | `$1.869,11` | **Cassandra `3×m6i.large` 1-Yr SP** |
| `5.000` | `13.140,00` | `$572,00` | **`$494,25`** | `$18.072,50` | `$3.733,21` | **Cassandra `3×m6i.large` 1-Yr SP** |

![Đường cong TCO và điểm hòa vốn giữa Cassandra EC2 và Amazon DynamoDB](../results/charts/02_week4_tco_breakeven_analysis.png)

*Hình 4. Đường cong chi phí hàng tháng từ `10` đến `5.000 ops/s` (trái) và vùng phóng đại hai điểm hòa vốn `~45 ops/s` (vs DynamoDB On-Demand) và `~225 ops/s` (vs DynamoDB Provisioned) (phải). Nguồn: [week4_tco_breakeven_model.csv](Bao_cao_tuan_4_CSV_24110345_24110348/week4_tco_breakeven_model.csv).*

**Phân tích ý nghĩa quyết định kiến trúc (*So What*):**
- **Vùng `< 45 ops/s` hoặc tải gián đoạn/đột biến mạnh (*spiky*):** **Amazon DynamoDB** (`PAY_PER_REQUEST` hoặc `Provisioned + Auto Scaling`) là lựa chọn áp đảo cả về chi phí (`$12–41/tháng` so với `$157+/tháng`) lẫn chi phí nhân sự vận hành (*Zero-Ops*, không phải vá lỗi JVM, không phải xử lý *CPU Credit exhaustion* như đã gặp trên `t3.large` ở Tuần 3).
- **Vùng `45 – 225 ops/s` có tải đều đặn:** **DynamoDB Provisioned (Auto Scaling 70%)** vẫn rẻ hơn tự dựng cụm Cassandra 3 node (`$42–191/tháng`) và giữ được độ trễ đuôi đọc nhất quán mạnh `p99 < 10 ms`.
- **Vùng `> 225 ops/s` tải ghi liên tục 24/7 (điển hình ở mức `2.500 ops/s` đã đo bằng `cassandra-stress`):** Chi phí tuyến tính theo từng `WCU` của DynamoDB tăng vọt lên `$1.869/tháng` (Provisioned) đến `$9.038/tháng` (On-Demand), trong khi cụm **Cassandra `3 × m6i.large` (1-Yr Savings Plan)** chỉ tốn **`$325,37/tháng`** (tiết kiệm **`5,7×` đến `27,8×`**) nhờ chi phí phần cứng cố định phân bổ trên hàng tỷ thao tác mỗi tháng.

---

## 5. Tổng hợp kết quả xuyên suốt 4 Tuần & Lộ trình Phase 2–3

| Tuần | Mốc ngày | Stack & Hạn mức | Kết quả kiểm chứng nổi bật | Chi phí & Dọn dẹp | Giờ công |
| --- | --- | --- | --- | --- | ---: |
| **Tuần 1** | `07/12/2026` | `week1` (`0/8` vCPU, `0/100` GiB) | `19/19` tài nguyên CFN, `14/14` CLI, `16/16` Boto3 S3/CW `PASS`; `0` rule `0.0.0.0/0` | `$0,00` (nền tảng không EC2) | `18,5h` |
| **Tuần 2** | `13/12/2026` | `week2` (`8/8` vCPU, `98/100` GiB) | `cassandra-stress` `1.891` W / `2.363` R `op/s`; tắt 1 node: `QUORUM 100%`, `ALL 0%` | `DELETE_COMPLETE`, Learner Lab `Used $0.2 / $50` | `18,0h` |
| **Tuần 3** | `20/12/2026` | `week3` (`8/8` vCPU, `98/100` GiB) | `15/15` Security Audit `PASS`; `cassandra-stress` `2.464` W / `2.567` R `op/s`; 2 Alarms `ALARM`; `nodetool repair -pr` khôi phục `ALL 100%` | `DELETE_COMPLETE`, Billing MTD `$0,16` | `19,0h` |
| **Tuần 4** | `29/12/2026` | `week4` (`8/8` vCPU, **`68/100` GiB**) | `100%` nghiệm thu `AP1–AP4` + `1.000` LogHub Apache; mô hình TCO Break-Even (`~45` & `~225 ops/s`); `8/8` Zero-Leak `PASS` | `DELETE_COMPLETE`, MTD `$0,34` (`< $0,50` cả 4 tuần) | `18,5h` |
| **Tổng** | **4 tuần** | **Tuân thủ 100% Learner Lab** | **20/20 unit tests PASS, `cfn-lint` 4/4 templates exit 0, toàn bộ CSV khớp `SHA-256`** | **`0` EC2, `0` EBS mồ côi, `0` DynamoDB tồn dư** | **`74,0h`** |

**Định hướng phát triển tiếp theo (Path to a Large-Scale Special Topic):**
- **Phase 2 (Đa trung tâm dữ liệu — Multi-DC `us-east-1` & `us-west-2`):** Tái sử dụng trực tiếp IaC và lược đồ `events_by_stream_day` để mở rộng `NetworkTopologyStrategy(dc1=3, dc2=3)`, đo độ trễ `LOCAL_QUORUM` so với `EACH_QUORUM` và đối chiếu với **DynamoDB Global Tables**.
- **Phase 3 (Tối ưu vận hành & Đối sánh ScyllaDB):** Đo tác động của `nodetool repair`, `TimeWindowCompactionStrategy` ở quy mô hàng chục triệu bản ghi và thay thế engine JVM Cassandra bằng **ScyllaDB (C++ shard-per-core)** trên cùng phần cứng để kiểm chứng khả năng loại bỏ gai độ trễ đuôi `p99` do Garbage Collection.
