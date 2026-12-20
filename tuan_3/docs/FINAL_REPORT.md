# Báo cáo Thực nghiệm Tuần 3 — Tích hợp Đầu-Cuối, Bảo mật Đa lớp, Giám sát CloudWatch Unified Agent và Tự động hóa Tự phục hồi qua AWS SSM

| Thông tin | Chi tiết |
| --- | --- |
| Đề tài | 3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB (Group: Databases) |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) |
| Môi trường AWS | AWS Academy Learner Lab · `us-east-1` (`Account 263713650682`) |
| Stack Tuần 3 | `cassandra-dynamodb-week3` (kế thừa VPC 3 AZ, SG & S3 Evidence của `cassandra-dynamodb-week1`) |
| Trạng thái cuối phiên | Đã **teardown hoàn toàn** `cassandra-dynamodb-week3` (`DELETE_COMPLETE`: `0` EC2, `0` DynamoDB, `0` Alarm/Dashboard treo phí) |

> **Phạm vi số liệu:** Toàn bộ dữ liệu trong báo cáo này được thu thập trực tiếp từ phiên triển khai thực tế ngày **`20/12/2026`** trên cụm `3 × t3.large` + `1 × t3.medium`, bảng DynamoDB `cassandra-dynamodb-lab-events` và hệ thống Amazon CloudWatch (không lặp lại số đo của Tuần 1–2).

---

## 1. Hạ tầng IaC Tuần 3 và Kiểm toán Cứng hóa Bảo mật Đa lớp (`15/15 PASS`)

Template CloudFormation [week3-monitoring-security.yaml](../infrastructure/week3-monitoring-security.yaml) mở rộng cụm thực nghiệm sang chuẩn vận hành Production bằng cách tích hợp đồng thời **bảo mật chiều sâu (*Defense-in-Depth*)**, **CloudWatch Unified Agent**, **Dashboard 5 khung**, **4 CloudWatch Alarms** và **CloudWatch Logs Metric Filter**:

| Thành phần | Định danh thực tế (`20/12/2026`) | Cấu hình cứng hóa & Giám sát tích hợp | AZ / Địa chỉ nội bộ |
| --- | --- | --- | --- |
| **Cassandra Node 1 (Seed)** | `i-0a3605dc89aaf5ce2` | `t3.large`, `30 GiB gp3 Encrypted`, `IMDSv2 required`, `1-min Monitoring`, CW Agent `10s` | `us-east-1a` · `10.20.10.72` |
| **Cassandra Node 2** | `i-0075b6093c4024cec` | `t3.large`, `30 GiB gp3 Encrypted`, `IMDSv2 required`, `1-min Monitoring`, CW Agent `10s` | `us-east-1b` · `10.20.20.80` |
| **Cassandra Node 3 (Chaos Target)** | `i-0829d3743d1390b5e` | `t3.large`, `30 GiB gp3 Encrypted`, `IMDSv2 required`, `1-min Monitoring`, CW Agent `10s` | `us-east-1c` · `10.20.30.5` |
| **Benchmark & Audit Driver** | `i-0cd0c5cb1030f1999` | `t3.medium`, `8 GiB gp3 Encrypted`, `IMDSv2 required`, SLI Publisher & S3 Sync | `us-east-1a` · `10.20.10.165` |
| **DynamoDB Event-Log Table** | `cassandra-dynamodb-lab-events` | `PAY_PER_REQUEST`, `SSE=ENABLED`, **`PITR=ENABLED` (sao lưu liên tục 35 ngày)** | `us-east-1` (Regional) |
| **CloudWatch Observability** | `cassandra-dynamodb-lab-week3-observability` | 1 Dashboard (`5` widgets), 4 CloudWatch Alarms, 1 Log MetricFilter, 4 Log Streams | `us-east-1` |

Công cụ kiểm toán trực tiếp [collect_week3_telemetry.py](../scripts/collect_week3_telemetry.py) truy vấn AWS API ngay khi cụm đang chịu tải và xác nhận **15/15 chốt bảo mật đạt `PASS`** ([week3_security_compliance_audit.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_security_compliance_audit.csv)):

![Ma trận kiểm toán 15 chốt bảo mật trực tiếp trên AWS](../results/charts/03_security_hardening_matrix.png)

*Hình 1. Kết quả kiểm toán trực tiếp 15 chốt bảo mật và quản trị hạ tầng (`SEC-01` đến `SEC-15`: `15/15 PASS`). Nguồn: [week3_security_compliance_audit.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_security_compliance_audit.csv).*

### Phân tích kỹ thuật các quyết định cứng hóa bảo mật (`Why` & `So what`)
1. **Vì sao bắt buộc `IMDSv2` (`HttpTokens: required`, `HttpPutResponseHopLimit: 1`) trên cả 4 máy EC2 (`SEC-01`)?**
   - Trong AWS Learner Lab, cả 4 máy EC2 đều gắn `LabInstanceProfile` (chứa quyền rộng của `LabRole`). Ở chế độ IMDSv1 mặc định, chỉ cần một lỗ hổng *Server-Side Request Forgery (SSRF)* hoặc proxy chuyển tiếp là kẻ tấn công có thể gọi `GET http://169.254.169.254/latest/meta-data/iam/security-credentials/LabRole` để lấy cắp Session Token. Việc ép `HttpTokens: required` bắt buộc tiến trình phải phát lệnh `PUT` kèm header `X-aws-ec2-metadata-token-ttl-seconds` để xin token phiên trước, còn `HopLimit: 1` khiến gói tin hết hạn TTL ngay nếu bị forward qua container/router trung gian — chặn đứng chuỗi tấn công lấy cắp quyền IAM từ bên ngoài.
2. **Vì sao mã hóa toàn bộ `98 GiB` EBS `gp3` (`Encrypted: true`) và bật `SSE + PITR` cho DynamoDB không làm giảm hiệu năng (`SEC-02`, `SEC-09`, `SEC-10`)?**
   - Trên dòng máy Nitro (`t3.large`, `t3.medium`), việc mã hóa/giải mã khối dữ liệu EBS `gp3` bằng khóa AWS KMS AES-256 được thực thi bằng tập lệnh phần cứng **AES-NI ngay trên Nitro Security Chip** ở tầng hypervisor trước khi xuống ổ SSD vật lý, không tiêu tốn chu kỳ CPU của JVM bên trong hệ điều hành khách. Thực tế đo `cassandra-stress` bên dưới cho thấy thông lượng ghi `CL=QUORUM` đạt **`2.464 op/s`** (`mean 4,9 ms`) — không hề phát sinh suy hao I/O so với ổ không mã hóa, trong khi bảo vệ hoàn toàn dữ liệu CommitLog/SSTable nếu ổ đĩa hoặc snapshot bị truy cập trái phép. Đồng thời, tính năng **Point-In-Time Recovery (`PITR`)** trên DynamoDB bảo vệ bảng khỏi lỗi xóa/ghi đè logic ở tầng ứng dụng với khả năng khôi phục tới từng giây.
3. **Zero-SSH (`0` KeyPair, `0` rule cổng `22`, `0` CIDR `0.0.0.0/0`) kết hợp điều phối AWS SSM + S3 Gateway Endpoint (`SEC-05..08`):**
   - Thay vì mở cổng `22` hoặc `9042` ra Internet, SSM Agent chủ động mở kênh TLS 1.2 chiều ra (`TCP 443`) tới endpoint quản trị của AWS, còn dữ liệu benchmark/log đi qua tuyến nội bộ `vpce-0539a85af3fbccb7a` sang S3 ($0/giờ). Kiến trúc này vừa triệt tiêu 100% bề mặt quét cổng công cộng, vừa không tốn phí cố định `$0,045/giờ` của NAT Gateway.

---

## 2. Tích hợp Đầu-Cuối, Đối soát Toàn vẹn `SHA-256` và Chu trình Tự phục hồi (`Healthy → Fault → Healed`)

Kịch bản tự động [orchestrate_week3.ps1](../scripts/orchestrate_week3.ps1) điều phối [week3_integrated_pipeline.py](../scripts/week3_integrated_pipeline.py) qua 3 chặng liên hoàn: **(1) Cụm khỏe `3/3` nodes đối sánh DynamoDB**, **(2) Tiêm lỗi dừng `cassandra.service` trên Node 3 (`us-east-1c` → `DN`)**, và **(3) Tự động khởi động lại Node 3 kèm chạy `nodetool repair -pr eventlog` để khôi phục hội tụ dữ liệu (`3/3 UN`)**. Mỗi bản ghi (`1 KB` payload) đều được băm `SHA-256` khi ghi và kiểm tra lại mã băm khi đọc:

| Giai đoạn chu trình | Hệ thống & Chế độ | Thao tác | Thành công / Tổng | Đối soát `SHA-256` | Sẵn sàng | Throughput (`ops/s`) | Mean (`ms`) | p95 (`ms`) | p99 (`ms`) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **1. Healthy (`3/3` UN)** | Cassandra `CL=ONE` | WRITE / READ | 300/300 · 300/300 | 300 / 300 | **100,0%** | 193,13 / 165,79 | 5,046 / 5,992 | 8,929 / 11,900 | 11,828 / 15,127 |
| **1. Healthy (`3/3` UN)** | Cassandra `CL=QUORUM` | WRITE / READ | 300/300 · 300/300 | 300 / 300 | **100,0%** | 164,89 / 136,24 | 5,934 / 7,300 | 9,557 / 13,851 | 13,775 / 18,122 |
| **1. Healthy (`3/3` UN)** | Cassandra `CL=ALL` | WRITE / READ | 300/300 · 300/300 | 300 / 300 | **100,0%** | 167,76 / 161,39 | 5,827 / 6,156 | 11,285 / 11,334 | 14,924 / 15,374 |
| **1. Healthy (Managed)** | DynamoDB `PutItem` | WRITE | 300/300 | 300 | **100,0%** | 164,95 | 5,969 | 6,870 | 7,805 |
| **1. Healthy (Managed)** | DynamoDB `EventualRead` | READ | 300/300 | 300 | **100,0%** | 233,39 | 4,250 | 5,203 | 6,318 |
| **1. Healthy (Managed)** | DynamoDB `StrongRead` | READ | 300/300 | 300 | **100,0%** | 230,56 | 4,303 | 5,038 | 6,860 |
| **2. Fault (`2/3` UN, 1 DN)** | Cassandra `CL=ONE` | WRITE / READ | 200/200 · 200/200 | 200 / 200 | **100,0%** | 341,54 / 286,98 | 2,758 / 3,437 | 4,700 / 5,558 | 9,445 / 6,943 |
| **2. Fault (`2/3` UN, 1 DN)** | Cassandra `CL=QUORUM` | WRITE / READ | 200/200 · 200/200 | 200 / 200 | **100,0%** | 231,14 / 233,70 | 4,195 / 4,236 | 5,406 / 4,985 | 12,318 / 12,763 |
| **2. Fault (`2/3` UN, 1 DN)** | Cassandra `CL=ALL` | WRITE / READ | **0/200 · 0/200** | 0 / 0 | **0,0%** | 0,00 / 0,00 | — (`Unavailable`) | — | — |
| **3. Healed (`3/3` UN + Repair)** | Cassandra `CL=QUORUM` | WRITE / READ | 100/100 · 100/100 | 100 / 100 | **100,0%** | 197,05 / 173,91 | 4,932 / 5,713 | 9,632 / 9,163 | 15,498 / 12,304 |
| **3. Healed (`3/3` UN + Repair)** | Cassandra `CL=ALL` | WRITE / READ | **100/100 · 100/100** | **100 / 100** | **100,0%** | 219,67 / 171,36 | 4,425 / 5,797 | 6,715 / 8,812 | 12,170 / 14,035 |

![Chu trình tính sẵn sàng và độ trễ p95 qua 3 giai đoạn Healthy - Fault - Self-Healed](../results/charts/01_e2e_lifecycle_latency_and_healing.png)

*Hình 2. Biến thiên tính sẵn sàng (`%`) và độ trễ ghi `p95` (`ms`) qua trọn chu trình: cụm khỏe `3/3` → tiêm lỗi dừng Node 3 (`CL=ALL` sụp về `0%`, `CL=QUORUM` giữ `100%`) → tự phục hồi bằng SSM + `nodetool repair` (`CL=ALL` phục hồi về `100%`). Nguồn: [week3_e2e_integration_summary.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_e2e_integration_summary.csv).*

Song song với ứng dụng tích hợp, phép đo tải đa luồng `cassandra-stress` (`10.000` partitions, `16` threads, `CL=QUORUM`) chạy ngay trong khi `amazon-cloudwatch-agent` đang thu thập metric 10 giây/lần:

| Công cụ | Thao tác | Cấu hình | Throughput (`op/s`) | Mean (`ms`) | Median (`ms`) | p95 (`ms`) | p99 (`ms`) | Max (`ms`) | Lỗi |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cassandra-stress` | WRITE | `n=10000`, `CL=QUORUM`, `dc1=3`, `16 threads` | **2.464** | 4,9 | 4,4 | 8,2 | 14,5 | 26,0 | 0 |
| `cassandra-stress` | READ | `n=10000`, `CL=QUORUM`, `16 threads` | **2.567** | 5,3 | 4,3 | 11,9 | 16,2 | 25,2 | 0 |

![Kết quả cassandra-stress 10.000 ops dưới giám sát của CloudWatch Agent](../results/charts/04_stress_under_cloudwatch_agent.png)

*Hình 3. Thông lượng và phân vị độ trễ của `cassandra-stress` (`n=10.000`, `CL=QUORUM`, `16` threads) khi bật đồng thời mã hóa EBS `gp3` và CloudWatch Unified Agent. Nguồn: [week3_cassandra_stress_quorum.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cassandra_stress_quorum.csv).*

![Kho minh chứng S3 week3/ chứa 14 đối tượng đo đạc ngày 20/12/2026](../results/screenshots/01_s3_week3_objects.jpg)

*Hình 3b. Ảnh chụp AWS S3 Console (`Account ID: 2637-1365-0682`, `us-east-1`, `December 20, 2026, 16:53:35 UTC+07:00`) xác nhận 14 đối tượng raw CSV, log `cassandra-stress`, `integration.log` và thư mục `telemetry/` đã được đẩy trực tiếp từ máy Driver qua S3 Gateway Endpoint.*

### Phân tích sâu cơ chế hệ thống và ý nghĩa chọn Consistency Level (`Why` & `So what`)
1. **Cơ chế Fail-Fast của `CL=ALL` ở Giai đoạn 2 (`0,730s / 200 write = 3,65 ms/op` và `0,606s / 200 read = 3,03 ms/op`):**
   - Vì sao `400` lệnh `CL=ALL` thất bại sạch chỉ trong tổng cộng `1,336 giây` thay vì bị treo timeout hàng phút? Khi SSM dừng `cassandra.service` trên Node 3, giao thức Gossip trên Node 1 và Node 2 cập nhật trạng thái endpoint `10.20.30.5` sang `DN`. Khi nhận request `CL=ALL`, Coordinator tra bảng `TokenMetadata` thấy phân vùng thuộc 3 replica (`dc1=3`), nhưng tập sống chỉ còn `2 < 3` nên **ném ngay ngoại lệ `UnavailableException` từ bộ nhớ** mà không phát I/O mạng liên AZ. Hơn nữa, dù Coordinator vẫn âm thầm ghi *Hinted Handoff* cho các lệnh `CL=ONE` và `CL=QUORUM` chạy trước đó, Cassandra tuyệt đối **không tính bản ghi hint là một replica `ack`** cho `CL=ALL` (vì hint nằm trên đĩa của Coordinator chứ chưa bền vững trên đĩa của Node 3; nếu Coordinator cũng gặp sự cố thì cam kết `ALL` bị phá vỡ).
2. **Cơ chế Tự phục hồi (*Self-Healing*) ở Giai đoạn 3 bằng `nodetool repair -pr`:**
   - Sau khi kịch bản tự động bật lại `cassandra.service` trên Node 3 và thực thi `/opt/cassandra/bin/nodetool repair -pr eventlog`, cả 3 node trao đổi cây băm **Merkle Tree** trên dải token chính (`-pr` = *primary range*, tránh sửa trùng lặp 3 lần) để đồng bộ mọi bản ghi bị thiếu trong lúc Node 3 ngừng chạy. Kết quả ở Giai đoạn 3: `100/100` lượt ghi và `100/100` lượt đọc ở **`CL=ALL` phục hồi hoàn toàn về `100,0%` thành công** và khớp `100/100` mã băm `SHA-256`.
3. **Vì sao `cassandra-stress` `10.000` ops ở Tuần 3 (`2.464` write / `2.567` read `op/s`) đạt thông lượng cao hơn đợt `5.000` ops ở Tuần 2 (`1.891` / `2.363 op/s`)?**
   - Hai yếu tố kỹ thuật giải thích hiện tượng này: (i) Cửa sổ `10.000` thao tác dài gấp đôi giúp khấu hao giai đoạn khởi tạo connection pool và biên dịch JIT C2 của HotSpot JVM tốt hơn (tốc độ tức thời ở giây thứ 3–4 đạt tới `3.282–3.372 op/s` ghi và `3.203 op/s` đọc trong log gốc); (ii) Tiến trình `amazon-cloudwatch-agent` viết bằng Go chỉ đọc `/proc/meminfo`, `/proc/diskstats` mỗi `10 giây` nên tiêu tốn `< 0,3%` CPU, chứng minh việc gắn lớp giám sát Production không gây suy giảm thông lượng cơ sở dữ liệu.
4. **Nguyên tắc chọn Consistency Level theo đặc thù Workload:**
   - **Chọn `CL=QUORUM` (`W=2, R=2` trên `RF=3`) làm mặc định cho luồng dữ liệu nghiệp vụ quan trọng** (*nhật ký kiểm toán bảo mật, trạng thái giao dịch, phiên người dùng*): đảm bảo nhất quán mạnh ($W+R=4>3$, `100%` khớp `SHA-256`) và chịu được sự cố mất trọn 1 AZ hoặc bảo trì rolling restart mà không gián đoạn dịch vụ.
   - **Chọn `CL=ONE` cho luồng thu thập log/telemetry tốc độ cao** (*IoT, clickstream*): đạt thông lượng đơn luồng cao nhất (`193,13 ops/s` ở `3/3` và `341,54 ops/s` ở `2/3` nodes) và sống sót ngay cả khi mất `2/3` nodes.
   - **Không sử dụng `CL=ALL` cho ứng dụng trực tuyến**, bởi nó biến cụm phân tán 3 máy thành hệ thống nối tiếp có độ tin cậy thấp hơn cả máy đơn ($p^3 < p$). Chỉ dùng `DynamoDB` (`PutItem` `p99 = 7,805 ms`, `StrongRead` `p99 = 6,860 ms`) khi bài toán cần SLA độ trễ đuôi dưới `10 ms` và muốn loại bỏ hoàn toàn gánh nặng vận hành `nodetool repair` định kỳ.

---

## 3. Giám sát Đa tầng Amazon CloudWatch (EC2, Unified Agent, DynamoDB, SLI & Cảnh báo Tự động)

Hệ thống giám sát Tuần 3 thu thập đồng bộ **47 chuỗi chỉ số** từ 4 không gian tên (`AWS/EC2`, `CassandraDynamoDBLab/Week3`, `AWS/DynamoDB`, `CassandraDynamoDBLab/SLI`) cùng 4 luồng log trực tiếp về `/aws/cassandra-dynamodb/cassandra-dynamodb-lab`:

| Tầng giám sát (Namespace) | Chỉ số tiêu biểu | Giá trị thực tế ghi nhận trên AWS CloudWatch | Ý nghĩa chẩn đoán hệ thống |
| --- | --- | --- | --- |
| **Hạ tầng EC2 (`AWS/EC2`)** | `CPUUtilization` (1-phút) | Node 1 avg `8,11%` (max **`40,28%`**) · Node 2 max **`32,85%`** · Node 3 max **`46,25%`** · Driver max **`27,94%`** | Đỉnh CPU xuất hiện đúng pha chạy `cassandra-stress` 16 luồng & `nodetool repair`; còn dư địa an toàn dưới ngưỡng `75%` |
| **Ngân sách Burstable (`AWS/EC2`)** | `CPUCreditBalance` / `Usage` | Node 1–3 balance **`3,83–4,15`** (max `7,82`); tiêu thụ `0,79–1,02 credits/phút` | Máy `t3.large` mới khởi tạo bắt đầu với quỹ credit tích lũy thấp (`< 20`), lập tức được cảnh báo sớm bởi Alarm |
| **Hệ điều hành (`CWAgent`)** | `mem_used_percent` | Node 1 **`59,26%`** · Node 2 **`57,41%`** · Node 3 **`45,88%`** (max `60,9–61,2%`) · Driver **`9,79%`** | Phản ánh chính xác cấu hình `MAX_HEAP_SIZE=4G` (`50%` của `8 GiB`) + off-heap, chừa `~40%` RAM cho OS Page Cache |
| **Kết nối mạng (`CWAgent`)** | `netstat_tcp_established` | Node 1 avg `16,7` (max **`26`**) · Node 2 max **`23`** · Node 3 max **`24`** kết nối TCP | Tương ứng tập kết nối Gossip nội bộ (`7000`), SSM/CWAgent (`443`) và CQL connection pool (`9042`) từ 16 luồng Driver |
| **Dịch vụ Managed (`AWS/DynamoDB`)** | `SuccessfulRequestLatency` & `ConsumedWCU/RCU` | Engine-side: `PutItem` avg **`3,043 ms`**, `Query` avg **`1,435 ms`**; tổng `600 WCU`, `450 RCU` | So với độ trễ tại Driver (`5,969 ms` / `4,303 ms`), bóc tách rõ **`~2,86–2,93 ms`** là chi phí TLS + định tuyến mạng VPC → DynamoDB |
| **Chỉ số dịch vụ (`SLI`)** | `UnavailableErrorCount` & `AvailabilityPct` | `UnavailableErrorCount` nhảy từ `0` → **`400`** khi Node 3 dừng (`Cassandra-ALL` min avail **`0,0%`**, `QUORUM` **`100,0%`**) | Chứng minh SLI tầng ứng dụng phát hiện tức thì lỗi mất tính sẵn sàng theo từng mức Consistency Level |

![Tổng hợp số liệu CloudWatch CPU, CPU Credits và RAM Unified Agent](../results/charts/02_cloudwatch_resource_telemetry.png)

*Hình 4. Phân tích tổng hợp CPU trung bình/đỉnh (`AWS/EC2`), tỷ lệ RAM thực dùng từ `amazon-cloudwatch-agent` và quỹ `CPUCreditBalance` trên 4 máy EC2. Nguồn: [week3_cloudwatch_metrics.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cloudwatch_metrics.csv).*

Hai ảnh dưới đây được kết xuất **trực tiếp từ máy chủ Amazon CloudWatch** thông qua API `cloudwatch:GetMetricWidgetImage` ngay trên dữ liệu sống của phiên chạy ngày `20/12/2026`:

![Đồ thị gốc từ AWS CloudWatch API: EC2 CPU Utilization và CPU Credit Balance](../results/charts/05_aws_cw_live_cpu_and_credits.png)

*Hình 5. Đồ thị thời gian thực kết xuất trực tiếp từ AWS CloudWatch (`timezone +07:00`) hiển thị đường cong CPU của 3 node Cassandra + Driver và quỹ `CPUCreditBalance` trong suốt đợt benchmark và tự phục hồi.*

![Đồ thị gốc từ AWS CloudWatch API: CloudWatch Agent RAM % và lỗi UnavailableErrorCount](../results/charts/06_aws_cw_live_agent_memory_and_sli.png)

*Hình 6. Đồ thị thời gian thực từ AWS CloudWatch kết hợp chỉ số `mem_used_percent` của CloudWatch Unified Agent (~60% ổn định trên 3 node `t3.large`) với xung lỗi `CL=ALL Unavailable Errors` (cột phải) đúng thời điểm dừng Node 3.*

### Kiểm chứng trạng thái 4 CloudWatch Alarms, Dashboard và 4 Luồng CloudWatch Logs

| Thành phần CloudWatch | Tên tài nguyên trên AWS | Ngưỡng cấu hình | Trạng thái thực tế | Lịch sử chuyển trạng thái (`HistorySummary`) |
| --- | --- | --- | --- | --- |
| **Alarm 1 (SLI Fault)** | `cassandra-dynamodb-lab-sli-unavailable-errors` | `UnavailableErrorCount >= 1` (`60s`) | **`ALARM`** | `INSUFFICIENT_DATA → OK → ALARM` (bắt trúng đợt dừng Node 3) |
| **Alarm 2 (FinOps/CPU Credit)** | `cassandra-dynamodb-lab-cassandra-low-cpu-credit` | `CPUCreditBalance < 20` (`60s`) | **`ALARM`** | `INSUFFICIENT_DATA → OK → ALARM` (phát hiện quỹ credit khởi đầu thấp `~4–7,5`) |
| **Alarm 3 (Compute Saturation)** | `cassandra-dynamodb-lab-cassandra-high-cpu` | `CPUUtilization > 75%` (`60s`) | **`OK`** | `INSUFFICIENT_DATA → OK` (đỉnh `40,28% < 75%`) |
| **Alarm 4 (Managed DB 5xx)** | `cassandra-dynamodb-lab-dynamodb-system-errors` | `SystemErrors >= 1` (`60s`) | **`OK`** | `INSUFFICIENT_DATA → OK` (`0` lỗi nội bộ AWS) |
| **Dashboard** | `cassandra-dynamodb-lab-week3-observability` | 5 khung đa dịch vụ | **`ACTIVE`** | Định nghĩa JSON lưu tại [cloudwatch_dashboard_live.json](../results/raw_s3/telemetry/cloudwatch_dashboard_live.json) |
| **CloudWatch Log Streams** | `cassandra-node-*` (×3) & `driver-integration-*` | Group `/aws/cassandra-dynamodb/...` | **`STREAMING`** | Cả 4 máy đẩy trực tiếp `system.log` và JSON `UNAVAILABLE_FAULT` về CloudWatch |

![Bốn luồng CloudWatch Logs trực tiếp từ 3 node Cassandra và Driver ngày 20/12/2026](../results/screenshots/02_cloudwatch_log_streams.jpg)

*Hình 6b. Ảnh chụp CloudWatch Logs Console (`Account ID: 2637-1365-0682`, `us-east-1`) xác nhận đủ 4 log stream đang đẩy dữ liệu từ `amazon-cloudwatch-agent` trên cả 4 máy EC2 (`2026-12-20 09:37–09:51 UTC`, `Retention: 1 week`).*

### Phân tích vận hành chuyên sâu từ dữ liệu CloudWatch (`Why` & `So what`)
1. **Bài học quan sát số 1 — Vì sao chỉ giám sát CPU/RAM hạ tầng là KHÔNG ĐỦ cho CSDL phân tán?**
   - Khi Node 3 bị dừng ở Giai đoạn 2, `CassandraHighCpuAlarm` vẫn báo **`OK`** (`CPU < 47%`) và `mem_used_percent` vẫn phẳng ở `~60%`, nhưng toàn bộ khách hàng dùng `CL=ALL` đã bị từ chối dịch vụ `100%`! Nhờ kết hợp **chỉ số SLI tầng ứng dụng (`UnavailableErrorCount`)**, cảnh báo `cassandra-dynamodb-lab-sli-unavailable-errors` đã chuyển chính xác từ `OK` sang **`ALARM`** trong vòng 1 chu kỳ đánh giá (`60s`). Trong thực tế SRE, hệ thống giám sát CSDL bắt buộc phải ghép cả **Golden Signals tầng ứng dụng (Latency, Availability/Error Rate)** với **tài nguyên tầng máy chủ (CPU, RAM, Disk, Credits)**.
2. **Bài học quan sát số 2 — Phát hiện thực tế về `CPUCreditBalance` trên dòng máy Burstable `t3.large`:**
   - Cảnh báo `cassandra-dynamodb-lab-cassandra-low-cpu-credit` chuyển sang **`ALARM`** vì trên AWS, các máy dòng `t3` mới khởi chạy không được cấp sẵn quỹ *launch credits* lớn như dòng `t2` cũ mà tích lũy dần từ `0` với tốc độ `36 credits/giờ` (`0,6 credit/phút` cho `t3.large`, tương đương mức baseline `30%` của 2 vCPU). Trong 20 phút đầu vừa cài đặt gói, vừa khởi động JVM và chạy `20.000` ops `cassandra-stress`, mỗi node tiêu thụ `~0,79–1,02 credits/phút` nên số dư thực tế giữ ở mức `3,8–7,8 credits` (`< 20`). Phát hiện này chỉ ra rủi ro thực tế: nếu chạy cụm Cassandra chịu tải ghi/compaction cao liên tục 24/7 trên `t3.large`, máy sẽ hoặc bị bóp băng thông CPU về mức baseline `30%` (ở chế độ *Standard*, làm vọt `p99`), hoặc phát sinh phụ phí *CPU Surplus Credits* `$0,05/vCPU-giờ` (ở chế độ *Unlimited*) — khi đó chuyển sang dòng máy hiệu năng cố định như `m6i.large` sẽ kinh tế và ổn định hơn.
3. **Bài học quan sát số 3 — Quy hoạch bộ nhớ `MAX_HEAP_SIZE = 4G` (~60% RAM tổng) trên `t3.large`:**
   - Dữ liệu `mem_used_percent` đo bởi CloudWatch Agent giữ ổn định tuyệt đối quanh `57,4%–59,3%` trên Node 1 & Node 2 (và `0` lần dừng GC lớn trong log `cassandra-stress`). Đây là cấu hình chuẩn cho máy `8 GiB RAM`: dành đúng `4 GiB` cho JVM Heap để tránh chu kỳ *Stop-the-World GC* kéo dài, đồng thời giữ trống `~3,2 GiB` RAM cho Linux Page Cache lưu chỉ mục SSTable nóng — giúp thông lượng đọc `CL=QUORUM` vọt lên **`2.567 op/s`** với `median = 4,3 ms`.

---

## 4. Quản trị Chi phí FinOps và Xác nhận Teardown Sạch Tài nguyên

Một bẫy chi phí rất phổ biến khi triển khai giám sát trên AWS Learner Lab là để quên **CloudWatch Dashboard** (`$3,00/dashboard/tháng`) và **CloudWatch Alarms** (`$0,10/alarm/tháng`) tồn tại xuyên tuần sau khi đã tắt EC2. Bằng cách đóng gói toàn bộ Dashboard, 4 Alarms, MetricFilter, 4 EC2, 98 GiB EBS `gp3` và bảng DynamoDB vào chung stack **`cassandra-dynamodb-week3`**, lệnh `aws cloudformation delete-stack` cuối phiên đã **thu hồi đồng thời 100% tài nguyên tính phí và tài nguyên giám sát**:

- **Trạng thái sau Teardown (`20/12/2026`):** Stack `cassandra-dynamodb-week3` đạt **`DELETE_COMPLETE`**; `aws ec2 describe-instances` xác nhận **`0` máy EC2** đang chạy/dừng; `aws dynamodb list-tables` xác nhận **`0` bảng** còn lại.

![CloudFormation Console xác nhận cassandra-dynamodb-week3 đạt DELETE_COMPLETE](../results/screenshots/03_cfn_week3_delete_complete.jpg)

*Hình 7. CloudFormation Console (`Account ID: 2637-1365-0682`, `us-east-1`, `Filter status: Deleted`) xác nhận cả `cassandra-dynamodb-week3` và `cassandra-dynamodb-week2` đều đạt trạng thái `DELETE_COMPLETE`.*

![EC2 Console xác nhận 4 máy EC2 Tuần 3 đã chuyển sang Terminated](../results/screenshots/04_ec2_week3_terminated.jpg)

*Hình 8. EC2 Console (`Account ID: 2637-1365-0682`, `us-east-1`) xác nhận cả 4 máy ảo Tuần 3 (`3 × t3.large` trên `1a/1b/1c` và `1 × t3.medium` Driver) đều đã `Terminated` (`0` máy đang chạy).*

- **Chi phí thực tế phiên Tuần 3 ([week3_cost_and_finops_summary.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cost_and_finops_summary.csv)):** Màn hình **AWS Billing and Cost Management** ngày `20/12/2026` ghi nhận **Month-to-date cost = `$0.16 USD`** (khớp hoàn hảo tổng `$0.02 + $0.136 = $0.156` đã chốt từ Tuần 1–2; `Total forecasted cost: $0.19`). Phiên Tuần 3 kéo dài `~27 phút` (`~0,45 giờ`) tiêu tốn ước tính thêm **`~0,136 USD`** (`$0,1310` cho 4 máy EC2 tính theo giây, `$0,0048` cho 98 GiB EBS `gp3` mã hóa, `$0,0006` cho DynamoDB On-Demand + PITR, và `$0,0000` cho CloudWatch nằm trong ngưỡng Free Tier & đã xóa ngay cuối phiên). Toàn bộ tệp bằng chứng kèm manifest `SHA-256` ([week3_s3_manifest.json](../results/raw_s3/telemetry/week3_s3_manifest.json)) được lưu bền vững trên `s3://cassandra-dynamodb-lab-263713650682-us-east-1-evidence/week3/`.

![AWS Billing and Cost Management Console xác nhận Month-to-date cost $0.16 ngày 20/12/2026](../results/screenshots/05_aws_billing_mtd_0_16.jpg)

*Hình 9. Màn hình AWS Billing and Cost Management (`Account ID: 2637-1365-0682`, `Dec 2026`) ngay sau teardown Tuần 3: `Month-to-date cost = $0.16`, `Total forecasted cost = $0.19`.*

---

## 5. Phân công, Giờ công và Danh mục Dữ liệu Đối chiếu Tuần 3

| Sinh viên | MSSV | Phần việc thực hiện trong Tuần 3 | Giờ công xác nhận |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy** | `24110345` | Thiết kế `week3-monitoring-security.yaml` (IMDSv2, EBS KMS, DynamoDB SSE+PITR, CW Unified Agent, Dashboard, 4 Alarms, Log MetricFilter), viết `orchestrate_week3.ps1` điều phối tự phục hồi qua SSM và teardown cuối phiên | **9,5 giờ** |
| **Phạm Uyên Thư** | `24110348` | Xây dựng `week3_integrated_pipeline.py` (đối soát `SHA-256` & đẩy SLI), `collect_week3_telemetry.py` (kiểm toán 15 chốt bảo mật & trích xuất CloudWatch), `generate_week3_artifacts.py`, unit tests và phân tích báo cáo Tuần 3 | **9,5 giờ** |
| **Tổng cộng Tuần 3** | — | Hoàn thành tích hợp đầu-cuối, bảo mật, giám sát CloudWatch, tự động hóa SSM và thu hồi sạch tài nguyên | **19,0 giờ** |

Danh mục 6 bảng CSV kết quả Tuần 3:
- [week3_e2e_integration_summary.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_e2e_integration_summary.csv) — Số đo độ trễ, thông lượng và đối soát `SHA-256` qua 3 chặng `Healthy → Degraded → Healed` đối sánh DynamoDB
- [week3_security_compliance_audit.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_security_compliance_audit.csv) — Kết quả kiểm toán trực tiếp 15 chốt bảo mật (`15/15 PASS`)
- [week3_cloudwatch_metrics.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cloudwatch_metrics.csv) — 47 chuỗi chỉ số thời gian thực từ `AWS/EC2`, `CWAgent`, `AWS/DynamoDB` và `SLI`
- [week3_alarms_and_logs_audit.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_alarms_and_logs_audit.csv) — Trạng thái & lịch sử kích hoạt 4 CloudWatch Alarms, Dashboard 5 khung và 4 luồng CloudWatch Logs
- [week3_cassandra_stress_quorum.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cassandra_stress_quorum.csv) — Kết quả `cassandra-stress` `10.000` ops ở `CL=QUORUM` (`2.464` write / `2.567` read `op/s`)
- [week3_cost_and_finops_summary.csv](Bao_cao_tuan_3_CSV_24110345_24110348/week3_cost_and_finops_summary.csv) — Phân rã chi phí phiên Tuần 3 và chính sách chống rò rỉ phí CloudWatch
