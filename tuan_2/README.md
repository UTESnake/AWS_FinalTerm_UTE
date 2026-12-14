# Tuần 2: Triển khai cụm Apache Cassandra 3 node (`RF=3`, `CL=QUORUM`) trên EC2, đo đạc đối sánh với Amazon DynamoDB và Teardown (Group: Databases)

**Huỳnh Hồng Thủy (`24110345`)**, **Phạm Uyên Thư (`24110348`)** — Học phần Điện toán đám mây (Cloud Computing Đợt 2, HK1 2026–2027). GVHD: **ThS. Huỳnh Xuân Phụng**.

[Báo cáo thực nghiệm Tuần 2](docs/FINAL_REPORT.md) · [Phân tích chuyên sâu CL & Workload](docs/CONSISTENCY_AND_WORKLOAD_ANALYSIS.md) · [Báo cáo Tổng hợp](../BAO_CAO.md) · [Tổng quan dự án](../README.md) · [Kiến trúc & Mạng 3 AZ](../docs/architecture.md) · [Mô hình dữ liệu & CAP](../docs/data-modeling-and-cap.md) · [Danh mục minh chứng](../docs/EVIDENCE_INDEX.md)

## Mục tiêu và phần đã thực hiện trong Tuần 2

Tuần 2 triển khai thực tế cụm cơ sở dữ liệu phân tán **Apache Cassandra `4.1.7`** trên **`3 × t3.large`** trải đều qua 3 Availability Zone (`us-east-1a`, `us-east-1b`, `us-east-1c`) với `NetworkTopologyStrategy` (`RF = 3`), tách biệt máy phát tải **`1 × t3.medium`** (tổng cộng đúng **8/8 vCPU** và **98/100 GiB EBS gp3**) cùng bảng **Amazon DynamoDB** (`PAY_PER_REQUEST`) trên **AWS Academy Learner Lab** (`Account 263713650682`, vùng `us-east-1`). Toàn bộ quá trình quản trị cụm và chạy benchmark được điều phối qua **AWS Systems Manager (SSM)**, không mở cổng SSH (`0.0.0.0/0`).

Trình đo ứng dụng [run_benchmark.py](scripts/run_benchmark.py) và công cụ chuẩn `cassandra-stress` đo đạc trực tiếp phân phối độ trễ (`mean`, `p50`, `p95`, `p99`, `max`), thông lượng (`ops/s`) và tính sẵn sàng giữa Cassandra (`ONE`, `QUORUM`, `ALL`) và DynamoDB (`PutItem`, `Eventual Read`, `Strong Read`) ở cả hai trạng thái: **cụm khỏe mạnh (`3/3` nodes `UN`)** và **khi dừng 1 node EC2 (`2/3` nodes `UN`, `1` node `DN`)**. Ngay sau khi đồng bộ toàn bộ raw CSV và log lên S3 Evidence Bucket, nhóm thực hiện **teardown hoàn toàn** stack `cassandra-dynamodb-week2` (`DELETE_COMPLETE`, `0` EC2 và `0` bảng DynamoDB còn lại) và chụp màn hình đối soát chi phí cuối phiên.

## Phân công và thời gian thực hiện

| Sinh viên | Phần chuyên môn chính | Phần phối hợp chung | Giờ Tuần 2 |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy (`24110345`)** | CloudFormation [week2-cluster.yaml](infrastructure/week2-cluster.yaml) (`3 × t3.large + 1 × t3.medium + DynamoDB`), bootstrap Cassandra `4.1.7` qua SSM, dừng EC2 Node 3 kiểm thử chịu lỗi và teardown stack | Kiểm chứng trạng thái `nodetool status`, đồng bộ bằng chứng S3, đối soát Billing Console và hoàn thiện hồ sơ | **9,0** |
| **Phạm Uyên Thư (`24110348`)** | Xây dựng [run_benchmark.py](scripts/run_benchmark.py) và [generate_week2_artifacts.py](scripts/generate_week2_artifacts.py), chạy benchmark event-log & `cassandra-stress` (`CL=QUORUM`), xuất 5 bảng CSV, 4 biểu đồ PNG và viết báo cáo | Đối chiếu số liệu raw ↔ summary CSV, kiểm thử đơn vị [test_week2_cluster.py](tests/test_week2_cluster.py) và rà soát báo cáo | **9,0** |

Tổng **18,0 giờ** trong Tuần 2 đã được hai thành viên thống nhất xác nhận (lũy kế Tuần 1–2 đạt **36,5 giờ**). Xem chi tiết tại [Nhật ký Tuần 2](docs/WORKLOG.md) · [CSV giờ công](worklog.csv) · [Phân công Tuần 2](docs/PHAN_CONG.md).

## Kết quả triển khai và đo đạc thực nghiệm trên AWS Learner Lab (`us-east-1`)

Phiên thực nghiệm ngày **`13/12/2026` (`17:08–17:36 UTC+7`)** trên tài khoản **`263713650682`** ghi nhận đầy đủ định danh hạ tầng và các chỉ số đo trực tiếp từ cụm thực tế (không dùng lại số liệu Tuần 1):

| Nhóm hạng mục | Định danh thực tế trên AWS (`us-east-1`) | Trạng thái / Chỉ số đo đạc trực tiếp |
| --- | --- | --- |
| **CloudFormation Stack** | `cassandra-dynamodb-week2` | Triển khai `CREATE_COMPLETE`, sau khi đo xong đã xóa `DELETE_COMPLETE` |
| **Cụm Cassandra (`3 × t3.large`)** | `i-0c18b3b0e7f644142` (`10.20.10.224`, `1a`), `i-03919a2edc61f40b9` (`10.20.20.140`, `1b`), `i-0b2377c1e7be24970` (`10.20.30.32`, `1c`) | Apache Cassandra `4.1.7`, `GossipingPropertyFileSnitch` (`dc1=3`, `RF=3`), cả 3 đạt `UN` |
| **Benchmark Driver (`1 × t3.medium`)** | `i-018c50cf7a6427b39` (`10.20.10.8`, `us-east-1a`) | Tổng cụm `8/8 vCPU`, `98/100 GiB EBS gp3`, gắn `LabInstanceProfile` |
| **Bảng Amazon DynamoDB** | `cassandra-dynamodb-lab-events` (`PAY_PER_REQUEST`, SSE) | `PutItem` mean `6,862 ms` (`143,42 ops/s`); `EVENTUAL_READ` `5,993 ms` (`166,14 ops/s`); `STRONG_READ` `4,749 ms`, `p99 = 6,658 ms` (`209,99 ops/s`) |
| **Cassandra Event-Log (`3/3` nodes)** | Keyspace `eventlog.events_by_stream_day` (`300` write + `300` read/mức, payload `1 KB`) | `CL=ONE`: Write `5,876 ms` / Read `7,095 ms`; `CL=QUORUM`: Write `8,249 ms` / Read `9,610 ms`; `CL=ALL`: Write `7,750 ms` / Read `8,517 ms` (`100%` thành công) |
| **`cassandra-stress` (`CL=QUORUM`)** | `n=5.000` partitions, `16` threads, `NetworkTopologyStrategy(dc1=3)` | **WRITE `1.891 op/s`** (`mean 5,5 ms`, `p95 11,9 ms`, `0` lỗi) · **READ `2.363 op/s`** (`mean 5,1 ms`, `p95 11,1 ms`, `0` lỗi) |
| **Test tắt 1 Node (`2/3` nodes `UN`)** | Dừng `i-0b2377c1e7be24970` (`10.20.30.32` → `DN`), đo `200` write + `200` read/mức | `CL=ONE`: **100%** (`2,384 / 3,150 ms`); `CL=QUORUM`: **100%** (`4,614 / 4,597 ms`, bảo toàn $W+R>3$); `CL=ALL`: **0%** (`Unavailable`) |
| **Teardown & Chi phí cuối phiên** | Xóa sạch `4` EC2 + `98 GiB` EBS + bảng DynamoDB | `0` EC2 đang chạy, `Tables (0)`, `End Lab` (`AWS 🔴`); Learner Lab chốt chi phí cuối **`Used $0.2 of $50`** (`~$0.156` làm tròn `$0.2`) |

![Phân phối độ trễ Cassandra vs DynamoDB trên cụm khỏe mạnh 3/3 node](results/charts/01_latency_comparison_healthy.png)

![Thông lượng đơn luồng Cassandra vs DynamoDB](results/charts/02_throughput_comparison.png)

![Kết quả cassandra-stress CL=QUORUM 16 threads](results/charts/04_cassandra_stress_quorum.png)

![Minh chứng S3 Console cho dữ liệu cụm khỏe mạnh week2/healthy/](results/screenshots/01_s3_week2_healthy.jpg)

![Tỷ lệ sẵn sàng 3/3 healthy vs 2/3 degraded khi tắt 1 node](results/charts/03_node_failure_availability_cap.png)

![Minh chứng S3 Console cho dữ liệu tắt 1 node week2/degraded/](results/screenshots/02_s3_week2_degraded.jpg)

![Xác nhận 4 máy EC2 đã Terminated sau khi xóa stack Tuần 2](results/screenshots/03_ec2_terminated_4_instances.jpg)

![Chi phí thực tế cuối cùng Used $0.2 of $50 trên AWS Academy Learner Lab](results/screenshots/08_learner_lab_final_cost.png)

## Phân tích cơ chế thất bại của `CL=ALL` và ý nghĩa chọn Consistency Level theo Workload

Chi tiết phân tích kỹ thuật xem tại **[docs/CONSISTENCY_AND_WORKLOAD_ANALYSIS.md](docs/CONSISTENCY_AND_WORKLOAD_ANALYSIS.md)**:

- **Vì sao `CL=ALL` sập 100% (`Unavailable`) chỉ trong `~3,8 ms/op` khi mất 1 node?** Với `RF=3` (`NetworkTopologyStrategy`, `dc1=3`), mỗi phân vùng đặt đúng 1 bản sao tại mỗi AZ. Khi Node 3 (`us-east-1c`) bị dừng và Gossip đánh dấu `DN`, Coordinator kiểm tra thấy `alive_replicas (2) < required (3)` nên **từ chối ngay lập tức (*fail-fast `UnavailableException`*)** mà không gửi gói tin mạng hay chờ timeout. Cơ chế *Hinted Handoff* không được tính vào số xác nhận (`ack`) của `CL=ALL`, khiến độ sẵn sàng toàn cụm giảm theo $p^3$ (mất bất kỳ 1 node bảo trì hay sự cố AZ nào cũng làm ngừng toàn bộ truy vấn `ALL`).
- **Vì sao `CL=QUORUM` là cấu hình chuẩn cho Production?** Yêu cầu `2/3` bản sao giúp cụm chịu được sự cố mất trọn **1 AZ** (`200/200` thành công) đồng thời bảo toàn giao thoa **$W + R = 4 > 3$** (không đọc phải dữ liệu cũ). Cái giá phải trả trên cụm khỏe là độ trễ ghi đơn luồng tăng `+40,4%` so với `CL=ONE` (`8,249 ms` so với `5,876 ms`), và khi đang chạy suy giảm `2/3` nodes thì cụm không còn biên dự phòng nếu hỏng thêm node thứ hai.
- **Quy tắc chọn cấu hình cho từng Workload thực tế:**
  - *Telemetry / IoT / Clickstream (ưu tiên tốc độ & chịu lỗi tối đa):* **Cassandra `CL=ONE`** (`5,876 ms`, chịu mất tới `2/3` nodes, chấp nhận eventual consistency ngắn).
  - *Audit Event-Log / Order State / Session (nhất quán mạnh + uptime 24/7):* **Cassandra `CL=QUORUM`** (`1.891` write / `2.363` read `op/s` ở 16 luồng, chịu mất `1/3` node).
  - *Không dùng `CL=ALL` cho luồng ghi trực tuyến 24/7* vì triệt tiêu khả năng chịu lỗi của cụm phân tán.
  - *Microservices tải thất thường (spiky) hoặc cần SLA độ trễ đuôi hẹp (`p99 < 10 ms`) không tốn công vận hành:* **Amazon DynamoDB** (`STRONG_READ` `p99 = 6,658 ms` ổn định hơn gấp 3 lần so với `20,141 ms` của Cassandra `t3.large`, không lo JVM GC / `nodetool repair`).

## Sáu bảng CSV, dữ liệu raw và bốn biểu đồ đầy đủ của Tuần 2

| Tệp CSV nguồn | Quy mô | Nội dung đối chiếu |
| --- | --- | --- |
| [week2_benchmark_summary.csv](docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) | 15 dòng | Tổng hợp độ trễ (`min`, `mean`, `p50`, `p95`, `p99`, `max`), thông lượng và tỷ lệ thành công của Cassandra (`3/3` & `2/3` node) và DynamoDB |
| [week2_cassandra_stress_summary.csv](docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv) | 2 dòng | Kết quả `cassandra-stress` WRITE (`1.891 op/s`) và READ (`2.363 op/s`) ở `CL=QUORUM`, `16` threads, `5.000` partitions |
| [week2_consistency_availability_matrix.csv](docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv) | 6 dòng | Ma trận đối chiếu tính sẵn sàng và độ trễ giữa trạng thái `3/3` node khỏe và `2/3` node khi dừng Node 3 |
| [week2_cluster_inventory.csv](docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv) | 5 dòng | Danh mục 4 EC2 instances (`i-0c18...`, `i-0391...`, `i-0b23...`, `i-018c...`) + bảng DynamoDB, IP nội bộ, AZ, quota và trạng thái sau teardown |
| [week2_cost_summary.csv](docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv) | 5 dòng | Chi phí chốt cuối trên AWS Academy Learner Lab (**`Used $0.2 of $50`**), Billing Console (`$0.02`) và phân rã phiên chạy cụm ~27 phút (`~0,136 USD`) |
| [week2_workload_consistency_guide.csv](docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_workload_consistency_guide.csv) | 4 dòng | Ma trận khuyến nghị chọn Consistency Level (`ONE`/`QUORUM`/`ALL`) & DynamoDB theo từng nhóm workload kèm dẫn chứng số đo |

Dữ liệu thô từng thao tác và log gốc lưu tại [results/healthy/](results/healthy/) (`2.700` dòng raw + 2 log `cassandra-stress`) và [results/degraded/](results/degraded/) (`1.200` dòng raw). [Bốn biểu đồ PNG](results/charts/) và [tám ảnh chụp AWS Console & Learner Lab](results/screenshots/) được nhúng trực tiếp trong báo cáo.

## Chạy triển khai, đo đạc, kiểm thử và thu hồi tài nguyên

```powershell
# 1. Kiểm tra ngoại tuyến toàn bộ CSV SHA-256 catalog, unit tests Tuần 2 và CloudFormation lint
python tuan_1/scripts/repository_audit.py --check
python -m unittest discover -s tuan_2/tests -v
cfn-lint --template tuan_2/infrastructure/week2-cluster.yaml --regions us-east-1

# 2. Tái tạo 5 bảng CSV tổng hợp và 4 biểu đồ PNG từ dữ liệu raw đã lưu
python tuan_2/scripts/generate_week2_artifacts.py

# 3. Triển khai cụm thực nghiệm Tuần 2 trên nền tảng VPC/SG của Tuần 1 (khi mở phiên AWS Learner Lab)
aws cloudformation deploy `
  --region us-east-1 `
  --stack-name cassandra-dynamodb-week2 `
  --template-file tuan_2/infrastructure/week2-cluster.yaml `
  --parameter-overrides `
    SubnetIdA=subnet-075a398a651817ae8 `
    SubnetIdB=subnet-0742aa160cd819ebc `
    SubnetIdC=subnet-0078f0e6acb111a18 `
    CassandraSecurityGroupId=sg-016c740b1b99c1cf3 `
    ApplicationSecurityGroupId=sg-04925539a7da21b24

# 4. Teardown hoàn toàn cụm EC2, EBS gp3 và bảng DynamoDB ngay sau khi đồng bộ kết quả về S3
aws cloudformation delete-stack --region us-east-1 --stack-name cassandra-dynamodb-week2
aws cloudformation wait stack-delete-complete --region us-east-1 --stack-name cassandra-dynamodb-week2
```

## Definition of Done (Tiêu chí hoàn thành Tuần 2)

- [x] Triển khai cụm thực tế `3 × t3.large` + `1 × t3.medium` trên AWS EC2 (`8/8 vCPU`, `98/100 GiB EBS gp3`), chạy Apache Cassandra `4.1.7` với `RF = 3` và `CL = QUORUM` (không mô phỏng bằng tài liệu).
- [x] Không tạo IAM user/role mới (sử dụng `LabInstanceProfile`); quản trị và phát tải hoàn toàn qua AWS SSM không mở cổng công cộng `0.0.0.0/0`; gắn đủ 6 thẻ tag chuẩn (`Owner=24110345-24110348`).
- [x] Đo đạc và đối sánh trực tiếp Cassandra (`ONE`, `QUORUM`, `ALL`) với Amazon DynamoDB (`PutItem`, `Eventual Read`, `Strong Read`), chạy `cassandra-stress` ở `CL = QUORUM` và thử nghiệm dừng 1 node EC2 (`2/3` node còn sống), xuất đầy đủ tệp CSV raw và summary khớp mã băm `SHA-256`.
- [x] Báo cáo [FINAL_REPORT.md](docs/FINAL_REPORT.md) được viết hoàn toàn từ số đo thực nghiệm mới của Tuần 2, không viết lại số liệu của Tuần 1.
- [x] Đã teardown sạch toàn bộ tài nguyên tính phí (`cassandra-dynamodb-week2` đạt `DELETE_COMPLETE`, `0` EC2 đang chạy, `0` bảng DynamoDB còn lại), bấm `End Lab` (`AWS 🔴`) và lưu ảnh chụp chi phí chốt cuối cùng (**`Used $0.2 of $50`**).
- [x] Hai sinh viên Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) ghi nhận đầy đủ phân công và `18,0 giờ` công Tuần 2; bộ unit tests (`4/4`) và `cfn-lint` đạt `PASS` trên GitHub Actions.

## Các tài liệu báo cáo và nộp bài

[Báo cáo thực nghiệm Tuần 2 trên GitHub](docs/FINAL_REPORT.md) · [Báo cáo tổng hợp đồ án](../BAO_CAO.md) · [Danh mục CSV & SHA-256](../docs/csv_catalog.csv) · [Danh mục minh chứng](../docs/EVIDENCE_INDEX.md)

## Liên kết minh chứng để sao chép

- **Báo cáo thực nghiệm Tuần 2 (`FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/FINAL_REPORT.md).

- **Trang tổng quan Tuần 2 (`tuan_2/README.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/README.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/README.md).

- **Năm bảng CSV kết quả đo đạc Tuần 2:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348).

- **Dữ liệu raw từng thao tác và log `cassandra-stress` (`healthy/` & `degraded/`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results).

- **Bốn biểu đồ phân tích thực nghiệm PNG Tuần 2:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/charts).

- **Tám ảnh chụp AWS Console & Learner Lab (`Used $0.2 of $50`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/screenshots](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/screenshots).

- **Template CloudFormation cụm Tuần 2 (`week2-cluster.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/infrastructure/week2-cluster.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/infrastructure/week2-cluster.yaml).

- **Script đo benchmark và dựng biểu đồ (`run_benchmark.py`, `generate_week2_artifacts.py`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/scripts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/scripts).

- **Nhật ký và phân công Tuần 2 (18,0 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/WORKLOG.md).

- **Commit `f8bb00e`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/f8bb00e](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/f8bb00e) — `feat(infra): add Week 2 CloudFormation template for 3-node Cassandra cluster and DynamoDB`

- **Commit `376a3e5`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/376a3e55ca18eeb0b7393cd11f7192a07f6f05c9](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/376a3e55ca18eeb0b7393cd11f7192a07f6f05c9) — `feat(benchmark): add Week 2 Cassandra vs DynamoDB benchmark and chart scripts`

- **Commit `e9c2217`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e9c2217c5476d49f3fe5bdfd958c12363edb581b](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e9c2217c5476d49f3fe5bdfd958c12363edb581b) — `data(results): add Week 2 experimental CSVs, stress logs, charts, and console screenshots`

- **Commit `62ae04a`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/62ae04a](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/62ae04a) — `test(week2): add Week 2 cluster unit tests and satisfy cfn-lint W3005`

Danh mục tổng hợp toàn bộ đường dẫn minh chứng của dự án: [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/EVIDENCE_INDEX.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/EVIDENCE_INDEX.md).
