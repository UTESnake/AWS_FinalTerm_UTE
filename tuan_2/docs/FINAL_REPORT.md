# Báo cáo Thực nghiệm Tuần 2 — Cụm Apache Cassandra 3 Node (`RF=3`, `CL=QUORUM`) đối sánh với Amazon DynamoDB

| Thông tin | Chi tiết |
| --- | --- |
| Đề tài | 3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB (Group: Databases) |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) |
| Môi trường AWS | AWS Academy Learner Lab · `us-east-1` (`Account 263713650682`) |
| Stack Tuần 2 | `cassandra-dynamodb-week2` (triển khai trên VPC/SG/S3 nền tảng của `cassandra-dynamodb-week1`) |
| Trạng thái cuối phiên | Đã **teardown hoàn toàn** stack `cassandra-dynamodb-week2` (`0` EC2 đang chạy, `0` bảng DynamoDB còn lại) |

> **Lưu ý phạm vi số liệu:** Toàn bộ số liệu trong báo cáo này được **đo đạc trực tiếp trên AWS trong Tuần 2** từ cụm `3 × t3.large` + `1 × t3.medium` và bảng DynamoDB `cassandra-dynamodb-lab-events` (không sử dụng lại số liệu ước lượng hay kiểm chứng nền tảng của Tuần 1).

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

- **Tuân thủ giới hạn Learner Lab:** Tổng `8/8` vCPU (`3 × 2 + 1 × 2`), `98/100` GiB EBS `gp3`, sử dụng `LabInstanceProfile` có sẵn, toàn bộ thao tác triển khai/đo đạc thực hiện qua **AWS Systems Manager (SSM)** không mở SSH (`0.0.0.0/0`).
- **Xác minh cụm khỏe mạnh (`nodetool status`):** Cả 3 node đạt trạng thái `UN` (`Up/Normal`) phân bố trên 3 rack `us-east-1a`, `us-east-1b`, `us-east-1c` với Keyspace `eventlog` cấu hình `NetworkTopologyStrategy` (`'dc1': 3`, `RF=3`).

---

## 2. Kết quả đo đạc cụm khỏe mạnh (`3/3` nodes) — Cassandra vs DynamoDB

Ứng dụng event-log ([run_benchmark.py](../scripts/run_benchmark.py)) thực hiện **300 lượt ghi** (`1 KB` payload + `SHA-256` checksum) và **300 lượt đọc** phân vùng cho từng mức nhất quán trên Cassandra (`CL=ONE`, `CL=QUORUM`, `CL=ALL`) và trên DynamoDB (`PutItem`, `ConsistentRead=False`, `ConsistentRead=True`).

| Hệ thống | Thao tác | Consistency Level | Thành công | Throughput (ops/s) | Mean (ms) | p50 (ms) | p95 (ms) | p99 (ms) | Max (ms) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Cassandra (`RF=3`)** | WRITE | `ONE` | 300/300 (100%) | 166.61 | 5.876 | 4.857 | 10.803 | 23.247 | 47.774 |
| **Cassandra (`RF=3`)** | WRITE | `QUORUM` | 300/300 (100%) | 119.38 | 8.249 | 7.157 | 14.659 | 20.048 | 27.362 |
| **Cassandra (`RF=3`)** | WRITE | `ALL` | 300/300 (100%) | 126.91 | 7.750 | 6.745 | 14.687 | 17.298 | 20.677 |
| **DynamoDB** | WRITE | `QUORUM_MANAGED` | 300/300 (100%) | 143.42 | 6.862 | 6.247 | 11.316 | 18.780 | 53.951 |
| **Cassandra (`RF=3`)** | READ | `ONE` | 300/300 (100%) | 140.65 | 7.095 | 6.041 | 15.088 | 19.942 | 25.847 |
| **Cassandra (`RF=3`)** | READ | `QUORUM` | 300/300 (100%) | 103.89 | 9.610 | 8.854 | 16.849 | 20.141 | 26.582 |
| **Cassandra (`RF=3`)** | READ | `ALL` | 300/300 (100%) | 117.19 | 8.517 | 7.333 | 15.459 | 20.491 | 28.646 |
| **DynamoDB** | READ | `EVENTUAL_READ` | 300/300 (100%) | 166.14 | 5.993 | 5.129 | 11.937 | 15.396 | 19.463 |
| **DynamoDB** | READ | `STRONG_READ` | 300/300 (100%) | 209.99 | 4.749 | 4.782 | 5.630 | 6.658 | 10.712 |

![Latency Comparison Healthy](../../tuan_2/results/charts/01_latency_comparison_healthy.png)
*Hình 1. Phân phối độ trễ (Mean, p95, p99) giữa Cassandra (`RF=3`) và DynamoDB trên cụm khỏe mạnh `3/3` node. Nguồn CSV: [week2_benchmark_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv).*

![Throughput Comparison](../../tuan_2/results/charts/02_throughput_comparison.png)
*Hình 2. Thông lượng đơn luồng (`ops/sec`) của ứng dụng event-log trên Cassandra và DynamoDB.*

**Nhận xét kỹ thuật từ số đo:**
1. **Đánh đổi Latency ↔ Consistency trên Cassandra:** Khi nâng mức nhất quán ghi từ `ONE` (`mean 5.876 ms`) lên `QUORUM` (`mean 8.249 ms`), độ trễ trung bình tăng `+40.4%` do coordinator phải chờ ít nhất `2/3` replica liên AZ xác nhận ghi vào CommitLog/Memtable. Tương tự ở chiều đọc, `CL=QUORUM` (`mean 9.610 ms`) cao hơn `CL=ONE` (`mean 7.095 ms`) vì cần so sánh digest giữa 2 replica.
2. **Độ ổn định đuôi p99 của DynamoDB:** Ở chiều đọc `STRONG_READ`, DynamoDB đạt `p99 = 6.658 ms` và `p95 = 5.630 ms` — thấp hơn đáng kể so với Cassandra `CL=QUORUM` (`p99 = 20.141 ms`) do hạ tầng đa thuê bao SSD NVMe chuyên dụng và đường truyền nội bộ AWS. Tuy nhiên ở chiều ghi `PutItem`, `max = 53.951 ms` có độ biến thiên tương đương Cassandra `ONE` (`max = 47.774 ms`).

---

## 3. Benchmark tải cao `cassandra-stress` (`CL=QUORUM`, `RF=3`, `16` threads)

Để đo khả năng chịu tải đồng thời của cụm `3 × t3.large`, nhóm chạy `cassandra-stress` với `5.000` partition và `16` luồng song song ở mức `CL=QUORUM`:

| Công cụ | Thao tác | Cấu hình | Throughput (`op/s`) | Mean (ms) | Median (ms) | p95 (ms) | p99 (ms) | Max (ms) | Lỗi |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cassandra-stress` | WRITE | `n=5000`, `CL=QUORUM`, `dc1=3`, `16 threads` | **1,891** | 5.5 | 4.4 | 11.9 | 15.8 | 51.0 | 0 |
| `cassandra-stress` | READ | `n=5000`, `CL=QUORUM`, `16 threads` | **2,363** | 5.1 | 4.4 | 11.1 | 14.4 | 24.8 | 0 |

![cassandra-stress QUORUM](../../tuan_2/results/charts/04_cassandra_stress_quorum.png)
*Hình 3. Thông lượng và phân phối độ trễ của `cassandra-stress` ở `CL=QUORUM`, `16` threads. Nguồn: [week2_cassandra_stress_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv), [stress_write_quorum.log](../results/healthy/stress_write_quorum.log), [stress_read_quorum.log](../results/healthy/stress_read_quorum.log).*

---

## 4. Thực nghiệm tắt 1 Node (`2/3` nodes còn lại) — Kiểm chứng CAP & Quorum

Nhóm chủ động dừng EC2 instance **Node 3 (`i-0b2377c1e7be24970`, `10.20.30.32`, `us-east-1c`)** bằng `aws ec2 stop-instances`. Sau khi `nodetool status` xác nhận trạng thái:
- `UN 10.20.10.224` (`us-east-1a`)
- `DN 10.20.30.32` (`us-east-1c`)
- `UN 10.20.20.140` (`us-east-1b`)

Nhóm thực hiện **200 lượt WRITE** và **200 lượt READ** tại `CL=ONE`, `CL=QUORUM` và `CL=ALL`:

| Consistency Level | Điều kiện Quorum ($RF=3$) | Healthy (`3/3`) Avail. | Degraded (`2/3`) Avail. | Degraded Mean (ms) | Degraded p95 (ms) | Lỗi ghi nhận khi mất 1 node |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `WRITE CL=ONE` | $W=1 \le 2$ | 100.0% | **100.0%** (200/200) | 2.384 | 3.557 | Không lỗi |
| `READ CL=ONE` | $R=1 \le 2$ | 100.0% | **100.0%** (200/200) | 3.150 | 4.893 | Không lỗi |
| `WRITE CL=QUORUM` | $W=2 \le 2$ | 100.0% | **100.0%** (200/200) | 4.614 | 7.744 | Không lỗi |
| `READ CL=QUORUM` | $R=2 \le 2$ | 100.0% | **100.0%** (200/200) | 4.597 | 6.355 | Không lỗi |
| `WRITE CL=ALL` | $W=3 > 2$ | 100.0% | **0.0%** (0/200) | N/A | N/A | `Unavailable` (200/200) |
| `READ CL=ALL` | $R=3 > 2$ | 100.0% | **0.0%** (0/200) | N/A | N/A | `Unavailable` (200/200) |

![CAP Node Failure Availability](../../tuan_2/results/charts/03_node_failure_availability_cap.png)
*Hình 4. Tỷ lệ sẵn sàng khi tắt 1 node (`2/3` node còn sống): `CL=ONE` và `CL=QUORUM` duy trì `100%`, trong khi `CL=ALL` sụp đổ về `0%` (`Unavailable`). Nguồn: [week2_consistency_availability_matrix.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv).*

**Kết luận thực nghiệm CAP:**
- Khi mất 1/3 node, **`CL=QUORUM`** ($W=2, R=2, W+R=4 > 3$) là cấu hình tối ưu cho hệ thống cần **tính nhất quán mạnh + chịu lỗi 1 AZ**, đạt **100% tính sẵn sàng** cả đọc lẫn ghi.
- **`CL=ALL`** ($W=3$ hoặc $R=3$) vi phạm tính sẵn sàng ngay khi mất 1 node (`UnavailableException` 100%).

---

## 5. Đối sánh chi phí và xác nhận Teardown tài nguyên

Sau khi hoàn tất toàn bộ phép đo và đồng bộ kết quả về S3 Evidence Bucket (`s3://cassandra-dynamodb-lab-263713650682-us-east-1-evidence/week2/`), nhóm đã thực hiện **xóa toàn bộ stack `cassandra-dynamodb-week2`**:

- **Xác minh Teardown:** `aws cloudformation wait stack-delete-complete --stack-name cassandra-dynamodb-week2` hoàn tất; `aws ec2 describe-instances` trả về **0 instance** đang chạy/dừng; `aws dynamodb list-tables` trả về **0 bảng**.
- **Chi phí thực nghiệm phiên Tuần 2 ([week2_cost_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv)):**
  - `AWS Cost Explorer` (2026-12-01 → 2026-12-13, ghi nhận trước độ trễ cập nhật 24h): **`$0.0000 USD`**.
  - Chi phí ước tính theo đơn giá On-Demand thực tế cho `~0.45 giờ` (~27 phút) chạy cụm `3 × t3.large + 1 × t3.medium + 98 GiB gp3 + DynamoDB PAY_PER_REQUEST`: **`~$0.136 USD`** (rất nhỏ trong ngân sách Learner Lab).

---

## 6. Danh mục tệp kết quả CSV và minh chứng Tuần 2

- [week2_benchmark_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) — Tổng hợp toàn bộ số liệu đo Cassandra (`3/3` & `2/3` node) và DynamoDB
- [week2_cassandra_stress_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv) — Kết quả `cassandra-stress` `CL=QUORUM`
- [week2_consistency_availability_matrix.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv) — Ma trận đối sánh `3/3` healthy vs `2/3` degraded
- [week2_cluster_inventory.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv) — Danh mục 4 EC2 + 1 DynamoDB và trạng thái sau teardown
- [week2_cost_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv) — Tổng hợp Cost Explorer và ước tính chi phí phiên thực nghiệm
- Dữ liệu raw từng request: [results_healthy_3_nodes_raw.csv](../results/healthy/results_healthy_3_nodes_raw.csv) và [results_degraded_2_nodes_raw.csv](../results/degraded/results_degraded_2_nodes_raw.csv)

### Minh chứng ảnh chụp AWS Console (`Account 263713650682`, `us-east-1`)

- [01_s3_week2_healthy.jpg](../results/screenshots/01_s3_week2_healthy.jpg) — Kho minh chứng S3 `week2/healthy/` (CSV + log `cassandra-stress`)
- [02_s3_week2_degraded.jpg](../results/screenshots/02_s3_week2_degraded.jpg) — Kho minh chứng S3 `week2/degraded/` (CSV test tắt 1 node)
- [03_ec2_terminated_4_instances.jpg](../results/screenshots/03_ec2_terminated_4_instances.jpg) — 4 EC2 instances (`3 × t3.large` + `1 × t3.medium`) đã `Terminated` sau teardown
- [04_dynamodb_tables_0.png](../results/screenshots/04_dynamodb_tables_0.png) — DynamoDB `Tables (0)` sau teardown
- [05_cfn_week2_delete_complete.png](../results/screenshots/05_cfn_week2_delete_complete.png) — CloudFormation `cassandra-dynamodb-week2` đạt `DELETE_COMPLETE`
- [06_cfn_active_stacks.png](../results/screenshots/06_cfn_active_stacks.png) — Stack active còn lại (`cassandra-dynamodb-week1` `UPDATE_COMPLETE`)
- [07_aws_cost_explorer.jpg](../results/screenshots/07_aws_cost_explorer.jpg) — AWS Cost Explorer (`$0.00`)
