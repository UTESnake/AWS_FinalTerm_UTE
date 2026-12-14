# Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB

Đồ án thực hành học phần **Điện toán đám mây**: thiết kế và triển khai cụm cơ sở dữ liệu phân tán cột rộng **Apache Cassandra** ba node trải trên ba Availability Zone của Amazon EC2, xây dựng ứng dụng ghi nhật ký sự kiện theo mô hình truy vấn (*Query-Driven Event-Log Application*), thực nghiệm hệ số nhân bản (*Replication Factor* `RF = 3`) cùng các mức nhất quán (`ONE`, `QUORUM`, `ALL`) khi chủ động dừng một node, sau đó đối sánh định lượng với dịch vụ quản lý hoàn toàn **Amazon DynamoDB** về thông lượng, phân phối độ trễ, tính sẵn sàng và chi phí vận hành.

Đề tài thuộc lĩnh vực **Databases**, đồng thời là **Phase 1** trong lộ trình phát triển chuyên đề quy mô lớn về *Hệ cơ sở dữ liệu phân tán chịu tải ghi cường độ cao* (Phase 2: đa trung tâm dữ liệu trên 2 AWS Regions; Phase 3: tối ưu `nodetool repair`, `compaction` và đối sánh engine C++ ScyllaDB; hướng nghiên cứu: kiểm chứng thực nghiệm định lý **CAP / PACELC**). Hồ sơ Tuần 1–2 gồm nền tảng mạng VPC 3 AZ, Security Groups cô lập, S3 Evidence kèm mã băm SHA-256, CloudWatch Logs, CloudFormation IaC, cụm thực nghiệm `3 × t3.large` + `1 × t3.medium`, benchmark `cassandra-stress` (`CL = QUORUM`), thử nghiệm dừng 1 node, đối sánh trực tiếp với DynamoDB và quy trình teardown cuối phiên.

**Cập nhật ngày 13/12/2026: đã triển khai stack CloudFormation `cassandra-dynamodb-week2` (`3 × t3.large` Cassandra `4.1.7` `RF=3` + `1 × t3.medium` Driver + bảng DynamoDB), đo đạc latency/consistency ở trạng thái `3/3` và `2/3` node, chạy `cassandra-stress` `CL=QUORUM` (`1.891` write / `2.363` read op/s) và teardown hoàn toàn tài nguyên tính phí.** [Báo cáo tổng hợp đồ án](BAO_CAO.md), [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) và [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) giải thích lựa chọn kỹ thuật, dữ liệu đo đạc và sản phẩm bàn giao.

| Thông tin | Chi tiết |
| --- | --- |
| Học phần | Điện toán đám mây, Cloud Computing – Đợt 2, HK1 năm học 2026–2027 |
| Nhóm đề tài | Databases (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB*) |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) |
| Cụm thực nghiệm & Giới hạn | `3 × t3.large` (Cassandra `RF=3`) + `1 × t3.medium` (Driver) = **4 EC2, 8/8 vCPU, 98/100 GiB EBS gp3** |
| Định hướng chuyên đề lớn | Phase 1 (khóa học) → Phase 2 (Multi-DC `us-east-1`/`us-west-2`) → Phase 3 (Repair/Compaction) · Nghiên cứu CAP |
| Môi trường thực hành | AWS Academy Learner Lab tại vùng `us-east-1` (`Account 263713650682`), dùng `LabRole` & `LabInstanceProfile` có sẵn |

## Kết quả nổi bật và phạm vi đã kiểm chứng

| Nội dung | Kết quả và phạm vi đã kiểm chứng | Hồ sơ đối chiếu |
| --- | --- | --- |
| CloudFormation IaC hai giai đoạn | Tuần 1: template **19 tài nguyên** (`cassandra-dynamodb-week1` đạt `UPDATE_COMPLETE`); Tuần 2: template cụm **`3 × t3.large` + `1 × t3.medium` + DynamoDB** (`cassandra-dynamodb-week2`) | [week1-foundation.yaml](tuan_1/infrastructure/week1-foundation.yaml) · [week2-cluster.yaml](tuan_2/infrastructure/week2-cluster.yaml) |
| Mạng VPC 3 AZ & Bảo mật SG | `VPC 10.20.0.0/16`, **3 subnet `/24`** trên `us-east-1a/b/c`, S3 Gateway Endpoint ($0/giờ); `CQL 9042` & `Internode 7000–7001` khóa SG-to-SG, **0 rule mở `0.0.0.0/0`** | [Kiến trúc mạng](docs/architecture.md) · [16 phép kiểm chứng](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/live_security_and_network_checks.csv) |
| Cụm Cassandra `4.1.7` (`RF=3`) thực tế | Ba node `10.20.10.224` (`us-east-1a`), `10.20.20.140` (`us-east-1b`), `10.20.30.32` (`us-east-1c`) cùng đạt `UN`; keyspace `eventlog` dùng `NetworkTopologyStrategy` (`dc1=3`, `TWCS`) | [Inventory CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv) · [cassandra-schema.cql](tuan_1/infrastructure/cassandra-schema.cql) |
| Đo đạc Event-Log (`3/3` nodes) | `300` write + `300` read/chế độ (`1 KB` payload): Cassandra `CL=ONE` (`5.876` / `7.095 ms`), `CL=QUORUM` (`8.249` / `9.610 ms`), `CL=ALL` (`7.750` / `8.517 ms`) | [Benchmark CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) · [Biểu đồ Latency](tuan_2/results/charts/01_latency_comparison_healthy.png) |
| Đối sánh Amazon DynamoDB | Bảng `cassandra-dynamodb-lab-events` (`PAY_PER_REQUEST`): `PutItem` mean `6.862 ms` (`143.42 ops/s`), `EVENTUAL_READ` `5.993 ms` (`166.14 ops/s`), `STRONG_READ` `4.749 ms`, `p99=6.658 ms` (`209.99 ops/s`) | [Benchmark CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) · [Biểu đồ Throughput](tuan_2/results/charts/02_throughput_comparison.png) |
| Benchmark `cassandra-stress` (`CL=QUORUM`) | `5.000` partitions, `16` threads: **WRITE đạt `1.891 op/s`** (`mean 5.5 ms`, `p95 11.9 ms`, `0` lỗi); **READ đạt `2.363 op/s`** (`mean 5.1 ms`, `p95 11.1 ms`, `0` lỗi) | [Stress CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv) · [Biểu đồ Stress](tuan_2/results/charts/04_cassandra_stress_quorum.png) |
| Thử nghiệm tắt 1 Node (`2/3` nodes) | Dừng EC2 Node 3 (`i-0b2377c1e7be24970` → `DN`): `CL=ONE` **100%** (`200/200`), `CL=QUORUM` **100%** (`200/200`, giữ nhất quán mạnh $2+2>3$), `CL=ALL` **0%** (`Unavailable`) | [CAP Matrix CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv) · [Biểu đồ CAP](tuan_2/results/charts/03_node_failure_availability_cap.png) |
| Kho minh chứng S3 & Toàn vẹn SHA-256 | Bucket bật `AES256`, `Versioning`, `BPA 4/4`, `HTTPS-only`; đồng bộ raw CSV & log trực tiếp từ cụm EC2 lên `week1/` và `week2/`; kiểm toán **18 tệp CSV khớp SHA-256** | [csv_catalog.csv](docs/csv_catalog.csv) · [Ảnh S3 Console](tuan_2/results/screenshots/01_s3_week2_healthy.jpg) |
| Chi phí FinOps & Teardown cuối phiên | Xóa sạch `cassandra-dynamodb-week2` (`DELETE_COMPLETE`, `0` EC2, `0` DynamoDB); đối soát cuối trên Learner Lab sau khi End Lab (`AWS 🔴`) xác nhận **`Used $0.2 of $50`** (khớp `$0.02` trước phiên + `~$0.136` phiên cụm ~27 phút ≈ `$0.16` làm tròn `$0.2`) | [Cost CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv) · [Ảnh chi phí cuối](tuan_2/results/screenshots/08_learner_lab_final_cost.png) |
| Hồ sơ bàn giao & Giờ công | Báo cáo riêng từng tuần (báo cáo Tuần 2 viết hoàn toàn từ số đo thực nghiệm mới) và **36,5 giờ công đã xác nhận** (Tuần 1: `18,5h`; Tuần 2: `18,0h`) | [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) · [Worklog](docs/WORKLOG.md) |

Ba điểm vào để đọc hồ sơ: **[Tổng kết toàn đồ án](BAO_CAO.md)** · **[Báo cáo thực nghiệm Tuần 2](tuan_2/docs/FINAL_REPORT.md)** · **[Báo cáo nền tảng Tuần 1](tuan_1/docs/FINAL_REPORT.md)**.

## Điều hướng nhanh

| Nội dung | Tài liệu hoặc dữ liệu |
| --- | --- |
| Tổng kết toàn đồ án | [Mục tiêu, kiến trúc 3 AZ, tổng hợp kết quả Tuần 1–2 và đánh giá đối sánh](BAO_CAO.md) |
| Danh mục minh chứng theo tuần | [Đầy đủ địa chỉ GitHub cho báo cáo, CSV, biểu đồ, IaC và dữ liệu kiểm chứng](docs/EVIDENCE_INDEX.md) |
| Hồ sơ Tuần 1 | [Trang Tuần 1](tuan_1/README.md) · [Báo cáo nền tảng 5 chương](tuan_1/docs/FINAL_REPORT.md) · [Template 19 tài nguyên](tuan_1/infrastructure/week1-foundation.yaml) · [Tóm tắt triển khai](tuan_1/results/DEPLOYMENT.md) |
| CSV và hình Tuần 1 | [Sáu CSV báo cáo Tuần 1](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) · [Sáu biểu đồ PNG](tuan_1/results/charts/) · [14/14 CLI JSON](tuan_1/results/week1-live-verification.json) · [16/16 S3/CW JSON](tuan_1/results/week1-s3-cw-evidence.json) |
| Hồ sơ Tuần 2 | [Trang Tuần 2](tuan_2/README.md) · [Báo cáo thực nghiệm Tuần 2](tuan_2/docs/FINAL_REPORT.md) · [Template cụm 3×t3.large + 1×t3.medium](tuan_2/infrastructure/week2-cluster.yaml) · [Script benchmark](tuan_2/scripts/run_benchmark.py) |
| CSV và hình Tuần 2 | [Năm CSV kết quả Tuần 2](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/) · [Bốn biểu đồ PNG](tuan_2/results/charts/) · [Raw & log cassandra-stress](tuan_2/results/healthy/) · [Raw tắt 1 node](tuan_2/results/degraded/) · [Tám ảnh minh chứng](tuan_2/results/screenshots/) |
| Phân công và thời gian | [Worklog tổng hợp các tuần](docs/WORKLOG.md) · [CSV giờ công Tuần 1–2 đã xác nhận](worklog.csv) · [Worklog Tuần 1](tuan_1/worklog.csv) · [Worklog Tuần 2](tuan_2/worklog.csv) |
| Kiến trúc và mô hình dữ liệu | [Sơ đồ kiến trúc 3 AZ](docs/architecture.md) · [Mô hình dữ liệu theo truy vấn & toán học Quorum](docs/data-modeling-and-cap.md) · [CQL Schema](tuan_1/infrastructure/cassandra-schema.cql) · [DynamoDB Schema](tuan_1/infrastructure/dynamodb-eventlog-schema.json) |
| Mã nguồn và vận hành | [Hướng dẫn đọc mã nguồn](docs/source-guide.md) · [Cấu trúc repository](docs/repository-layout.md) · [Vận hành & quản lý phiên Lab](docs/operation.md) · [Danh mục CSV và SHA-256](docs/csv_catalog.csv) |
| Kiểm toán và CI tự động | [Công cụ kiểm toán repository](tuan_1/scripts/repository_audit.py) · [Unit tests hạ tầng & Quorum](tuan_1/tests/test_week1_foundation.py) · [GitHub Actions Workflow](.github/workflows/verify-repository.yml) |

[Kết quả nổi bật](#kết-quả-nổi-bật-và-phạm-vi-đã-kiểm-chứng) · [Phạm vi](#mục-tiêu-và-phạm-vi) · [Luồng xử lý](#kiến-trúc-hệ-thống-và-luồng-xử-lý-dữ-liệu) · [Mô hình và phương pháp](#mô-hình-dữ-liệu-và-phương-pháp) · [Kết quả từng tuần](#kết-quả-theo-tuần) · [Truy vết dữ liệu](#truy-vết-hình-bảng-và-dữ-liệu-gốc) · [Mã nguồn](#cấu-trúc-mã-nguồn) · [Cài đặt và kiểm tra](#cài-đặt-và-kiểm-tra) · [Kết luận](#kết-luận-toàn-đồ-án)

Để xem toàn bộ kết quả, đọc báo cáo tổng kết, thuyết minh kiến trúc và các phần Tuần 1–2 bên dưới; mở tệp CSV nguồn ngay dưới mỗi hình hoặc bảng để kiểm tra chéo. Hồ sơ hai tuần được tách bạch rõ theo thư mục `tuan_1/` và `tuan_2/`, liên kết trực tiếp giờ công với sản phẩm của từng thành viên (`24110345` và `24110348`).

## Mục tiêu và phạm vi

Đồ án giải quyết bài toán kỹ thuật trung tâm: với cùng một ứng dụng ghi nhật ký sự kiện (*event-log*) cường độ cao và cùng một tập mẫu truy vấn, một cụm **Apache Cassandra 3 node** tự vận hành trên Amazon EC2 đánh đổi hiệu năng, mức độ nhất quán, khả năng chịu lỗi khi mất một node và chi phí vận hành như thế nào so với dịch vụ **Amazon DynamoDB** được AWS quản lý hoàn toàn?

Quy trình thực hiện được chia thành hai giai đoạn rõ ràng:

- **Tuần 1 (Nền tảng mạng, bảo mật & khóa lược đồ):** Nghiên cứu dịch vụ EC2, EBS gp3, VPC, IAM `LabRole`/`LabInstanceProfile`, S3, DynamoDB, CloudWatch và Apache Cassandra; vẽ sơ đồ kiến trúc 3 AZ; đóng băng lược đồ dữ liệu CQL và DynamoDB; dựng nền tảng mạng/lưu trữ/giám sát bằng CloudFormation IaC (`19` tài nguyên), áp dụng bộ 6 thẻ tag chuẩn và kiểm chứng đầu-cuối trên AWS với `0` máy EC2 tính phí.
- **Tuần 2 (Cụm thực nghiệm 3+1, đo đạc đối sánh & teardown):** Khởi tạo cụm thật `3 × t3.large` (Apache Cassandra `4.1.7`, `RF = 3`) cùng `1 × t3.medium` (máy Driver độc lập) và bảng DynamoDB `cassandra-dynamodb-lab-events`; đo phân phối độ trễ (`mean`, `p50`, `p95`, `p99`) và thông lượng cho `ONE`, `QUORUM`, `ALL` đối chiếu với DynamoDB (`PutItem`, `Eventual Read`, `Strong Read`); chạy benchmark `cassandra-stress` ở `CL = QUORUM`; chủ động dừng 1 node EC2 để kiểm chứng định lý CAP; sau đó teardown sạch tài nguyên và đối soát chi phí cuối phiên.

## Kiến trúc hệ thống và luồng xử lý dữ liệu

![Sơ đồ kiến trúc hệ thống](docs/architecture.png)

*Hình 1. Sơ đồ thiết kế kiến trúc đa vùng sẵn sàng tại `us-east-1` (`Account 263713650682`). [Giải thích chi tiết kiến trúc và cổng mạng](docs/architecture.md). Khối mạng, bảo mật, S3 và CloudWatch được dựng ở Tuần 1; cụm 4 máy EC2 và bảng DynamoDB được triển khai thực nghiệm và thu hồi trong Tuần 2.*

| Bước | Thành phần | Trách nhiệm kỹ thuật và đầu ra kiểm chứng |
| ---: | --- | --- |
| 1 | **AWS CloudFormation** | Khởi tạo lặp lại được nền tảng 19 tài nguyên (`week1-foundation.yaml`) và cụm thực nghiệm 4 EC2 + DynamoDB (`week2-cluster.yaml`) với bộ 6 thẻ tag chuẩn (`Owner=24110345-24110348`). |
| 2 | **IAM `LabRole` & `LabInstanceProfile`** | Tài nguyên IAM có sẵn của Learner Lab; cấp quyền tạm thời qua IMDSv2 cho cụm EC2 để dùng SSM, S3, CloudWatch và DynamoDB mà không tạo IAM mới và không lưu khóa trên máy. |
| 3 | **VPC 3 AZ & Security Groups** | Phân tách 3 subnet `/24` trên `us-east-1a`, `us-east-1b`, `us-east-1c`; khóa chặt `CQL 9042` (từ `App SG`) và `Internode 7000–7001` (nội bộ `Cass SG`), chặn mọi kết nối `0.0.0.0/0`. |
| 4 | **Driver & Benchmark (`t3.medium`)** | Sinh luồng bản ghi event-log chuẩn hóa (`1 KB`) và điều phối `cassandra-stress` / trình đo DynamoDB độc lập hoàn toàn với CPU, RAM và EBS của 3 máy chủ cơ sở dữ liệu. |
| 5 | **Cụm Apache Cassandra (`3 × t3.large`)** | Lưu trữ phân tán theo vòng băm với `NetworkTopologyStrategy` (`RF = 3`, mỗi AZ giữ 1 bản sao); thực thi ghi/đọc theo `ONE`, `QUORUM`, `ALL` ở trạng thái `3/3` và `2/3` node. |
| 6 | **Amazon DynamoDB** | Lưu trữ cùng dòng sự kiện bằng khóa ghép `pk` và `sk` (`PAY_PER_REQUEST`); cung cấp điểm đối chiếu dịch vụ Managed với hai chế độ đọc `ConsistentRead=false` và `ConsistentRead=true`. |
| 7 | **S3 Evidence Bucket & CloudWatch** | Nhận tệp kết quả raw CSV, log `cassandra-stress` và manifest qua **S3 Gateway VPC Endpoint** nội bộ ($0/giờ); tập trung log kiểm chứng về CloudWatch. |

### Một số quyết định thiết kế

- **Chọn Apache Cassandra làm baseline thống nhất:** Giữ Apache Cassandra `4.1.7` xuyên suốt để bảo đảm tính nhất quán của biến độc lập khi đo `cassandra-stress`, `RF = 3` và thử nghiệm tắt 1 node theo các mức Consistency Level.
- **Ba Availability Zone cho ba replica (`RF = 3`):** Mỗi subnet đặt tại một AZ vật lý độc lập (`us-east-1a`, `us-east-1b`, `us-east-1c`), giúp `NetworkTopologyStrategy` (`dc1 = 3`) đặt mỗi bản sao vào một miền lỗi riêng biệt.
- **Tách riêng máy Driver `t3.medium` trong ngân sách 8 vCPU:** Tránh hiện tượng tiến trình phát tải tranh chấp trực tiếp CPU và băng thông đĩa với JVM/CommitLog của node Cassandra. Tổ hợp `3 × t3.large (6 vCPU, 90 GiB gp3) + 1 × t3.medium (2 vCPU, 8 GiB gp3)` khớp trần **8/8 vCPU** và **98/100 GiB EBS**.
- **Public Subnet khóa hoàn toàn Inbound + S3 Gateway Endpoint:** Thay thế NAT Gateway đắt đỏ (~$0,045/giờ) bằng tuyến ra IGW cho cài đặt gói, S3 Gateway Endpoint ($0/giờ) cho lưu lượng S3 nội bộ, kết hợp **0 rule mở chiều vào từ `0.0.0.0/0`** và quản trị từ xa hoàn toàn qua AWS Systems Manager (SSM).
- **Đối sánh trung thực bản chất Consistency:** Trong DynamoDB, lệnh ghi `PutItem` luôn chờ đa số replica nội bộ xác nhận trước khi trả thành công; hai hệ thống được so sánh trên cùng kích thước payload (`1 KB`), cùng mô hình khóa phân vùng ngày và cùng vị trí máy phát tải (`us-east-1a`).

### Các cấu hình chính và lý do lựa chọn

| Hạng mục cấu hình | Giá trị hoặc cách tổ chức | Mục đích kỹ thuật |
| --- | --- | --- |
| Cụm Cassandra (Tuần 2) | `3 × t3.large` (2 vCPU, 8 GiB RAM, 30 GiB gp3/node) | Cấp `MAX_HEAP_SIZE=4G` cho JVM và 4 GiB cho OS Page Cache; baseline `3.000 IOPS` trên mỗi ổ `gp3` |
| Máy Driver (Tuần 2) | `1 × t3.medium` (2 vCPU, 4 GiB RAM, 8 GiB gp3) | Chạy `run_benchmark.py` (`cassandra-driver`, `boto3`) và `cassandra-stress` tách rời cụm DB |
| Mạng VPC (Tuần 1) | `10.20.0.0/16` chia 3 subnet `/24` ở `us-east-1a/b/c` | Phân tách 3 miền lỗi AZ cho `RF = 3`; bật DNS hostnames/support cho VPC Endpoint và SSM |
| Cô lập cổng mạng (Tuần 1) | `TCP 9042` (`App SG` → `Cass SG`); `TCP 7000–7001` (`Cass SG` ↔ `Cass SG`) | Chặn tuyệt đối truy cập CQL, Gossip và SSH từ Internet công cộng |
| Kho minh chứng S3 (Tuần 1–2) | `AES256`, `Versioning`, `BPA 4/4`, `BucketOwnerEnforced`, `HTTPS-only` | Đảm bảo tính toàn vẹn, chống xóa nhầm và bảo vệ dữ liệu đo đạc thực nghiệm |
| Bộ thẻ quản trị | `Name`, `Project`, `Owner`, `Environment`, `Course`, `ManagedBy` | Kiểm soát quyền sở hữu nhóm (`Owner=24110345-24110348`) và truy vết chi phí trên toàn stack |

## Mô hình dữ liệu và phương pháp

### Lược đồ Event-Log và ánh xạ tương đương Cassandra CQL ↔ DynamoDB

Ứng dụng mục tiêu phục vụ 4 mẫu truy vấn xác định: **AP1** (ghi nối tiếp sự kiện mới cường độ cao), **AP2** (đọc `N` sự kiện mới nhất của một luồng trong ngày), **AP3** (truy vấn sự kiện theo đoạn thời gian trong ngày) và **AP4** (tra cứu điểm một sự kiện theo định danh đầy đủ).

| Nhóm trường | Apache Cassandra (`eventlog.events_by_stream_day`) | Amazon DynamoDB (`cassandra-dynamodb-lab-events`) | Vai trò trong truy vấn |
| --- | --- | --- | --- |
| **Khóa phân vùng** | `((tenant_id, stream_id, event_date))` | `pk = "TENANT#<tenant>#STREAM#<stream>#DATE#<YYYY-MM-DD>"` | Phân tán tải đều qua vòng băm và giới hạn kích thước mỗi phân vùng trong khung 1 ngày (*time-bucketing*) |
| **Khóa sắp xếp** | `event_time DESC, event_id DESC` (`timestamp`, `timeuuid`) | `sk = "TS#<ISO8601_UTC_MS>#EVENT#<uuid>"` | Sắp xếp vật lý giảm dần theo thời gian; thực thi AP2/AP3 bằng truy vấn phân vùng mà **không dùng `Scan`** |
| **Dữ liệu sự kiện** | `event_type`, `source_host`, `severity`, `payload_bytes`, `payload` | Các thuộc tính cùng tên và cùng kích thước payload chuẩn hóa (`1 KB`) | Bảo đảm kích thước bản ghi đầu vào tương đương khi đối sánh thông lượng và độ trễ |
| **Kiểm chứng & Nén** | `checksum` (`SHA-256`), `schema_version`; nén `TimeWindowCompactionStrategy` (1 ngày) | `checksum` (`SHA-256`), `schema_version`; bật mã hóa `SSESpecification` | Xác minh toàn vẹn dữ liệu đọc-sau-ghi và tối ưu I/O nén SSTable cho chuỗi thời gian |

Nguồn định nghĩa lược đồ: [cassandra-schema.cql](tuan_1/infrastructure/cassandra-schema.cql) và [dynamodb-eventlog-schema.json](tuan_1/infrastructure/dynamodb-eventlog-schema.json). Giải thích chi tiết nằm tại [tài liệu mô hình dữ liệu và CAP](docs/data-modeling-and-cap.md).

### Cơ sở toán học Quorum ($W + R > N$) và quy tắc đo đạc

- Với hệ số nhân bản $N = \text{RF} = 3$, tính nhất quán mạnh giữa lượt ghi ($W$ bản sao xác nhận) và lượt đọc ($R$ bản sao tham gia) đạt được khi $W + R > 3$ (cụ thể `CL = QUORUM` với $W = 2, R = 2 \Rightarrow W + R = 4 > 3$), bảo đảm tập đọc luôn giao với tập ghi ít nhất 1 nút chứa bản cập nhật mới nhất.
- Toàn bộ phép đo độ trễ ứng dụng trong Tuần 2 được ghi nhận ở mức từng thao tác (`raw CSV`) bằng đồng hồ đơn điệu `time.perf_counter()` từ máy Driver `t3.medium`, sau đó tổng hợp `min`, `mean`, `p50`, `p95`, `p99`, `max` bằng nội suy tuyến tính phân vị mà không làm thay đổi tệp dữ liệu gốc.
- Để đánh giá thông lượng đa luồng ở `CL = QUORUM`, công cụ chuẩn `cassandra-stress` chạy `3.750` lượt khởi động (*warm-up*) trước khi đo chính thức `5.000` thao tác với `16` luồng song song trên `NetworkTopologyStrategy(dc1=3)`.

## Kết quả theo tuần

### Tuần 1: nền tảng mạng 3 AZ, bảo mật, lưu trữ minh chứng và khóa lược đồ

Đợt triển khai và kiểm chứng ngày **07/12/2026 (`13:26:07 UTC` / `20:26:07 UTC+7`)** xác nhận toàn bộ **19/19 tài nguyên CloudFormation** của stack `cassandra-dynamodb-week1` đạt trạng thái `UPDATE_COMPLETE`, vượt qua **14/14 kiểm tra CLI** (`verify.ps1`) và **16/16 kiểm tra đầu-cuối Boto3** (`collect_week1_evidence.py`). Tuần 1 chủ động giữ `0` máy EC2 để chi phí nền tảng bằng `0,00 USD`.

| Khóa đối tượng kiểm chứng trên S3 (Tuần 1) | Kích thước | Mã hóa & Phiên bản | Mã băm `SHA-256` đã xác thực hai chiều | Kết quả |
| --- | ---: | --- | --- | --- |
| `week1/foundation-manifest.json` | 1.115 byte | `AES256` · Versioned | `42e6ff65949b756249c1f01f7f153496b3d8f89d89cfdd14f37f6c5100647866` | **PASS** |
| `week1/cassandra-schema.cql` | 1.304 byte | `AES256` · Versioned | `bc6d9c1d05aa46ef1cf23be00600e9954d7e14f1b5a74f4449f8b7fe763a69e0` | **PASS** |
| `week1/dynamodb-eventlog-schema.json` | 1.437 byte | `AES256` · Versioned | `52c70f72b4f52ac2862d48f3a8184ea431cf50fdf8ef779b2b10a6e6b245f427` | **PASS** |

![Ảnh chụp màn hình AWS Console thực tế tại Amazon S3 Tuần 1](tuan_1/results/charts/06_aws_console_s3_evidence.png)

*Hình 2. Ảnh chụp màn hình AWS Console Tuần 1 hiển thị Account ID `2637-1365-0682`, Region `us-east-1` và bucket `cassandra-dynamodb-lab-263713650682-us-east-1-evidence`. Đối chiếu JSON: [week1-live-verification.json](tuan_1/results/week1-live-verification.json) và [week1-s3-cw-evidence.json](tuan_1/results/week1-s3-cw-evidence.json).*

![Cơ cấu 19 tài nguyên CloudFormation và độ trễ 16 phép kiểm chứng API](tuan_1/results/charts/02_cfn_provisioning_and_checks.png)

*Hình 3. Phân nhóm 19 tài nguyên CloudFormation nền tảng và thời gian phản hồi AWS API của 16 phép kiểm chứng (`16/16 PASS`). Nguồn: [cfn_stack_resources.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/cfn_stack_resources.csv) và [live_security_and_network_checks.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/live_security_and_network_checks.csv).*

![Ma trận kiểm toán 6 thẻ Tag và ngân sách hạn mức 8 vCPU / 98 GiB EBS](tuan_1/results/charts/01_quota_and_resource_budget.png)

*Hình 4. Khóa ngân sách hạn mức cụm mục tiêu (`8/8 vCPU = 100%`, `98/100 GiB EBS gp3 = 98%`, `4/9 EC2`). Nguồn: [resource_quota_and_capacity.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/resource_quota_and_capacity.csv) và [tag_compliance_audit.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/tag_compliance_audit.csv).*

- [Trang hồ sơ Tuần 1](tuan_1/README.md) và [Báo cáo 5 chương Tuần 1](tuan_1/docs/FINAL_REPORT.md) trình bày đầy đủ thiết kế kiến trúc, bảo mật và mô hình Quorum.
- [Sáu tệp CSV Tuần 1](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) và [sáu biểu đồ Tuần 1](tuan_1/results/charts/) được kiểm tra mã băm tự động.
- Worklog Tuần 1 ghi nhận **9,5 giờ** cho sinh viên Huỳnh Hồng Thủy (`24110345`) và **9,0 giờ** cho sinh viên Phạm Uyên Thư (`24110348`), tổng cộng **18,5 giờ**.

### Tuần 2: triển khai cụm 3 node Cassandra (`RF=3`), đối sánh DynamoDB, tắt 1 node và teardown

Đợt thực nghiệm ngày **13/12/2026 (`17:08–17:36 UTC+7`)** triển khai stack `cassandra-dynamodb-week2` gồm 3 máy chủ Cassandra `t3.large` (`10.20.10.224` tại `us-east-1a`, `10.20.20.140` tại `us-east-1b`, `10.20.30.32` tại `us-east-1c`), 1 máy Driver `t3.medium` (`10.20.10.8`) và bảng DynamoDB `cassandra-dynamodb-lab-events`. Toàn bộ số liệu dưới đây được **đo trực tiếp từ cụm thực tế trong Tuần 2**, không dùng lại số liệu Tuần 1.

#### 1. Đối sánh Latency & Throughput trên cụm khỏe mạnh (`3/3` nodes `UN`)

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

![Phân phối độ trễ Cassandra vs DynamoDB trên cụm khỏe mạnh 3/3 node](tuan_2/results/charts/01_latency_comparison_healthy.png)

*Hình 5. Phân phối độ trễ (`Mean`, `p95`, `p99`) của ứng dụng event-log (`1 KB` payload) giữa Cassandra (`RF=3`) và DynamoDB. Nguồn: [week2_benchmark_summary.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) và [results_healthy_3_nodes_raw.csv](tuan_2/results/healthy/results_healthy_3_nodes_raw.csv).*

![Thông lượng đơn luồng Cassandra vs DynamoDB](tuan_2/results/charts/02_throughput_comparison.png)

*Hình 6. Thông lượng đơn luồng (`ops/sec`): nâng mức nhất quán ghi Cassandra từ `ONE` (`5,876 ms`) lên `QUORUM` (`8,249 ms`) tăng độ trễ `+40,4%` do chờ xác nhận liên AZ từ `2/3` replica; ở chiều đọc, DynamoDB `STRONG_READ` giữ độ trễ đuôi rất hẹp (`p99 = 6,658 ms` so với `20,141 ms` của Cassandra `CL=QUORUM`).*

#### 2. Benchmark đa luồng `cassandra-stress` (`CL=QUORUM`, `RF=3`, `16` threads)

| Công cụ | Thao tác | Cấu hình thực thi | Throughput (`op/s`) | Mean (`ms`) | Median (`ms`) | p95 (`ms`) | p99 (`ms`) | Max (`ms`) | Lỗi |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cassandra-stress` | WRITE | `n=5000`, `CL=QUORUM`, `dc1=3`, `16 threads` | **1.891** | 5,5 | 4,4 | 11,9 | 15,8 | 51,0 | 0 |
| `cassandra-stress` | READ | `n=5000`, `CL=QUORUM`, `16 threads` | **2.363** | 5,1 | 4,4 | 11,1 | 14,4 | 24,8 | 0 |

![Kết quả cassandra-stress ở CL=QUORUM](tuan_2/results/charts/04_cassandra_stress_quorum.png)

*Hình 7. Thông lượng và phân vị độ trễ của `cassandra-stress` với `16` luồng đồng thời tại `CL=QUORUM`. Nguồn: [week2_cassandra_stress_summary.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv), [stress_write_quorum.log](tuan_2/results/healthy/stress_write_quorum.log) và [stress_read_quorum.log](tuan_2/results/healthy/stress_read_quorum.log).*

![Tệp kết quả thực nghiệm cụm khỏe mạnh Tuần 2 trên Amazon S3](tuan_2/results/screenshots/01_s3_week2_healthy.jpg)

*Hình 8. Ảnh chụp AWS S3 Console tại `week2/healthy/` (`Account 2637-1365-0682`, `December 13, 2026, 17:31:36 UTC+07:00`) chứng minh các tệp raw CSV và log `cassandra-stress` của cụm `3/3` node được đẩy trực tiếp từ máy Driver EC2 lên S3.*

#### 3. Thực nghiệm dừng 1 Node (`2/3` nodes còn hoạt động) — Kiểm chứng định lý CAP

Khi dừng EC2 instance Node 3 (`i-0b2377c1e7be24970`, `10.20.30.32` tại `us-east-1c`), `nodetool status` ghi nhận `2` node `UN` và `1` node `DN`. Kết quả `200` lượt ghi và `200` lượt đọc ở từng mức nhất quán:

| Tổ hợp thao tác | Điều kiện Quorum ($N=3$) | Sẵn sàng `3/3` nodes | Sẵn sàng `2/3` nodes | Mean `2/3` (`ms`) | p95 `2/3` (`ms`) | Trạng thái lỗi khi mất 1 node |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `WRITE CL=ONE` | $W=1 \le 2$ | 100,0% | **100,0%** (200/200) | 2,384 | 3,557 | Không lỗi |
| `READ CL=ONE` | $R=1 \le 2$ | 100,0% | **100,0%** (200/200) | 3,150 | 4,893 | Không lỗi |
| `WRITE CL=QUORUM` | $W=2 \le 2$ | 100,0% | **100,0%** (200/200) | 4,614 | 7,744 | Không lỗi (giữ nhất quán mạnh $2+2>3$) |
| `READ CL=QUORUM` | $R=2 \le 2$ | 100,0% | **100,0%** (200/200) | 4,597 | 6,355 | Không lỗi (giữ nhất quán mạnh $2+2>3$) |
| `WRITE CL=ALL` | $W=3 > 2$ | 100,0% | **0,0%** (0/200) | — | — | `Unavailable` (200/200 thất bại) |
| `READ CL=ALL` | $R=3 > 2$ | 100,0% | **0,0%** (0/200) | — | — | `Unavailable` (200/200 thất bại) |

![Tỷ lệ sẵn sàng 3/3 healthy vs 2/3 degraded khi tắt 1 node](tuan_2/results/charts/03_node_failure_availability_cap.png)

*Hình 9. Đối chiếu tính sẵn sàng giữa cụm `3/3` node và `2/3` node: `CL=QUORUM` vừa đảm bảo nhất quán mạnh ($W+R > 3$) vừa chịu được sự cố mất trọn 1 Availability Zone (`100%` thành công), trong khi `CL=ALL` mất hoàn toàn khả năng phục vụ (`0%`). Nguồn: [week2_consistency_availability_matrix.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv) và [results_degraded_2_nodes_raw.csv](tuan_2/results/degraded/results_degraded_2_nodes_raw.csv).*

![Tệp kết quả kiểm thử tắt 1 node trên Amazon S3](tuan_2/results/screenshots/02_s3_week2_degraded.jpg)

*Hình 10. Ảnh chụp AWS S3 Console tại `week2/degraded/` (`December 13, 2026, 17:33:02 UTC+07:00`) chứng minh dữ liệu đo khi dừng Node 3 được đồng bộ trực tiếp lên kho minh chứng.*

**Phân tích kỹ thuật từ thực nghiệm tắt 1 node & ý nghĩa chọn Consistency Level theo Workload** *(tài liệu chuyên sâu: [CONSISTENCY_AND_WORKLOAD_ANALYSIS.md](tuan_2/docs/CONSISTENCY_AND_WORKLOAD_ANALYSIS.md) · [week2_workload_consistency_guide.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_workload_consistency_guide.csv))*:
- **Cơ chế vì sao `CL = ALL` thất bại 100% chỉ trong `~3,8 ms/op`:** Với `NetworkTopologyStrategy(dc1=3)`, mỗi phân vùng đặt 3 bản sao trên 3 AZ. Khi Node 3 bị dừng và Gossip đánh dấu `DN`, Coordinator thấy `alive_replicas (2) < required (3)` nên **từ chối ngay tại bước tiền kiểm tra (*fail-fast `UnavailableException`*)** mà không chờ hết timeout mạng. Cơ chế *Hinted Handoff* không được tính là `ack` hợp lệ cho mức nhất quán hiện hành, khiến độ sẵn sàng của `CL = ALL` suy giảm theo $p^3$ (kém bền vững hơn cả 1 máy đơn lẻ).
- **Ý nghĩa chọn Consistency Level & hệ CSDL cho từng Workload:**
  1. *IoT Telemetry / Clickstream / Debug Logs (tải ghi cao, ưu tiên AP):* Chọn **Cassandra `CL = ONE`** — đạt độ trễ ghi thấp nhất (`5,876 ms`) và chịu được mất tới **2/3 nodes**, chấp nhận cửa sổ nhất quán cuối cùng ngắn.
  2. *Audit Event-Log / Trạng thái đơn hàng / Session Store (cần nhất quán mạnh + uptime 24/7):* Chọn **Cassandra `CL = QUORUM`** — đánh đổi `+40,4%` độ trễ đơn luồng so với `ONE` để bảo đảm $W + R = 4 > 3$ (không đọc dữ liệu cũ) mà vẫn chịu được sự cố mất trọn **1 AZ** hoặc bảo trì rolling restart (`100%` sẵn sàng).
  3. *Không dùng `CL = ALL` cho luồng ghi trực tuyến 24/7:* Chỉ cân nhắc trong kiểm tra đối soát đặc biệt hoặc mô hình đọc cực nhiều/ghi hiếm (`W=ALL, R=ONE`) khi chấp nhận ngừng ghi lúc bất kỳ node nào bảo trì.
  4. *Microservices tải biến thiên (*spiky*) hoặc cần SLA độ trễ đuôi chặt (`p99 < 10 ms`):* Chọn **Amazon DynamoDB** (`STRONG_READ` đạt `p99 = 6,658 ms` ổn định hơn gấp 3 lần so với `20,141 ms` của Cassandra `t3.large`, không tốn công vận hành JVM GC / `nodetool repair`).

- [Trang hồ sơ Tuần 2](tuan_2/README.md), [Báo cáo thực nghiệm Tuần 2](tuan_2/docs/FINAL_REPORT.md) và [Phân tích chuyên sâu CL & Workload](tuan_2/docs/CONSISTENCY_AND_WORKLOAD_ANALYSIS.md) tổng hợp chi tiết kết quả đo và phân tích kiến trúc của Tuần 2.
- [Sáu bảng CSV Tuần 2](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/) và [bốn biểu đồ PNG](tuan_2/results/charts/) có thể kiểm tra chéo trực tiếp với các tệp raw CSV.
- Worklog Tuần 2 ghi nhận **9,0 giờ** cho sinh viên Huỳnh Hồng Thủy (`24110345`) và **9,0 giờ** cho sinh viên Phạm Uyên Thư (`24110348`), tổng cộng **18,0 giờ**.

### Truy vết hình, bảng và dữ liệu gốc

| Bước đối chiếu | Tuần 1 (Nền tảng & Kiến trúc) | Tuần 2 (Cụm thực nghiệm & Đo đạc) |
| --- | --- | --- |
| Xem dữ liệu raw / kiểm chứng AWS | [week1-live-verification.json](tuan_1/results/week1-live-verification.json) · [week1-s3-cw-evidence.json](tuan_1/results/week1-s3-cw-evidence.json) | [2.700 dòng raw 3/3 nodes](tuan_2/results/healthy/results_healthy_3_nodes_raw.csv) · [1.200 dòng raw 2/3 nodes](tuan_2/results/degraded/results_degraded_2_nodes_raw.csv) · [Log cassandra-stress](tuan_2/results/healthy/stress_write_quorum.log) |
| Xem số liệu tổng hợp CSV | [Sáu CSV báo cáo Tuần 1](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) | [Năm CSV kết quả Tuần 2](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/) |
| Xem biểu đồ và ảnh Console | [Sáu biểu đồ & ảnh S3 Tuần 1](tuan_1/results/charts/) · [Manifest hình](tuan_1/results/charts/week1_chart_manifest.json) | [Bốn biểu đồ thực nghiệm](tuan_2/results/charts/) · [Tám ảnh Console & Learner Lab](tuan_2/results/screenshots/) |
| Kiểm tra toàn vẹn số dòng & SHA-256 | [docs/csv_catalog.csv](docs/csv_catalog.csv) | [docs/csv_catalog.csv](docs/csv_catalog.csv) |
| Đọc báo cáo giải thích đầy đủ | [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) | [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) |

### Chi phí AWS Cost Explorer và xác nhận Teardown cuối phiên (FinOps)

- **Tuần 1 (07/12/2026):** Giữ `0` máy EC2, truy vấn AWS Cost Explorer xác nhận mức chi phí **`0,00 USD`**.
- **Tuần 2 (13/12/2026):** Toàn bộ phiên dựng cụm `3 × t3.large + 1 × t3.medium + 98 GiB gp3 + DynamoDB PAY_PER_REQUEST`, chạy benchmark và xóa sạch stack diễn ra trong **~27 phút (`~0,45 giờ`)**. Ngay sau khi đo xong, stack `cassandra-dynamodb-week2` được xóa hoàn toàn để thu hồi 100% tài nguyên tính phí:

![CloudFormation stack cassandra-dynamodb-week2 đạt DELETE_COMPLETE](tuan_2/results/screenshots/05_cfn_week2_delete_complete.png)

*Hình 11. CloudFormation Console xác nhận stack `cassandra-dynamodb-week2` đạt `DELETE_COMPLETE` (danh sách stack active còn lại xem tại [06_cfn_active_stacks.png](tuan_2/results/screenshots/06_cfn_active_stacks.png)).*

![Bốn máy EC2 của Tuần 2 đã Terminated sau teardown](tuan_2/results/screenshots/03_ec2_terminated_4_instances.jpg)

*Hình 12. EC2 Console xác nhận cả 4 máy ảo (`3 × t3.large` + `1 × t3.medium`) đã `Terminated` và bảng DynamoDB đã xóa về `Tables (0)` ([04_dynamodb_tables_0.png](tuan_2/results/screenshots/04_dynamodb_tables_0.png)).*

![Chi phí thực tế cuối cùng trên AWS Academy Learner Lab sau khi End Lab](tuan_2/results/screenshots/08_learner_lab_final_cost.png)

*Hình 13. Đối soát chi phí cuối cùng trên cổng AWS Academy Learner Lab ngày `14/12/2026` (sau khi hóa đơn đồng bộ đủ 24h và đã bấm `End Lab` — trạng thái `AWS 🔴`): tổng chi phí lũy kế toàn đồ án là **`Used $0.2 of $50`** (còn lại `$49.8 / $50.0`), khớp chính xác tổng mức `$0.02 USD` trên AWS Billing Console trước khi chốt phiên ([07_aws_cost_explorer.jpg](tuan_2/results/screenshots/07_aws_cost_explorer.jpg)) cộng với `~0,136 USD` cước theo giây của ~27 phút chạy cụm `3 × t3.large + 1 × t3.medium + 98 GiB gp3 + DynamoDB` (`0,02 + 0,136 = 0,156 USD` → Vocareum làm tròn 1 chữ số thập phân thành **`$0.2`**). Chi tiết phân rã xem tại [week2_cost_summary.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv).*

### Phân công và thời gian đã xác nhận

| Sinh viên | Phần việc chính | Tuần 1 | Tuần 2 | Tổng |
| --- | --- | ---: | ---: | ---: |
| Huỳnh Hồng Thủy (`24110345`) | CloudFormation IaC (nền tảng 19 tài nguyên & cụm EC2/DynamoDB), VPC 3 AZ, SG, S3/CW, điều phối SSM, dừng node test lỗi và teardown | 9,5 giờ | 9,0 giờ | 18,5 giờ |
| Phạm Uyên Thư (`24110348`) | Lược đồ CQL & `pk`/`sk`, trình benchmark `run_benchmark.py` & `cassandra-stress`, phân tích CAP/FinOps, xuất CSV, dựng biểu đồ và viết báo cáo | 9,0 giờ | 9,0 giờ | 18,0 giờ |
| Cả hai sinh viên | Thiết kế kiến trúc, triển khai & đo đạc trực tiếp trên AWS Learner Lab và hoàn thiện hồ sơ bàn giao | 18,5 giờ | 18,0 giờ | 36,5 giờ |

Số giờ là tổng theo tuần đã được hai thành viên xác nhận; không chia ngược thành giờ từng ngày từ lịch sử commit. Đối chiếu công việc và sản phẩm tại [worklog tổng hợp](docs/WORKLOG.md) và [worklog.csv](worklog.csv).

## Cấu trúc mã nguồn

| Đường dẫn | Vai trò |
| --- | --- |
| [docs/](docs/README.md) | Kiến trúc 3 AZ, mô hình dữ liệu & CAP, hướng dẫn vận hành, đọc mã nguồn, worklog, danh mục CSV và chỉ mục minh chứng |
| [tuan_1/infrastructure/](tuan_1/infrastructure/week1-foundation.yaml) | Template CloudFormation 19 tài nguyên nền tảng, DDL Cassandra `RF=3` (`cassandra-schema.cql`) và cấu hình bảng DynamoDB |
| [tuan_1/scripts/](tuan_1/scripts/) | Bộ PowerShell `deploy.ps1` / `verify.ps1` / `cleanup.ps1`, công cụ thu thập bằng chứng Tuần 1, dựng biểu đồ và kiểm toán repository |
| [tuan_1/docs/](tuan_1/docs/FINAL_REPORT.md) | Báo cáo nền tảng 5 chương Tuần 1, bộ 6 CSV chuẩn hóa, phân công và nhật ký Tuần 1 |
| [tuan_1/results/](tuan_1/results/README.md) | Hai tệp JSON minh chứng trực tiếp từ AWS, tóm tắt triển khai và 6 biểu đồ PNG Tuần 1 |
| [tuan_1/tests/](tuan_1/tests/test_week1_foundation.py) | Bộ kiểm thử đơn vị xác minh ràng buộc quota, bảo mật Security Group/S3, toán học Quorum và chống rò rỉ khóa bí mật |
| [tuan_2/infrastructure/](tuan_2/infrastructure/week2-cluster.yaml) | Template CloudFormation Tuần 2 khởi tạo `3 × t3.large` (Cassandra `4.1.7`, `RF=3`) + `1 × t3.medium` (Driver) + bảng DynamoDB |
| [tuan_2/scripts/](tuan_2/scripts/) | Chương trình đo đạc thực nghiệm `run_benchmark.py` (Cassandra vs DynamoDB) và `generate_week2_artifacts.py` (xuất 5 CSV & 4 PNG) |
| [tuan_2/docs/](tuan_2/docs/FINAL_REPORT.md) | Báo cáo thực nghiệm Tuần 2 viết từ số đo mới và bộ 5 CSV kết quả ([Bao_cao_tuan_2_CSV_24110345_24110348/](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/)) |
| [tuan_2/results/](tuan_2/results/) | Dữ liệu raw từng request (`healthy/`, `degraded/`), log `cassandra-stress`, JSON Cost Explorer, 4 biểu đồ PNG và 8 ảnh minh chứng Console/Learner Lab |
| [.github/workflows/](.github/workflows/verify-repository.yml) | Quy trình GitHub Actions CI tự động kiểm toán toàn bộ kho mã nguồn trên mỗi lượt push/pull request |

### Thứ tự đọc mã nguồn

1. Đọc [week1-foundation.yaml](tuan_1/infrastructure/week1-foundation.yaml) để nắm cách phân bổ 3 subnet vào 3 AZ bằng `!GetAZs`, khóa rule SG-to-SG cho cổng `9042`/`7000–7001`, cấu hình S3 `DenyInsecureTransport` và S3 Gateway Endpoint không tạo IAM mới.
2. Đọc [cassandra-schema.cql](tuan_1/infrastructure/cassandra-schema.cql) và [dynamodb-eventlog-schema.json](tuan_1/infrastructure/dynamodb-eventlog-schema.json) để kiểm tra khóa phân vùng theo ngày, thứ tự clustering giảm dần và chiến lược nén `TimeWindowCompactionStrategy`.
3. Đọc [week2-cluster.yaml](tuan_2/infrastructure/week2-cluster.yaml) để xem quy trình bootstrap tự động Apache Cassandra `4.1.7` với `GossipingPropertyFileSnitch` (`dc=dc1`, `rack=us-east-1a/b/c`), tách máy Driver `t3.medium` và khởi tạo bảng DynamoDB `PAY_PER_REQUEST`.
4. Đọc [run_benchmark.py](tuan_2/scripts/run_benchmark.py) và [generate_week2_artifacts.py](tuan_2/scripts/generate_week2_artifacts.py) để theo dõi cách đo độ trễ từng request trên `ONE`/`QUORUM`/`ALL` và DynamoDB (`ConsistentRead=False/True`), ghi raw CSV và dựng 4 biểu đồ đối sánh.
5. Đọc [repository_audit.py](tuan_1/scripts/repository_audit.py) và [test_week1_foundation.py](tuan_1/tests/test_week1_foundation.py) để xem cơ chế đối soát mã băm `SHA-256` cho toàn bộ 18 tệp CSV, kiểm tra liên kết Markdown và quét bảo mật.

## Cài đặt và kiểm tra

Yêu cầu **Python 3.12 trở lên**. Các lệnh kiểm toán và unit test bên dưới dùng dữ liệu đã lưu trong repository; **không cần thông tin đăng nhập AWS**:

```powershell
git clone https://github.com/UTESnake/AWS_FinalTerm_UTE.git
cd AWS_FinalTerm_UTE
python -m pip install -r tuan_1/requirements.txt
```

Kiểm tra tính nhất quán của `docs/csv_catalog.csv` (18 tệp CSV kèm SHA-256), `worklog.csv`, toàn bộ liên kết Markdown và quét chống rò rỉ khóa bí mật:

```powershell
python tuan_1/scripts/repository_audit.py --check
```

Chạy bộ kiểm thử đơn vị (unit tests) và tái tạo bộ bảng/biểu đồ Tuần 2 từ dữ liệu raw đã lưu:

```powershell
python -m unittest discover -s tuan_1/tests -v
python tuan_2/scripts/generate_week2_artifacts.py
```

Khi có phiên **AWS Academy Learner Lab** đang hoạt động (cấu hình cục bộ ngoài repository), quy trình triển khai cụm Tuần 2, chạy đo đạc qua AWS SSM và thu hồi tài nguyên cuối phiên xem tại [tuan_2/infrastructure/week2-cluster.yaml](tuan_2/infrastructure/week2-cluster.yaml) và [hướng dẫn vận hành](docs/operation.md).

## Kết luận toàn đồ án

Hồ sơ Tuần 1–2 kết nối đầy đủ từ hạ tầng nền tảng CloudFormation 3 AZ, lược đồ dữ liệu theo truy vấn, đến số liệu thực nghiệm trên cụm **Apache Cassandra `3 × t3.large` (`RF = 3`)** đối sánh trực tiếp với **Amazon DynamoDB**:

- Ở trạng thái cụm khỏe mạnh (`3/3` node), **Cassandra `CL = QUORUM`** đạt độ trễ trung bình `8,249 ms` (ghi) và `9,610 ms` (đọc) trên ứng dụng đơn luồng, đồng thời đạt thông lượng **`1.891 op/s` (ghi)** và **`2.363 op/s` (đọc)** với `0` lỗi khi chạy đa luồng `cassandra-stress` (`16` threads). **Amazon DynamoDB** thể hiện ưu thế của dịch vụ quản lý hoàn toàn về độ ổn định độ trễ đuôi ở chiều đọc nhất quán mạnh (`STRONG_READ` `mean 4,749 ms`, `p99 = 6,658 ms`) và không tốn công vận hành cụm.
- Khi chủ động dừng 1 node EC2 (`2/3` node còn sống), thực nghiệm xác nhận chính xác định lý CAP và bất đẳng thức Quorum ($W + R > N$): **`CL = QUORUM`** và **`CL = ONE`** duy trì **100% tính sẵn sàng**, trong khi **`CL = ALL`** giảm về **0% (`Unavailable`)**.
- Toàn bộ tài nguyên tính phí của Tuần 2 đã được **teardown hoàn toàn** (`DELETE_COMPLETE`, `0` EC2, `0` DynamoDB còn lại) ngay sau khi đồng bộ bằng chứng về S3, giữ chi phí tiêu dùng thực tế quanh mức `~0,136 USD`. Tổng thời gian làm việc đã xác nhận của hai thành viên là **36,5 giờ** (Tuần 1: `18,5 giờ`; Tuần 2: `18,0 giờ`).

## Tài liệu chi tiết

- [Hồ sơ và kết quả Tuần 1](tuan_1/README.md) · [Báo cáo nền tảng Tuần 1](tuan_1/docs/FINAL_REPORT.md)
- [Hồ sơ và kết quả Tuần 2](tuan_2/README.md) · [Báo cáo thực nghiệm Tuần 2](tuan_2/docs/FINAL_REPORT.md)
- [Báo cáo tổng hợp toàn đồ án](BAO_CAO.md)
- [Danh mục minh chứng trực tiếp trên GitHub](docs/EVIDENCE_INDEX.md)
- [Kiến trúc hệ thống và thiết kế mạng 3 AZ](docs/architecture.md)
- [Mô hình dữ liệu theo truy vấn và phương pháp thực nghiệm CAP](docs/data-modeling-and-cap.md)
- [Hướng dẫn đọc mã nguồn](docs/source-guide.md)
- [Cài đặt, vận hành và quản lý phiên Learner Lab](docs/operation.md)
- [Nhật ký công việc toàn khóa](docs/WORKLOG.md)
- [Danh mục CSV, số dòng và mã băm SHA-256](docs/csv_catalog.csv)
- [Commit khởi tạo nền tảng Tuần 1 — 207e922](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c) — `feat(aws): add week 1 foundation and architecture`
- [Commit lược đồ Cassandra & DynamoDB — e81b8e8](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344) — `feat(database): add query-driven cassandra and dynamodb schemas`
- [Commit cập nhật tag nhóm & kiểm chứng live AWS — fa6cc2e](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b) — `feat(aws): update week 1 stack for team tags and live verification`
- [Commit bộ kiểm toán & unit test — 779bd04](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/779bd04e700f8cfdf0b6c40a34364111b1185b48) — `test(aws): add repository integrity auditor and week 1 unit tests`
- [Commit hạ tầng cụm Tuần 2 — f8bb00e](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/f8bb00e) — `feat(infra): add Week 2 CloudFormation template for 3-node Cassandra cluster and DynamoDB`
- [Commit benchmark & biểu đồ Tuần 2 — 376a3e5](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/376a3e55ca18eeb0b7393cd11f7192a07f6f05c9) — `feat(benchmark): add Week 2 Cassandra vs DynamoDB benchmark and chart scripts`
- [Commit dữ liệu đo CSV, log, biểu đồ & ảnh Console Tuần 2 — e9c2217](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e9c2217c5476d49f3fe5bdfd958c12363edb581b) — `data(results): add Week 2 experimental CSVs, stress logs, charts, and console screenshots`
- [Commit báo cáo thực nghiệm Tuần 2 — 272b71d](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/272b71dac28eb56ee5834cb9e299f440cdae606c) — `docs(report): add Week 2 experimental report and separate Week 1/Week 2 in README`

Repository công khai: [UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE).
