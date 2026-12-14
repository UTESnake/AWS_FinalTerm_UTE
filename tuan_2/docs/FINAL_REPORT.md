# Báo cáo Thực nghiệm Tuần 2 — Cụm Apache Cassandra 3 Node (`RF=3`, `CL=QUORUM`) đối sánh với Amazon DynamoDB

| Thông tin | Chi tiết |
| --- | --- |
| Đề tài | 3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB (Group: Databases) |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) |
| Môi trường AWS | AWS Academy Learner Lab · `us-east-1` (`Account 263713650682`) |
| Stack Tuần 2 | `cassandra-dynamodb-week2` (triển khai trên VPC/SG/S3 nền tảng của `cassandra-dynamodb-week1`) |
| Trạng thái cuối phiên | Đã **teardown hoàn toàn** stack `cassandra-dynamodb-week2` (`0` EC2 đang chạy, `0` bảng DynamoDB còn lại) |

> **Phạm vi số liệu:** Toàn bộ kết quả trong báo cáo này được **đo đạc trực tiếp trên AWS trong Tuần 2** từ cụm `3 × t3.large` + `1 × t3.medium` và bảng DynamoDB `cassandra-dynamodb-lab-events` (không viết lại số liệu kiểm chứng nền tảng của Tuần 1).

---

## 1. Hạ tầng cụm thực nghiệm và cấu hình triển khai

Stack `cassandra-dynamodb-week2` ([week2-cluster.yaml](../infrastructure/week2-cluster.yaml)) khởi tạo các tài nguyên thực nghiệm sau:

| Thành phần | AWS Resource / ID | Cấu hình | Availability Zone / IP | Vai trò |
| --- | --- | --- | --- | --- |
| Cassandra Node 1 (Seed) | `i-0c18b3b0e7f644142` | `t3.large` (2 vCPU, 8 GiB RAM, 30 GiB gp3) | `us-east-1a` · `10.20.10.224` | Seed node, Apache Cassandra `4.1.7`, `dc1` |
| Cassandra Node 2 | `i-03919a2edc61f40b9` | `t3.large` (2 vCPU, 8 GiB RAM, 30 GiB gp3) | `us-east-1b` · `10.20.20.140` | Data node, Apache Cassandra `4.1.7`, `dc1` |
| Cassandra Node 3 | `i-0b2377c1e7be24970` | `t3.large` (2 vCPU, 8 GiB RAM, 30 GiB gp3) | `us-east-1c` · `10.20.30.32` | Data node (mục tiêu test tắt 1 node) |
| Benchmark Driver | `i-018c50cf7a6427b39` | `t3.medium` (2 vCPU, 4 GiB RAM, 8 GiB gp3) | `us-east-1a` · `10.20.10.8` | Chạy `run_benchmark.py` và `cassandra-stress` |
| DynamoDB Table | `cassandra-dynamodb-lab-events` | `PAY_PER_REQUEST`, `pk` (HASH), `sk` (RANGE), SSE | `us-east-1` (Regional) | Bảng đối sánh dịch vụ Managed |

- **Tuân thủ giới hạn Learner Lab:** Tổng `8/8` vCPU (`3 × 2 + 1 × 2`), `98/100` GiB EBS `gp3`, sử dụng `LabInstanceProfile` có sẵn, toàn bộ thao tác điều phối và đo đạc thực hiện qua **AWS Systems Manager (SSM)** không mở cổng SSH (`0.0.0.0/0`).
- **Xác minh cụm khỏe mạnh (`nodetool status`):** Cả 3 node đạt trạng thái `UN` (`Up/Normal`) phân bố trên 3 rack `us-east-1a`, `us-east-1b`, `us-east-1c` với Keyspace `eventlog` cấu hình `NetworkTopologyStrategy` (`'dc1': 3`, `RF=3`). Dữ liệu nguồn xem tại [week2_cluster_inventory.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv).

---

## 2. Kết quả đo đạc cụm khỏe mạnh (`3/3` nodes) — Cassandra vs DynamoDB

Ứng dụng event-log ([run_benchmark.py](../scripts/run_benchmark.py)) thực hiện **300 lượt ghi** (`1 KB` payload + `SHA-256` checksum) và **300 lượt đọc** phân vùng cho từng mức nhất quán trên Cassandra (`CL=ONE`, `CL=QUORUM`, `CL=ALL`) và trên DynamoDB (`PutItem`, `ConsistentRead=False`, `ConsistentRead=True`).

| Hệ thống | Thao tác | Consistency Level | Thành công | Throughput (`ops/s`) | Mean (`ms`) | p50 (`ms`) | p95 (`ms`) | p99 (`ms`) | Max (`ms`) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Cassandra (`RF=3`)** | WRITE | `ONE` | 300/300 (100%) | 166,61 | 5,876 | 4,857 | 10,803 | 23,247 | 47,774 |
| **Cassandra (`RF=3`)** | WRITE | `QUORUM` | 300/300 (100%) | 119,38 | 8,249 | 7,157 | 14,659 | 20,048 | 27,362 |
| **Cassandra (`RF=3`)** | WRITE | `ALL` | 300/300 (100%) | 126,91 | 7,750 | 6,745 | 14,687 | 17,298 | 20,677 |
| **DynamoDB** | WRITE | `QUORUM_MANAGED` | 300/300 (100%) | 143,42 | 6,862 | 6,247 | 11,316 | 18,780 | 53,951 |
| **Cassandra (`RF=3`)** | READ | `ONE` | 300/300 (100%) | 140,65 | 7,095 | 6,041 | 15,088 | 19,942 | 25,847 |
| **Cassandra (`RF=3`)** | READ | `QUORUM` | 300/300 (100%) | 103,89 | 9,610 | 8,854 | 16,849 | 20,141 | 26,582 |
| **Cassandra (`RF=3`)** | READ | `ALL` | 300/300 (100%) | 117,19 | 8,517 | 7,333 | 15,459 | 20,491 | 28,646 |
| **DynamoDB** | READ | `EVENTUAL_READ` | 300/300 (100%) | 166,14 | 5,993 | 5,129 | 11,937 | 15,396 | 19,463 |
| **DynamoDB** | READ | `STRONG_READ` | 300/300 (100%) | 209,99 | 4,749 | 4,782 | 5,630 | 6,658 | 10,712 |

![Phân phối độ trễ Cassandra vs DynamoDB trên cụm khỏe mạnh 3/3 node](../results/charts/01_latency_comparison_healthy.png)

*Hình 1. Phân phối độ trễ (`Mean`, `p95`, `p99`) giữa Cassandra (`RF=3`) và DynamoDB trên cụm khỏe mạnh `3/3` node. Nguồn CSV: [week2_benchmark_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) và [results_healthy_3_nodes_raw.csv](../results/healthy/results_healthy_3_nodes_raw.csv).*

![Thông lượng đơn luồng Cassandra vs DynamoDB](../results/charts/02_throughput_comparison.png)

*Hình 2. Thông lượng đơn luồng (`ops/sec`) của ứng dụng event-log trên Cassandra và DynamoDB.*

**Phân tích từ số đo thực tế:**
1. **Đánh đổi Latency ↔ Consistency trên Cassandra:** Khi nâng mức nhất quán ghi từ `ONE` (`mean 5,876 ms`) lên `QUORUM` (`mean 8,249 ms`), độ trễ trung bình tăng `+40,4%` do coordinator phải chờ ít nhất `2/3` replica liên AZ xác nhận ghi vào CommitLog/Memtable. Ở chiều đọc, `CL=QUORUM` (`mean 9,610 ms`) cao hơn `CL=ONE` (`mean 7,095 ms`) vì phải kiểm tra digest giữa 2 bản sao.
2. **Độ ổn định đuôi `p99` của DynamoDB:** Ở chiều đọc nhất quán mạnh (`STRONG_READ`), DynamoDB đạt `p99 = 6,658 ms` và `p95 = 5,630 ms` — thấp hơn rõ rệt so với Cassandra `CL=QUORUM` (`p99 = 20,141 ms`). Ở chiều ghi `PutItem`, độ trễ trung bình `6,862 ms` nằm giữa Cassandra `ONE` (`5,876 ms`) và `QUORUM` (`8,249 ms`).

---

## 3. Benchmark tải cao `cassandra-stress` (`CL=QUORUM`, `RF=3`, `16` threads)

Để đo khả năng chịu tải đa luồng của cụm `3 × t3.large`, máy Driver `t3.medium` thực thi `cassandra-stress` với `3.750` lượt warm-up và `5.000` partition chính thức ở `16` luồng song song, mức nhất quán `CL=QUORUM`:

| Công cụ | Thao tác | Cấu hình | Throughput (`op/s`) | Mean (`ms`) | Median (`ms`) | p95 (`ms`) | p99 (`ms`) | Max (`ms`) | Lỗi |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cassandra-stress` | WRITE | `n=5000`, `CL=QUORUM`, `dc1=3`, `16 threads` | **1.891** | 5,5 | 4,4 | 11,9 | 15,8 | 51,0 | 0 |
| `cassandra-stress` | READ | `n=5000`, `CL=QUORUM`, `16 threads` | **2.363** | 5,1 | 4,4 | 11,1 | 14,4 | 24,8 | 0 |

![Kết quả cassandra-stress ở CL=QUORUM](../results/charts/04_cassandra_stress_quorum.png)

*Hình 3. Thông lượng và phân phối độ trễ của `cassandra-stress` ở `CL=QUORUM`, `16` threads. Nguồn: [week2_cassandra_stress_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv), [stress_write_quorum.log](../results/healthy/stress_write_quorum.log) và [stress_read_quorum.log](../results/healthy/stress_read_quorum.log).*

Ngay sau khi kết thúc đợt đo cụm khỏe mạnh (`3/3` nodes), máy Driver tự động đẩy toàn bộ tệp raw CSV và hai tệp log `cassandra-stress` qua S3 Gateway Endpoint lên bucket minh chứng:

![Minh chứng S3 Console cho bộ dữ liệu cụm khỏe mạnh week2/healthy/](../results/screenshots/01_s3_week2_healthy.jpg)

*Hình 4. Minh chứng trực tiếp trên AWS S3 Console (`Account ID: 2637-1365-0682`, `us-east-1`, `December 13, 2026, 17:31:36 UTC+07:00`) xác nhận 6 đối tượng thực nghiệm của cụm khỏe mạnh đã được lưu trữ từ EC2 Driver.*

---

## 4. Thực nghiệm tắt 1 Node (`2/3` nodes còn lại) — Kiểm chứng CAP & Quorum

Nhóm chủ động dừng EC2 instance **Node 3 (`i-0b2377c1e7be24970`, `10.20.30.32`, `us-east-1c`)** bằng `aws ec2 stop-instances`. Sau khi `nodetool status` trên Node 1 xác nhận trạng thái `2` node `UN` (`10.20.10.224`, `10.20.20.140`) và `1` node `DN` (`10.20.30.32`), máy Driver chạy tiếp **200 lượt WRITE** và **200 lượt READ** tại `CL=ONE`, `CL=QUORUM` và `CL=ALL`:

| Consistency Level | Điều kiện Quorum ($N=3$) | Healthy (`3/3`) Avail. | Degraded (`2/3`) Avail. | Degraded Mean (`ms`) | Degraded p95 (`ms`) | Lỗi ghi nhận khi mất 1 node |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `WRITE CL=ONE` | $W=1 \le 2$ | 100,0% | **100,0%** (200/200) | 2,384 | 3,557 | Không lỗi |
| `READ CL=ONE` | $R=1 \le 2$ | 100,0% | **100,0%** (200/200) | 3,150 | 4,893 | Không lỗi |
| `WRITE CL=QUORUM` | $W=2 \le 2$ | 100,0% | **100,0%** (200/200) | 4,614 | 7,744 | Không lỗi |
| `READ CL=QUORUM` | $R=2 \le 2$ | 100,0% | **100,0%** (200/200) | 4,597 | 6,355 | Không lỗi |
| `WRITE CL=ALL` | $W=3 > 2$ | 100,0% | **0,0%** (0/200) | — | — | `Unavailable` (200/200) |
| `READ CL=ALL` | $R=3 > 2$ | 100,0% | **0,0%** (0/200) | — | — | `Unavailable` (200/200) |

![Tỷ lệ sẵn sàng khi tắt 1 node 2/3 nodes còn sống](../results/charts/03_node_failure_availability_cap.png)

*Hình 5. Tỷ lệ sẵn sàng khi tắt 1 node (`2/3` node còn sống): `CL=ONE` và `CL=QUORUM` duy trì `100%`, trong khi `CL=ALL` sụp đổ về `0%` (`Unavailable`). Nguồn: [week2_consistency_availability_matrix.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv) và [results_degraded_2_nodes_raw.csv](../results/degraded/results_degraded_2_nodes_raw.csv).*

![Minh chứng S3 Console cho bộ dữ liệu tắt 1 node week2/degraded/](../results/screenshots/02_s3_week2_degraded.jpg)

*Hình 6. Minh chứng AWS S3 Console tại `week2/degraded/` (`December 13, 2026, 17:33:02 UTC+07:00`) xác nhận tệp kết quả thô (`65,5 KB`) và bản tóm tắt (`786 B`) của đợt kiểm thử mất 1 node được tải trực tiếp từ cụm lên S3.*

**Phân tích chuyên sâu cơ chế thất bại của `CL=ALL` và động lực học Quorum** *(chi tiết tại [CONSISTENCY_AND_WORKLOAD_ANALYSIS.md](CONSISTENCY_AND_WORKLOAD_ANALYSIS.md))*:
1. **Vì sao `CL=ALL` thất bại 100% (`Unavailable`) chỉ trong `~3,8 ms/yêu cầu`?**
   - Với `NetworkTopologyStrategy` (`dc1 = 3`), mọi khóa phân vùng đều ánh xạ cố định vào đủ **3 node trên 3 AZ** (`1a`, `1b`, `1c`). Khi Node 3 (`10.20.30.32`, `us-east-1c`) bị dừng và bộ phát hiện lỗi **Phi Accrual Failure Detector** (Gossip) đánh dấu `DN`, Coordinator trên Node 1/Node 2 thực hiện bước **tiền kiểm tra tính sẵn sàng (*fail-fast availability check*)** ngay trong bộ nhớ: thấy `alive_replicas = 2 < required_replicas = 3`, Coordinator lập tức trả mã lỗi **`UnavailableException`** (`0,773s / 200 write ≈ 3,86 ms/op`) mà không phát gói tin mạng và không chờ hết `write_request_timeout_in_ms`.
   - Cơ chế **Hinted Handoff** (lưu tạm bản ghi hộ node đang `DN`) **không được tính là một xác nhận (`ack`) hợp lệ** cho Consistency Level của request hiện tại. Do đó `CL=ALL` khiến độ sẵn sàng của cụm suy giảm theo tích xác suất $A_{\text{ALL}} = p^3$ — kém an toàn hơn cả chạy 1 máy chủ đơn lẻ vì chỉ cần 1 node bảo trì hoặc lỗi mạng là toàn bộ luồng `ALL` ngừng hoạt động.
2. **Vì sao `CL=QUORUM` là điểm cân bằng tối ưu khi mất 1 AZ (và vì sao độ trễ giảm nhẹ ở `2/3` nodes)?**
   - `CL=QUORUM` yêu cầu $\lfloor 3/2 \rfloor + 1 = 2$ replica. Khi còn `2/3` node sống, cụm vừa đạt **100% thành công** ($W=2 \le 2, R=2 \le 2$), vừa giữ nguyên bất đẳng thức giao thoa **$W + R = 4 > 3$** (tập đọc luôn giao tập ghi tại ít nhất 1 node chứa bản cập nhật mới nhất, không bao giờ xảy ra *stale read*).
   - Độ trễ trung bình của `QUORUM` ở đợt `2/3` nodes (`~4,6 ms`) thấp hơn đợt `3/3` nodes (`8,2–9,6 ms`) là do JVM JIT và OS Page Cache trên 2 node còn sống đã được làm nóng sau `10.000` lượt `cassandra-stress`, cộng với việc Coordinator chỉ giao tiếp giữa 2 AZ `1a ↔ 1b`. Tuy nhiên lúc này cụm **không còn biên dự phòng lỗi** (mất thêm 1 node nữa `QUORUM` sẽ sập về `0%`) và phải gánh I/O lưu *hints* cho Node 3.
3. **Ý nghĩa khi lựa chọn Consistency Level & dịch vụ cho từng loại Workload ([week2_workload_consistency_guide.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_workload_consistency_guide.csv)):**
   - **Workload ưu tiên thông lượng & chịu lỗi cực đại (`IoT telemetry`, `clickstream`, `debug logs`):** Chọn **Cassandra `W=ONE, R=ONE`** — đạt độ trễ ghi thấp nhất (`5,876 ms`) và chịu được mất tới **2/3 nodes**, chấp nhận trễ đồng bộ vài mili-giây ($W+R = 2 \le 3$).
   - **Workload nghiệp vụ cần nhất quán mạnh + hoạt động liên tục 24/7 (`audit event-log`, `trạng thái đơn hàng`, `session store`):** Chọn **Cassandra `W=QUORUM, R=QUORUM`** (hoặc `LOCAL_QUORUM`) — chấp nhận đánh đổi `+40,4%` độ trễ ghi so với `ONE` để loại bỏ *stale read* mà vẫn chịu được sự cố đứt trọn **1 AZ** hoặc bảo trì rolling upgrade.
   - **Tránh dùng `CL=ALL` cho luồng ghi trực tuyến Production:** Chỉ dùng trong tác vụ kiểm tra đồng bộ đặc thù hoặc mô hình đọc cực nhiều/ghi rất ít (`W=ALL, R=ONE`) khi hệ thống chấp nhận khóa ghi lúc có node bảo trì.
   - **Workload Serverless tải biến thiên (*spiky*) hoặc yêu cầu SLA độ trễ đuôi chặt (`p99 < 10 ms`):** Chọn **Amazon DynamoDB** (`STRONG_READ` đạt `p99 = 6,658 ms` so với `20,141 ms` của Cassandra `QUORUM`, không tốn công quản trị JVM GC / `nodetool repair` / compaction); ngược lại chọn **Cassandra trên EC2 (`TWCS`)** khi tải ghi cường độ cao duy trì liên tục 24/7 cần tối ưu chi phí theo hạ tầng cố định và kiểm soát sâu tầng lưu trữ.

---

## 5. Teardown tài nguyên và đối soát chi phí cuối phiên

Ngay sau khi đồng bộ toàn bộ dữ liệu thực nghiệm về S3, nhóm thực hiện xóa hoàn toàn stack `cassandra-dynamodb-week2` để giải phóng toàn bộ máy ảo EC2, ổ đĩa EBS `gp3` và bảng DynamoDB:

![Stack cassandra-dynamodb-week2 đạt trạng thái DELETE_COMPLETE](../results/screenshots/05_cfn_week2_delete_complete.png)

*Hình 7. CloudFormation Console (`Filter status: Deleted`) xác nhận stack `cassandra-dynamodb-week2` đã đạt `DELETE_COMPLETE`.*

![Danh sách Active Stacks chỉ còn nền tảng không tính phí theo giờ](../results/screenshots/06_cfn_active_stacks.png)

*Hình 8. CloudFormation Console (`Filter status: Active`) xác nhận chỉ còn stack nền tảng `cassandra-dynamodb-week1` (`0` EC2) và stack mặc định của Learner Lab.*

![Bốn máy EC2 của Tuần 2 đều chuyển sang trạng thái Terminated](../results/screenshots/03_ec2_terminated_4_instances.jpg)

*Hình 9. EC2 Console xác nhận cả 4 máy ảo (`3 × t3.large` trên `us-east-1a/1b/1c` và `1 × t3.medium` Driver) đều đã `Terminated` (`0` instance đang chạy).*

![DynamoDB Console xác nhận 0 bảng còn lại sau teardown](../results/screenshots/04_dynamodb_tables_0.png)

*Hình 10. DynamoDB Console (`December 13, 2026, 17:42 UTC+07:00`) xác nhận bảng `cassandra-dynamodb-lab-events` đã được xóa sạch (`Tables (0)`).*

**Đối soát chi phí thực nghiệm cuối cùng ([week2_cost_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv)):**
- Ngay sau khi teardown ngày `13/12/2026`, màn hình **AWS Billing and Cost Management** (`Dec 2026`, tài khoản `2637-1365-0682`, [07_aws_cost_explorer.jpg](../results/screenshots/07_aws_cost_explorer.jpg)) ghi nhận `Month-to-date cost = $0.02 USD` trước khi cước EC2 theo giây đồng bộ xong.
- Tính theo đơn giá On-Demand thực tế tại `us-east-1` cho `~0,45 giờ` (~27 phút) vận hành cụm trước khi teardown: `3 × t3.large + 1 × t3.medium` = `0,1310 USD`, `98 GiB EBS gp3` = `0,0048 USD`, `DynamoDB PAY_PER_REQUEST` (`300 PutItem + 600 Query`) = `0,0005 USD` → chi phí phiên Tuần 2 ước tính **`~0,136 USD`** (lũy kế `0,02 + 0,136 = 0,156 USD`).
- Sau khi hệ thống đối soát hóa đơn 24h ngày `14/12/2026` và phiên Lab đã ngắt hoàn toàn (`AWS 🔴`), cổng **AWS Academy Learner Lab** xác nhận tổng chi phí thực tế cuối cùng của toàn đồ án là **`Used $0.2 of $50`** (khớp chính xác mức `~0,156 USD` làm tròn 1 chữ số thập phân của Vocareum):

![Chi phí thực tế cuối cùng Used $0.2 of $50 trên AWS Academy Learner Lab](../results/screenshots/08_learner_lab_final_cost.png)

*Hình 11. Màn hình AWS Academy Learner Lab sau khi hoàn tất đồng bộ hóa đơn và `End Lab` (`AWS 🔴`, timer `00:00`): xác nhận chi phí cuối cùng toàn đồ án là **`Used $0.2 of $50`** (đối chiếu thêm ảnh AWS Billing Console tại [07_aws_cost_explorer.jpg](../results/screenshots/07_aws_cost_explorer.jpg)).*

---

## 6. Phân công, giờ công và danh mục CSV kết quả Tuần 2

| Sinh viên | MSSV | Phần việc thực hiện trong Tuần 2 | Giờ công xác nhận |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy** | `24110345` | Thiết kế `week2-cluster.yaml`, triển khai `3 × t3.large` + `1 × t3.medium` + DynamoDB, điều phối cụm qua AWS SSM, dừng Node 3 kiểm thử chịu lỗi và teardown stack | **9,0 giờ** |
| **Phạm Uyên Thư** | `24110348` | Viết `run_benchmark.py`, chạy benchmark event-log & `cassandra-stress` (`CL=QUORUM`), tổng hợp 5 bảng CSV, dựng 4 biểu đồ PNG và biên soạn báo cáo thực nghiệm Tuần 2 | **9,0 giờ** |
| **Tổng cộng Tuần 2** | — | Hoàn thành toàn bộ thực nghiệm cụm thật, đối sánh DynamoDB và thu hồi tài nguyên | **18,0 giờ** |

Danh mục tệp dữ liệu đối chiếu:
- [week2_benchmark_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) — Tổng hợp độ trễ và thông lượng Cassandra (`3/3` & `2/3` node) đối sánh DynamoDB
- [week2_cassandra_stress_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv) — Kết quả `cassandra-stress` `CL=QUORUM` (`16` threads, `5.000` partitions)
- [week2_consistency_availability_matrix.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv) — Ma trận sẵn sàng `3/3` healthy vs `2/3` degraded
- [week2_cluster_inventory.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv) — Cấu hình 4 máy EC2 + bảng DynamoDB và trạng thái sau teardown
- [week2_cost_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv) — Dữ liệu Cost Explorer và phân rã chi phí phiên thực nghiệm
- [week2_workload_consistency_guide.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_workload_consistency_guide.csv) — Bảng hướng dẫn chọn Consistency Level & dịch vụ theo từng nhóm workload từ số đo thực tế
- [CONSISTENCY_AND_WORKLOAD_ANALYSIS.md](CONSISTENCY_AND_WORKLOAD_ANALYSIS.md) — Tài liệu phân tích chuyên sâu cơ chế `UnavailableException` của `CL=ALL`, động lực học Quorum và đánh đổi kiến trúc
- [worklog.csv](../worklog.csv) — Nhật ký giờ công chuẩn hóa Tuần 2
