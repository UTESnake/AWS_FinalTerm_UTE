# Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB

Đồ án thực hành học phần **Điện toán đám mây**: thiết kế và triển khai cụm cơ sở dữ liệu phân tán cột rộng **Apache Cassandra** ba node trải trên ba Availability Zone của Amazon EC2, xây dựng ứng dụng ghi nhật ký sự kiện theo mô hình truy vấn (*Query-Driven Event-Log Application*), thực nghiệm hệ số nhân bản (*Replication Factor* `RF = 3`) cùng các mức nhất quán (`ONE`, `QUORUM`, `ALL`) khi chủ động dừng một node, sau đó đối sánh định lượng với dịch vụ quản lý hoàn toàn **Amazon DynamoDB** về thông lượng, phân phối độ trễ, tính sẵn sàng, chi phí và công sức vận hành.

Đề tài thuộc lĩnh vực **Databases**, đồng thời là **Phase 1** trong lộ trình phát triển chuyên đề quy mô lớn về *Hệ cơ sở dữ liệu phân tán chịu tải ghi cường độ cao* (Phase 2: đa trung tâm dữ liệu trên 2 AWS Regions; Phase 3: tối ưu `nodetool repair`, `compaction` và đối sánh engine C++ ScyllaDB; hướng nghiên cứu: kiểm chứng thực nghiệm định lý **CAP / PACELC**). Hồ sơ Tuần 1–2 gồm nền tảng VPC 3 AZ, SG, S3 Evidence, CloudWatch, CloudFormation IaC, schema CQL/DynamoDB, triển khai cụm thực nghiệm thật `3 × t3.large` + `1 × t3.medium`, đo đạc latency/throughput với `cassandra-stress` (`CL=QUORUM`), test tắt 1 node theo CAP, đối sánh DynamoDB và quy trình teardown cuối phiên.

**Cập nhật ngày 13/12/2026 (Hoàn thành Tuần 2):** Đã triển khai cụm **Apache Cassandra `4.1.7` (`3 × t3.large`, `RF=3`) + `1 × t3.medium` Driver + bảng DynamoDB `cassandra-dynamodb-lab-events`** (`stack cassandra-dynamodb-week2`), đo đạc thực nghiệm **latency, throughput, `cassandra-stress` (`CL=QUORUM`, `1.891` write op/s, `2.363` read op/s)** và **test tắt 1 node (`2/3` nodes còn lại: `CL=ONE`/`QUORUM` giữ `100%` availability, `CL=ALL` giảm về `0%` `Unavailable`)**, đồng bộ bằng chứng lên S3 và **teardown hoàn toàn tài nguyên tính phí** (`0` EC2, `0` DynamoDB còn lại). [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) và [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) trình bày tách biệt kết quả từng giai đoạn.

| Thông tin | Chi tiết |
| --- | --- |
| Học phần | Điện toán đám mây, Cloud Computing – Đợt 2, HK1 năm học 2026–2027 |
| Nhóm đề tài | Databases (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB*) |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) |
| Cụm mục tiêu & Giới hạn | `3 × t3.large` (Cassandra `RF=3`) + `1 × t3.medium` (Driver) = **4 EC2, 8/8 vCPU, 98/100 GiB EBS gp3** |
| Định hướng chuyên đề lớn | Phase 1 (4 tuần) → Phase 2 (Multi-DC `us-east-1`/`us-west-2`) → Phase 3 (Repair/Compaction) · Nghiên cứu CAP |
| Môi trường thực hành | AWS Academy Learner Lab tại vùng `us-east-1` (`Account 263713650682`), dùng `LabRole` & `LabInstanceProfile` có sẵn |

## Phân tách Hồ sơ Báo cáo theo Tuần

| Giai đoạn | Phạm vi trọng tâm | Báo cáo chính | Dữ liệu CSV & Biểu đồ | Hạ tầng IaC |
| --- | --- | --- | --- | --- |
| **Tuần 1 (Đã duyệt)** | Nền tảng VPC 3 AZ, SG, S3 Evidence, CloudWatch, IAM `LabRole`, khóa schema CQL/DynamoDB (`0` EC2) | [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) · [Trang Tuần 1](tuan_1/README.md) | [6 CSV Tuần 1](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) · [6 biểu đồ Tuần 1](tuan_1/results/charts/) | [week1-foundation.yaml](tuan_1/infrastructure/week1-foundation.yaml) |
| **Tuần 2 (Tuần chốt)** | Cụm thật `3×t3.large + 1×t3.medium`, `RF=3`, `CL=ONE/QUORUM/ALL`, `cassandra-stress`, test tắt 1 node, đối sánh DynamoDB & Teardown | [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) · [Trang Tuần 2](tuan_2/README.md) | [5 CSV Tuần 2](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/) · [4 biểu đồ Tuần 2](tuan_2/results/charts/) | [week2-cluster.yaml](tuan_2/infrastructure/week2-cluster.yaml) |

## Kết quả nổi bật Tuần 2 (Số đo thực nghiệm trực tiếp trên AWS)

| Nội dung | Kết quả trọng tâm đã đo đạc trực tiếp | Hồ sơ đối chiếu |
| --- | --- | --- |
| Cụm Cassandra `3+1` & IaC | Stack `cassandra-dynamodb-week2` (`3 × t3.large` Cassandra `4.1.7`, `RF=3`, `dc1=3` trên `us-east-1a/b/c` đều `UN` + `1 × t3.medium` Driver, `8/8` vCPU, `98/100` GiB gp3) | [week2-cluster.yaml](tuan_2/infrastructure/week2-cluster.yaml) · [Inventory CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv) |
| Event-log `3/3` nodes (Write/Read) | `300/300` thành công: `CL=ONE` Write `5.876 ms` / Read `7.095 ms`; `CL=QUORUM` Write `8.249 ms` / Read `9.610 ms`; `CL=ALL` Write `7.750 ms` / Read `8.517 ms` | [Benchmark CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) · [Biểu đồ Latency](tuan_2/results/charts/01_latency_comparison_healthy.png) |
| Đối sánh DynamoDB (`PAY_PER_REQUEST`) | Bảng `cassandra-dynamodb-lab-events`: `PutItem` mean `6.862 ms` (`143.42 ops/s`); `EVENTUAL_READ` `5.993 ms`; `STRONG_READ` `4.749 ms`, `p99=6.658 ms` (`209.99 ops/s`) | [Benchmark CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv) · [Biểu đồ Throughput](tuan_2/results/charts/02_throughput_comparison.png) |
| Benchmark `cassandra-stress` (`CL=QUORUM`) | `n=5.000`, `16` threads: **WRITE `1,891 op/s`** (`mean 5.5 ms`, `p95 11.9 ms`, `0` lỗi) · **READ `2,363 op/s`** (`mean 5.1 ms`, `p95 11.1 ms`, `0` lỗi) | [Stress CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv) · [Biểu đồ Stress](tuan_2/results/charts/04_cassandra_stress_quorum.png) |
| Test tắt 1 Node (`2/3` nodes `UN`) | Dừng Node 3 (`i-0b2377c1e7be24970` → `DN`): `CL=ONE` **100%** (`2.384/3.150 ms`), `CL=QUORUM` **100%** (`4.614/4.597 ms`), `CL=ALL` **0%** (`Unavailable`) | [CAP Matrix CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv) · [Biểu đồ CAP](tuan_2/results/charts/03_node_failure_availability_cap.png) |
| Teardown, Chi phí & Giờ công | Xóa stack `cassandra-dynamodb-week2` (`DELETE_COMPLETE`, `0` EC2, `0` DynamoDB); ước tính `~$0.136 USD` (`~0.45h`); đủ 7 ảnh Console và `18.0` giờ công | [Cost CSV](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv) · [7 ảnh Console](tuan_2/results/screenshots/) |

## Kết quả nổi bật Tuần 1 (Nền tảng đã được duyệt)

| Nội dung | Kết quả trọng tâm đã kiểm chứng trực tiếp | Hồ sơ đối chiếu |
| --- | --- | --- |
| CloudFormation IaC nền tảng | Template **19 tài nguyên** (`cassandra-dynamodb-week1` đạt `UPDATE_COMPLETE` tại `us-east-1`, triển khai idempotent) | [Template YAML](tuan_1/infrastructure/week1-foundation.yaml) · [19 tài nguyên CSV](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/cfn_stack_resources.csv) |
| Mạng VPC 3 AZ & Bảo mật SG | `VPC 10.20.0.0/16`, 3 subnet `/24` (`us-east-1a/b/c`), S3 Gateway Endpoint ($0/giờ); `CQL 9042` & `7000–7001` cô lập nội bộ, **0 rule `0.0.0.0/0`** | [Kiến trúc mạng](docs/architecture.md) · [16 phép kiểm chứng](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/live_security_and_network_checks.csv) |
| S3 Evidence (`SHA-256`) & CloudWatch | Bucket bật `AES256`, `Versioning`, `BPA 4/4`, `HTTPS-only` (**3/3 object khớp SHA-256**); Log Group `/aws/cassandra-dynamodb/cassandra-dynamodb-lab` xác thực E2E | [JSON kiểm chứng S3/CW](tuan_1/results/week1-s3-cw-evidence.json) · [Triển khai thực tế](tuan_1/results/DEPLOYMENT.md) |
| IAM `LabRole`, Tag & Lược đồ DB | Không tạo IAM mới; **12/12 phạm vi** gắn đủ 6 thẻ tag (`Owner=24110345-24110348`); đóng băng schema CQL `RF=3` (`TWCS`) và DynamoDB `pk`/`sk` | [CSV kiểm toán Tag](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/tag_compliance_audit.csv) · [cassandra-schema.cql](tuan_1/infrastructure/cassandra-schema.cql) |
| Chi phí Tuần 1 & Giờ công | Tuần 1 giữ `0` EC2, Cost Explorer xác nhận **`0,00 USD`**; hoàn thiện báo cáo 5 chương, 6 CSV, 6 biểu đồ và **18,5 giờ công** | [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) · [Worklog](docs/WORKLOG.md) |

Ba điểm vào chính để đọc hồ sơ: **[Báo cáo Tuần 2 (Tuần chốt)](tuan_2/docs/FINAL_REPORT.md)** · **[Báo cáo tổng hợp đồ án](BAO_CAO.md)** · **[Danh mục minh chứng](docs/EVIDENCE_INDEX.md)**.

## Điều hướng nhanh

| Nội dung | Tài liệu hoặc dữ liệu đối chiếu |
| --- | --- |
| Tổng hợp toàn đồ án | [Mục tiêu, kiến trúc 3 AZ, kết quả kiểm chứng và lộ trình 4 tuần](BAO_CAO.md) |
| Danh mục minh chứng trực tiếp | [Đầy đủ địa chỉ URL GitHub cho báo cáo, CSV, biểu đồ, IaC và JSON](docs/EVIDENCE_INDEX.md) |
| **Hồ sơ báo cáo Tuần 2** | **[Trang Tuần 2](tuan_2/README.md)** · **[Báo cáo thực nghiệm Tuần 2](tuan_2/docs/FINAL_REPORT.md)** · **[5 CSV Tuần 2](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/)** · **[4 Biểu đồ PNG](tuan_2/results/charts/)** · **[7 Ảnh Console](tuan_2/results/screenshots/)** |
| Hồ sơ báo cáo Tuần 1 | [Trang Tuần 1](tuan_1/README.md) · [Báo cáo học thuật 5 chương (Markdown)](tuan_1/docs/FINAL_REPORT.md) · [Báo cáo tổng hợp (BAO_CAO.md)](BAO_CAO.md) |
| Bộ CSV và Biểu đồ Tuần 1 | [Sáu tệp CSV kiểm chứng & phân tích](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) · [Sáu biểu đồ PNG và manifest](tuan_1/results/charts/) · [Danh mục CSV & SHA-256](docs/csv_catalog.csv) |
| Minh chứng AWS trực tiếp | [Tóm tắt triển khai](tuan_1/results/DEPLOYMENT.md) · [14/14 CLI checks JSON](tuan_1/results/week1-live-verification.json) · [16/16 E2E S3/CW JSON](tuan_1/results/week1-s3-cw-evidence.json) |
| Hạ tầng IaC & Lược đồ DB | [CloudFormation 19 tài nguyên](tuan_1/infrastructure/week1-foundation.yaml) · [Cassandra CQL Schema](tuan_1/infrastructure/cassandra-schema.cql) · [DynamoDB Table Schema](tuan_1/infrastructure/dynamodb-eventlog-schema.json) |
| Kiến trúc và Phương pháp CAP | [Sơ đồ kiến trúc & mạng 3 AZ](docs/architecture.md) · [Mô hình dữ liệu theo truy vấn & toán học Quorum](docs/data-modeling-and-cap.md) |
| Mã nguồn và Vấn đáp | [Hướng dẫn đọc mã nguồn phục vụ vấn đáp](docs/source-guide.md) · [Cấu trúc repository](docs/repository-layout.md) · [Vận hành & quản lý phiên Lab](docs/operation.md) |
| Phân công, Giờ công & AI | [Nhật ký dự án & công bố AI](docs/WORKLOG.md) · [CSV giờ công chuẩn hóa](worklog.csv) · [Phân công Tuần 1](tuan_1/docs/PHAN_CONG.md) · [Nhật ký đầu việc Tuần 1](tuan_1/docs/WORKLOG.md) |
| Kiểm toán & CI tự động | [Công cụ kiểm toán repository](tuan_1/scripts/repository_audit.py) · [Unit tests Tuần 1](tuan_1/tests/test_week1_foundation.py) · [GitHub Actions Workflow](.github/workflows/verify-repository.yml) |

[Kết quả nổi bật](#kết-quả-nổi-bật-tuần-1-và-phạm-vi-đã-kiểm-chứng) · [Phạm vi](#mục-tiêu-và-phạm-vi) · [Kiến trúc và luồng dữ liệu](#kiến-trúc-hệ-thống-và-luồng-xử-lý-dữ-liệu) · [Mô hình dữ liệu và CAP](#mô-hình-dữ-liệu-theo-truy-vấn-và-phương-pháp-thực-nghiệm-cap) · [Kết quả kiểm chứng Tuần 1](#kết-quả-triển-khai-và-kiểm-chứng-thực-tế-tuần-1) · [Truy vết dữ liệu](#truy-vết-hình-bảng-và-dữ-liệu-gốc) · [Mã nguồn](#cấu-trúc-mã-nguồn) · [Cài đặt và kiểm tra](#cài-đặt-và-kiểm-tra) · [Lộ trình](#kế-hoạch-tiếp-theo-tuần-24-và-định-hướng-chuyên-đề-lớn)

Để xem trọn vẹn kết quả Tuần 1, đọc trực tiếp báo cáo học thuật 5 chương trên GitHub, thuyết minh kiến trúc và mở các tệp CSV nguồn ngay bên dưới từng biểu đồ để kiểm tra chéo. Hồ sơ ghi nhận đầy đủ phân công và giờ công theo MSSV `24110345` (Huỳnh Hồng Thủy) và `24110348` (Phạm Uyên Thư).

## Mục tiêu và phạm vi

Đồ án giải quyết bài toán kỹ thuật trung tâm: với cùng một ứng dụng ghi nhật ký sự kiện (*event-log*) cường độ cao và cùng một tập mẫu truy vấn, một cụm **Apache Cassandra 3 node** tự vận hành trên Amazon EC2 đánh đổi hiệu năng, mức độ nhất quán, khả năng chịu lỗi khi mất một node và chi phí vận hành như thế nào so với dịch vụ **Amazon DynamoDB** được AWS quản lý hoàn toàn?

Quy trình thực hiện toàn khóa gồm bốn giai đoạn:

- **Tuần 1 (Nền tảng & Kiến trúc):** Nghiên cứu chuyên sâu các dịch vụ EC2, EBS gp3, VPC, IAM `LabRole`/`LabInstanceProfile`, S3, DynamoDB, CloudWatch và Apache Cassandra; vẽ sơ đồ kiến trúc 3 AZ; đóng băng lược đồ dữ liệu CQL và DynamoDB; dựng nền tảng mạng/lưu trữ/giám sát bằng CloudFormation IaC, áp dụng bộ 6 thẻ tag chuẩn và kiểm chứng trực tiếp trên AWS.
- **Tuần 2 (Cụm lõi & Baseline):** Khởi tạo `3 × t3.large` (cụm Cassandra `RF = 3`) cùng `1 × t3.medium` (máy Driver chạy ứng dụng ghi event-log và `cassandra-stress`), tạo bảng DynamoDB và đo bộ số liệu cơ sở khi đủ `3/3` node khỏe.
- **Tuần 3 (Tích hợp, Bảo mật & Giám sát):** Cài đặt CloudWatch Unified Agent thu thập CPU, RAM, Disk I/O, CPU Credit; thiết lập CloudWatch Dashboard; tự động hóa quản trị không mở SSH qua AWS Systems Manager (SSM) và lưu trữ bằng chứng kèm mã băm `SHA-256` lên S3.
- **Tuần 4 (Thực nghiệm tắt Node, FinOps & Bàn giao):** Chủ động dừng 1 node Cassandra (`2/3` node còn hoạt động), lặp lại tối thiểu 3 lượt đo cho mỗi mức `ONE`, `QUORUM`, `ALL`, đối sánh toàn diện với DynamoDB (`Eventual` vs `Strong Read`), tổng kết chi phí thực tế, thu hồi sạch tài nguyên tính phí và hoàn thiện video demo ≤ 10 phút.

## Kiến trúc hệ thống và luồng xử lý dữ liệu

![Sơ đồ kiến trúc hệ thống](docs/architecture.png)

*Hình 1. Sơ đồ thiết kế kiến trúc đa vùng sẵn sàng tại `us-east-1` (`Account 263713650682`). [Giải thích chi tiết kiến trúc và cổng mạng](docs/architecture.md). Các khối khung nét liền đã được triển khai và kiểm chứng thực tế trong Tuần 1; các khối khung nét đứt là cụm thực nghiệm Tuần 2–4.*

| Bước | Thành phần | Trách nhiệm kỹ thuật và đầu ra kiểm chứng |
| ---: | --- | --- |
| 1 | **AWS CloudFormation** | Khởi tạo lặp lại được toàn bộ 19 tài nguyên mạng, bảo mật, S3 và CloudWatch với bộ 6 thẻ tag chuẩn (`Owner=24110345-24110348`). |
| 2 | **IAM `LabRole` & `LabInstanceProfile`** | Tài nguyên IAM có sẵn của Learner Lab; cấp quyền tạm thời qua IMDSv2 cho cụm EC2 ở Tuần 2 để dùng SSM, S3, CloudWatch và DynamoDB mà không lưu khóa truy cập trên máy. |
| 3 | **VPC 3 AZ & Security Groups** | Phân tách 3 subnet `/24` trên `us-east-1a`, `us-east-1b`, `us-east-1c`; khóa chặt `CQL 9042` (chỉ từ `App SG`) và `Internode 7000–7001` (nội bộ `Cass SG`), chặn mọi kết nối `0.0.0.0/0`. |
| 4 | **Driver & Benchmark (`t3.medium`)** | Sinh luồng bản ghi event-log chuẩn hóa và điều phối `cassandra-stress` / trình đo DynamoDB độc lập hoàn toàn với tài nguyên CPU/RAM/EBS của 3 máy chủ cơ sở dữ liệu. |
| 5 | **Cụm Apache Cassandra (`3 × t3.large`)** | Lưu trữ phân tán theo vòng băm với `NetworkTopologyStrategy` (`RF = 3`, mỗi AZ giữ 1 bản sao); thực thi ghi/đọc theo `ONE`, `QUORUM`, `ALL` ở trạng thái `3/3` và `2/3` node. |
| 6 | **Amazon DynamoDB** | Lưu trữ cùng dòng sự kiện bằng khóa ghép `pk` và `sk`; cung cấp điểm đối chiếu dịch vụ Managed/Serverless với hai chế độ đọc `ConsistentRead=false` và `ConsistentRead=true`. |
| 7 | **S3 Evidence Bucket & CloudWatch** | Nhận tệp kết quả raw CSV/JSON, manifest cấu hình và mã băm `SHA-256` qua **S3 Gateway VPC Endpoint** nội bộ ($0/giờ); tập trung log và metric vận hành về CloudWatch. |

### Một số quyết định thiết kế cốt lõi

- **Chọn Apache Cassandra làm baseline thống nhất:** Đề bài ghi `Cassandra/ScyllaDB` và yêu cầu sản phẩm cụ thể gồm `cassandra-stress`, keyspace `RF = 3` cùng thử nghiệm tắt 1 node theo các mức Consistency Level. Nhóm giữ Apache Cassandra làm hệ quy chiếu cơ sở xuyên suốt Tuần 2–4 để bảo đảm tính nhất quán của biến độc lập; kiến trúc C++ Seastar của ScyllaDB được phân tích đối sánh riêng ở định hướng Phase 3 mà không trộn hai engine trong cùng bộ đo cơ sở.
- **Ba Availability Zone cho ba replica (`RF = 3`):** Mỗi subnet đặt tại một AZ vật lý độc lập (`us-east-1a`, `us-east-1b`, `us-east-1c`), giúp `NetworkTopologyStrategy` đặt mỗi bản sao vào một miền lỗi riêng biệt thay vì dồn chung một phòng máy.
- **Tách riêng máy Driver `t3.medium` trong ngân sách 8 vCPU:** Nếu chạy công cụ phát tải ngay trên một trong ba node Cassandra, tiến trình benchmark sẽ tranh chấp trực tiếp CPU và băng thông đĩa với JVM/CommitLog của node đó, làm sai lệch độ trễ `p99`. Tổ hợp `3 × t3.large (6 vCPU, 90 GiB gp3) + 1 × t3.medium (2 vCPU, 8 GiB gp3)` vừa cô lập hoàn toàn máy phát tải, vừa khớp chính xác trần **8/8 vCPU** và **98/100 GiB EBS**.
- **Public Subnet khóa hoàn toàn Inbound + S3 Gateway Endpoint:** Trong AWS Learner Lab có ngân sách giới hạn, NAT Gateway tiêu tốn phí cố định khoảng $0,045/giờ (khoảng $32,40/tháng). Nhóm dùng subnet có tuyến ra Internet Gateway để EC2 cài đặt gói phần mềm chiều ra, dùng S3 Gateway Endpoint ($0/giờ) cho lưu lượng S3 nội bộ, đồng thời đặt **0 rule mở chiều vào từ `0.0.0.0/0`** trên mọi Security Group và quản trị từ xa qua AWS Systems Manager (SSM).
- **Không đồng nhất sai bản chất Consistency giữa hai hệ thống:** Trong DynamoDB, mọi lệnh ghi `PutItem` luôn chờ đa số replica lưu trữ nội bộ xác nhận bền vững trước khi trả thành công; người dùng không thể hạ mức ghi xuống `W = 1` như `CL = ONE`, cũng không thể tắt 1 storage node vật lý của AWS. Hai hệ thống được so sánh trung thực theo cùng bài toán, cùng kích thước bản ghi và cùng mục tiêu mức dịch vụ (SLO).

### Các cấu hình chính và lý do lựa chọn

| Hạng mục cấu hình | Giá trị hoặc cách tổ chức | Mục đích kỹ thuật |
| --- | --- | --- |
| Cụm Cassandra (Tuần 2) | `3 × t3.large` (2 vCPU, 8 GiB RAM, 30 GiB gp3/node) | Đủ 4 GiB cho JVM Heap và 4 GiB cho OS Page Cache; baseline cố định `3.000 IOPS` trên mỗi ổ `gp3` |
| Máy Driver (Tuần 2) | `1 × t3.medium` (2 vCPU, 4 GiB RAM, 8 GiB gp3) | Phát tải ghi event-log, `cassandra-stress` và SDK DynamoDB độc lập khỏi cụm DB |
| Mạng VPC (Đã dựng Tuần 1) | `10.20.0.0/16` chia 3 subnet `/24` ở `us-east-1a/b/c` | Phân tách 3 miền lỗi AZ cho `RF = 3`; bật DNS hostnames/support cho VPC Endpoint và SSM |
| Cô lập cổng mạng (Đã dựng Tuần 1) | `TCP 9042` (`App SG` → `Cass SG`); `TCP 7000–7001` (`Cass SG` ↔ `Cass SG`) | Chặn tuyệt đối truy cập CQL, Gossip và SSH từ Internet công cộng |
| Kho minh chứng S3 (Đã dựng Tuần 1) | `AES256`, `Versioning`, `BPA 4/4`, `BucketOwnerEnforced`, `HTTPS-only` | Đảm bảo tính toàn vẹn, chống xóa nhầm và chống truyền tải không mã hóa cho dữ liệu thực nghiệm |
| Vòng đời lưu trữ (Đã dựng Tuần 1) | S3 Lifecycle `7 / 30 ngày`; CloudWatch Logs `7 ngày` | Tự động dọn multipart upload dở dang và giới hạn dung lượng log lưu trữ trong môi trường Lab |
| Bộ thẻ quản trị (Đã dựng Tuần 1) | `Name`, `Project`, `Owner`, `Environment`, `Course`, `ManagedBy` | Kiểm soát quyền sở hữu nhóm (`Owner=24110345-24110348`) và truy vết chi phí trên toàn stack |

## Mô hình dữ liệu theo truy vấn và phương pháp thực nghiệm CAP

### Lược đồ Event-Log và ánh xạ tương đương Cassandra CQL ↔ DynamoDB

Ứng dụng mục tiêu phục vụ 4 mẫu truy vấn xác định: **AP1** (ghi nối tiếp sự kiện mới cường độ cao, idempotent), **AP2** (đọc `N` sự kiện mới nhất của một luồng trong ngày hiện hành), **AP3** (truy vấn sự kiện theo đoạn thời gian trong ngày) và **AP4** (tra cứu điểm một sự kiện theo định danh đầy đủ).

| Nhóm trường | Apache Cassandra (`eventlog.events_by_stream_day`) | Amazon DynamoDB (`cassandra-dynamodb-lab-events`) | Vai trò trong truy vấn |
| --- | --- | --- | --- |
| **Khóa phân vùng** | `((tenant_id, stream_id, event_date))` | `pk = "TENANT#<tenant>#STREAM#<stream>#DATE#<YYYY-MM-DD>"` | Phân tán tải đều qua vòng băm và giới hạn kích thước mỗi phân vùng trong khung 1 ngày (*time-bucketing*) |
| **Khóa sắp xếp** | `event_time DESC, event_id DESC` (`timestamp`, `timeuuid`) | `sk = "TS#<ISO8601_UTC_MS>#EVENT#<uuid>"` | Sắp xếp vật lý giảm dần theo thời gian; thực thi AP2/AP3 bằng truy vấn phân vùng mà **cấm dùng `Scan`** |
| **Dữ liệu sự kiện** | `event_type`, `source_host`, `severity`, `payload_bytes`, `payload` | Các thuộc tính cùng tên và cùng kích thước payload chuẩn hóa (`1 KB`) | Bảo đảm kích thước bản ghi đầu vào tương đương tuyệt đối khi đối sánh thông lượng và chi phí |
| **Kiểm chứng & Nén** | `checksum`, `schema_version`; nén `TimeWindowCompactionStrategy` (1 ngày) | `checksum`, `schema_version`; bật mã hóa `SSESpecification` | Xác minh toàn vẹn dữ liệu đọc-sau-ghi và tối ưu I/O nén SSTable cho luồng chuỗi thời gian |

Nguồn định nghĩa lược đồ: [cassandra-schema.cql](tuan_1/infrastructure/cassandra-schema.cql) và [dynamodb-eventlog-schema.json](tuan_1/infrastructure/dynamodb-eventlog-schema.json). Giải thích chi tiết nằm tại [tài liệu mô hình dữ liệu và CAP](docs/data-modeling-and-cap.md).

### Cơ sở toán học Quorum ($W + R > N$) và dự báo chịu lỗi khi tắt Node

Với hệ số nhân bản $N = \text{RF} = 3$, tính nhất quán mạnh giữa lượt ghi ($W$ bản sao xác nhận) và lượt đọc ($R$ bản sao tham gia) đạt được khi $W + R > 3$, bảo đảm tập đọc luôn giao với tập ghi ít nhất 1 nút chứa bản cập nhật mới nhất.

![Mô hình Quorum và chịu lỗi RF=3](tuan_1/results/charts/03_rf3_quorum_fault_tolerance.png)

*Hình 2. Điều kiện giao thoa Quorum ($W + R > 3$) giữa Cassandra và DynamoDB cùng dự báo tính sẵn sàng ghi khi tắt 1 hoặc 2 node. Nguồn: [consistency_quorum_matrix.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/consistency_quorum_matrix.csv).*

Khi dừng 1 node Cassandra ở Tuần 4 (`2/3` bản sao còn sống): `CL = ONE` ($W=1 \le 2$) và `CL = QUORUM` ($W=2 \le 2$) vẫn đủ số replica để chấp nhận ghi (trong đó `QUORUM` giữ nguyên tính nhất quán mạnh $2 + 2 > 3$), còn `CL = ALL` ($W=3 > 2$) lập tức thất bại với `UnavailableException`. Ma trận thực nghiệm Tuần 2–4 sẽ đo tối thiểu **3 lượt lặp độc lập** cho mỗi tổ hợp trạng thái để kiểm chứng giả thuyết này bằng phân vị độ trễ `p50/p95/p99` và tỷ lệ lỗi thực tế.

## Kết quả triển khai và đo đạc thực nghiệm Tuần 2

### Snapshot trực tiếp trên AWS Learner Lab (`Account 263713650682`, `us-east-1`)

Đợt triển khai và đo đạc thực nghiệm ngày **13/12/2026 (`10:08–10:36 UTC` / `17:08–17:36 giờ Việt Nam`)** đã dựng thực tế stack **`cassandra-dynamodb-week2`** gồm `3 × t3.large` (Apache Cassandra `4.1.7`, `RF = 3`, `NetworkTopologyStrategy` `dc1 = 3` trải đều trên `us-east-1a`, `us-east-1b`, `us-east-1c`) + `1 × t3.medium` (Benchmark Driver) + bảng DynamoDB `cassandra-dynamodb-lab-events` (`PAY_PER_REQUEST`), đồng bộ toàn bộ dữ liệu raw lên S3 Evidence Bucket rồi thực hiện **teardown hoàn toàn** cuối phiên.

![Kho minh chứng S3 Tuần 2](tuan_2/results/screenshots/01_s3_week2_healthy.jpg)

*Hình 2a. Ảnh chụp màn hình AWS Management Console tại `s3://cassandra-dynamodb-lab-263713650682-us-east-1-evidence/week2/healthy/` (`Account ID: 2637-1365-0682`, `us-east-1`, `December 13, 2026, 17:31:36 UTC+07:00`) hiển thị trực tiếp các tệp CSV và log `cassandra-stress` được đẩy từ máy Driver EC2. Đối chiếu thư mục lỗi 1 node tại [02_s3_week2_degraded.jpg](tuan_2/results/screenshots/02_s3_week2_degraded.jpg).*

### Phân phối độ trễ (Mean, p95, p99) và Thông lượng trên cụm khỏe mạnh (`3/3` nodes)

![Đối sánh Latency Cassandra vs DynamoDB](tuan_2/results/charts/01_latency_comparison_healthy.png)

*Hình 2b. Phân phối độ trễ (`Mean`, `p95`, `p99`) cho 300 lượt ghi và 300 lượt đọc (payload `1 KB` kèm `SHA-256`) giữa cụm Cassandra `3 × t3.large` (`ONE`, `QUORUM`, `ALL`) và Amazon DynamoDB (`PutItem`, `Eventual Read`, `Strong Read`). Nguồn: [week2_benchmark_summary.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv).*

![Đối sánh Throughput Cassandra vs DynamoDB](tuan_2/results/charts/02_throughput_comparison.png)

*Hình 2c. Thông lượng đơn luồng (`ops/sec`) đo từ máy Driver `t3.medium` độc lập: nâng mức ghi Cassandra từ `ONE` (`5.876 ms`, `166.61 ops/s`) lên `QUORUM` (`8.249 ms`, `119.38 ops/s`) làm tăng độ trễ `+40,4%` để đổi lấy giao thoa đa số replica liên AZ; DynamoDB `STRONG_READ` đạt độ ổn định đuôi vượt trội (`mean 4.749 ms`, `p99 = 6.658 ms`, `209.99 ops/s`).*

### Benchmark tải đồng thời `cassandra-stress` (`CL=QUORUM`, `RF=3`, `16` threads)

![Kết quả cassandra-stress CL=QUORUM](tuan_2/results/charts/04_cassandra_stress_quorum.png)

*Hình 2d. Kết quả `cassandra-stress` (`5.000` partitions, `16` luồng song song, `CL=QUORUM`, `dc1=3`): chiều **WRITE đạt `1.891 op/s`** (`mean 5.5 ms`, `median 4.4 ms`, `p95 11.9 ms`, `p99 15.8 ms`, `0` lỗi) và chiều **READ đạt `2.363 op/s`** (`mean 5.1 ms`, `median 4.4 ms`, `p95 11.1 ms`, `p99 14.4 ms`, `0` lỗi). Nguồn: [week2_cassandra_stress_summary.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cassandra_stress_summary.csv), [stress_write_quorum.log](tuan_2/results/healthy/stress_write_quorum.log), [stress_read_quorum.log](tuan_2/results/healthy/stress_read_quorum.log).*

### Thực nghiệm dừng 1 Node (`2/3` nodes còn lại) — Kiểm chứng định lý CAP & Quorum

![Kiểm chứng CAP khi tắt 1 node](tuan_2/results/charts/03_node_failure_availability_cap.png)

*Hình 2e. Chủ động dừng EC2 Node 3 (`i-0b2377c1e7be24970`, `10.20.30.32` → `DN` trong `nodetool status`): **`CL=ONE`** (`200/200`) và **`CL=QUORUM`** (`200/200`, Write `4.614 ms`, Read `4.597 ms`) duy trì **100% tính sẵn sàng** (trong đó `QUORUM` bảo toàn nhất quán mạnh $W+R = 4 > 3$), còn **`CL=ALL`** sụp đổ về **0% tính sẵn sàng** (`200/200 Unavailable`). Nguồn: [week2_consistency_availability_matrix.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_consistency_availability_matrix.csv).*

### Xác nhận Teardown hoàn toàn tài nguyên và Chi phí cuối phiên

![Xác nhận 4 máy EC2 đã Terminated sau Teardown](tuan_2/results/screenshots/03_ec2_terminated_4_instances.jpg)

*Hình 2f. Xác nhận 4 máy EC2 (`3 × t3.large` + `1 × t3.medium`) chuyển sang `Terminated` sau khi xóa stack `cassandra-dynamodb-week2` ([05_cfn_week2_delete_complete.png](tuan_2/results/screenshots/05_cfn_week2_delete_complete.png)), đồng thời `0` bảng DynamoDB còn lại ([04_dynamodb_tables_0.png](tuan_2/results/screenshots/04_dynamodb_tables_0.png)).*

![AWS Cost Explorer cuối phiên Tuần 2](tuan_2/results/screenshots/07_aws_cost_explorer.jpg)

*Hình 2g. Màn hình AWS Cost Explorer sau khi hoàn tất teardown (`$0.00` tại thời điểm chụp do độ trễ đồng bộ hóa đơn ~24h của AWS; chi phí thực tế theo đơn giá On-Demand cho ~27 phút chạy cụm `3 × t3.large + 1 × t3.medium + 98 GiB gp3 + DynamoDB` chỉ khoảng **`~$0.136 USD`**). Nguồn: [week2_cost_summary.csv](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv) và [aws_cost_explorer.json](tuan_2/results/aws_cost_explorer.json).*

---

## Kết quả triển khai và kiểm chứng thực tế Tuần 1

### Snapshot trực tiếp trên AWS Learner Lab (`Account 263713650682`, `us-east-1`)

Đợt triển khai và kiểm chứng ngày **07/12/2026 (`13:26:07 UTC` / `20:26:07 giờ Việt Nam`)** xác nhận toàn bộ **19/19 tài nguyên CloudFormation** hội tụ ở trạng thái `UPDATE_COMPLETE`, vượt qua **14/14 kiểm tra CLI** (`verify.ps1`) và **16/16 kiểm tra đầu-cuối Boto3** (`collect_week1_evidence.py`).

![Ảnh chụp màn hình AWS Console thực tế tại Amazon S3](tuan_1/results/charts/06_aws_console_s3_evidence.png)

*Hình 3. Ảnh chụp màn hình AWS Management Console thực tế hiển thị Account ID `2637-1365-0682`, Region `us-east-1`, principal `voclabs/user5661052=24110345@student.hcmute.edu...` và bucket `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` (tạo lúc `December 7, 2026, 19:43:51 UTC+07:00`). Đối chiếu JSON: [week1-live-verification.json](tuan_1/results/week1-live-verification.json) và [week1-s3-cw-evidence.json](tuan_1/results/week1-s3-cw-evidence.json).*

### Cơ cấu 19 tài nguyên CloudFormation và kiểm chứng lưu trữ S3 SHA-256

![Cơ cấu 19 tài nguyên CloudFormation và độ trễ 16 phép kiểm chứng API](tuan_1/results/charts/02_cfn_provisioning_and_checks.png)

*Hình 4. Phân nhóm 19 tài nguyên CloudFormation và độ trễ phản hồi AWS API thực tế của 16 phép kiểm chứng (`16/16 PASS`). Nguồn: [cfn_stack_resources.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/cfn_stack_resources.csv) và [live_security_and_network_checks.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/live_security_and_network_checks.csv).*

Ba đối tượng chuẩn của Tuần 1 đã được ghi thực tế lên bucket `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` và đọc ngược về để kiểm tra toàn vẹn hai chiều:

| Khóa đối tượng trên S3 | Kích thước | Mã hóa & Phiên bản | Mã băm `SHA-256` đã xác thực | Kết quả |
| --- | ---: | --- | --- | --- |
| `week1/foundation-manifest.json` | 1.115 byte | `AES256` · Versioned | `42e6ff65949b756249c1f01f7f153496b3d8f89d89cfdd14f37f6c5100647866` | **PASS** |
| `week1/cassandra-schema.cql` | 1.304 byte | `AES256` · Versioned | `bc6d9c1d05aa46ef1cf23be00600e9954d7e14f1b5a74f4449f8b7fe763a69e0` | **PASS** |
| `week1/dynamodb-eventlog-schema.json` | 1.437 byte | `AES256` · Versioned | `52c70f72b4f52ac2862d48f3a8184ea431cf50fdf8ef779b2b10a6e6b245f427` | **PASS** |

### Kiểm toán tuân thủ 6 thẻ Tag và ngân sách hạn mức tài nguyên

![Ma trận kiểm toán 6 thẻ Tag trên 12 phạm vi tài nguyên](tuan_1/results/charts/05_tag_compliance_matrix.png)

*Hình 5. Kết quả đọc trực tiếp 6 thẻ Tag bắt buộc trên Stack và 11 tài nguyên hạ tầng (`12/12 PASS`, `Owner=24110345-24110348`). Nguồn: [tag_compliance_audit.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/tag_compliance_audit.csv).*

![Phân bổ hạn mức 8 vCPU và 98 GiB EBS gp3](tuan_1/results/charts/01_quota_and_resource_budget.png)

*Hình 6. Đối chiếu cấu hình cụm mục tiêu Tuần 2 (`3 × t3.large + 1 × t3.medium`) với trần hạn mức đề tài (`8/8 vCPU = 100%`, `98/100 GiB EBS = 98%`, `4/9 EC2 = 44,4%`). Nguồn: [resource_quota_and_capacity.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/resource_quota_and_capacity.csv).*

### Chi phí AWS Cost Explorer và mô hình FinOps theo phiên Lab

Truy vấn trực tiếp **AWS Cost Explorer API** trên tài khoản `263713650682` ngày `07/12/2026` ghi nhận mức tiêu dùng lũy kế tháng hiện hành bằng **`0,00 USD`** (`0` máy ảo EC2 khởi chạy trong Tuần 1).

![Mô hình chi phí FinOps theo kịch bản vận hành phiên Lab](tuan_1/results/charts/04_session_cost_comparison.png)

*Hình 7. Phân tích cơ cấu chi phí tại `us-east-1` theo thời lượng phiên thực hành và so sánh với ngân sách tín dụng $50 của AWS Learner Lab. Nguồn: [session_cost_projection.csv](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/session_cost_projection.csv).*

Mô hình FinOps chỉ rõ: với lộ trình 16 giờ chạy thực nghiệm trong Tuần 2–4, chính sách **`Terminate` giải phóng cả 98 GiB EBS sau mỗi phiên** giữ tổng chi phí toàn đồ án quanh mức **$6,48** (khoảng 13% quỹ Lab), tiết kiệm khoảng 45% so với chỉ `Stop` máy ảo mà giữ ổ đĩa EBS suốt 3 tuần (**$11,80**), đồng thời ngăn chặn rủi ro để quên cụm chạy liên tục 30 ngày (**$219,50**, vượt hơn 4 lần hạn mức $50 của Learner Lab).

### Phân công, thời gian đã xác nhận và minh bạch sử dụng AI

| Sinh viên | Phần việc chuyên môn chính | Tuần 1 | Tuần 2 | Tổng đã xác nhận |
| --- | --- | ---: | ---: | ---: |
| **Huỳnh Hồng Thủy (`24110345`)** | CloudFormation IaC (Tuần 1 & cụm EC2/DynamoDB Tuần 2), VPC 3 AZ, SG, S3/CW, điều phối SSM, dừng node test lỗi và teardown | **9,5 giờ** | **9,0 giờ** | **18,5 giờ** |
| **Phạm Uyên Thư (`24110348`)** | Lược đồ CQL & `pk`/`sk`, trình benchmark `run_benchmark.py` & `cassandra-stress`, phân tích CAP/FinOps, CSV/biểu đồ và báo cáo | **9,0 giờ** | **9,0 giờ** | **18,0 giờ** |
| **Cả hai sinh viên** | Thiết kế kiến trúc, triển khai & đo đạc trực tiếp trên AWS Learner Lab và hoàn thiện hồ sơ Tuần 1–2 | **18,5 giờ** | **18,0 giờ** | **36,5 giờ** |

Công cụ AI/LLM được sử dụng hỗ trợ sinh khung template IaC/script kiểm toán, dựng biểu đồ Matplotlib từ CSV thực tế và chuẩn hóa trình bày báo cáo Markdown; toàn bộ quyết định kiến trúc, cấu hình hạn mức, triển khai trên AWS Learner Lab và giải trình vấn đáp do hai sinh viên trực tiếp thực hiện. Xem chi tiết tại [worklog có minh chứng](docs/WORKLOG.md).

### Truy vết hình, bảng và dữ liệu gốc

| Bước đối chiếu | Hồ sơ Tuần 1 trong Repository |
| --- | --- |
| Xem kết quả đọc trực tiếp từ AWS | [week1-live-verification.json](tuan_1/results/week1-live-verification.json) · [week1-s3-cw-evidence.json](tuan_1/results/week1-s3-cw-evidence.json) |
| Xem 6 bảng dữ liệu CSV chuẩn | [Bao_cao_tuan_1_CSV_24110345_24110348/](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) |
| Xem nguồn dựng của từng biểu đồ PNG | [week1_chart_manifest.json](tuan_1/results/charts/week1_chart_manifest.json) |
| Kiểm tra toàn vẹn số dòng và mã băm | [docs/csv_catalog.csv](docs/csv_catalog.csv) |
| Đọc báo cáo giải thích đầy đủ 5 chương | [FINAL_REPORT.md](tuan_1/docs/FINAL_REPORT.md) · [BAO_CAO.md](BAO_CAO.md) |

## Cấu trúc mã nguồn

| Đường dẫn | Vai trò |
| --- | --- |
| [docs/](docs/README.md) | Kiến trúc 3 AZ, mô hình dữ liệu & CAP, hướng dẫn vận hành, đọc mã nguồn, worklog, danh mục CSV và chỉ mục minh chứng |
| [tuan_2/infrastructure/](tuan_2/infrastructure/week2-cluster.yaml) | Template CloudFormation Tuần 2 khởi tạo `3 × t3.large` (Cassandra `4.1.7`, `RF=3`) + `1 × t3.medium` (Driver) + bảng DynamoDB |
| [tuan_2/scripts/](tuan_2/scripts/) | Chương trình đo đạc thực nghiệm `run_benchmark.py` (Cassandra vs DynamoDB) và `generate_week2_artifacts.py` (tổng hợp CSV & PNG) |
| [tuan_2/docs/](tuan_2/docs/FINAL_REPORT.md) | Báo cáo thực nghiệm Tuần 2 viết hoàn toàn từ số đo mới và bộ 5 CSV chuẩn hóa ([Bao_cao_tuan_2_CSV_24110345_24110348/](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/)) |
| [tuan_2/results/](tuan_2/results/) | Dữ liệu raw từng request (`healthy/`, `degraded/`), log `cassandra-stress`, JSON Cost Explorer, 4 biểu đồ PNG và 7 ảnh AWS Console |
| [tuan_1/infrastructure/](tuan_1/infrastructure/week1-foundation.yaml) | Template CloudFormation 19 tài nguyên nền tảng, DDL Cassandra `RF=3` (`cassandra-schema.cql`) và cấu hình bảng DynamoDB |
| [tuan_1/scripts/](tuan_1/scripts/) | Bộ PowerShell `deploy.ps1` / `verify.ps1` / `cleanup.ps1` và các công cụ Python thu thập bằng chứng, vẽ biểu đồ, kiểm toán |
| [tuan_1/docs/](tuan_1/docs/FINAL_REPORT.md) | Báo cáo học thuật 5 chương Tuần 1 (Markdown), bộ 6 CSV, phân công, nhật ký và nội dung nộp LMS |
| [tuan_1/results/](tuan_1/results/README.md) | Hai tệp JSON minh chứng trực tiếp từ AWS, tóm tắt triển khai và 6 biểu đồ phân tích PNG kèm manifest |
| [tuan_1/tests/](tuan_1/tests/test_week1_foundation.py) | Bộ kiểm thử hồi quy xác minh ràng buộc quota, bảo mật Security Group/S3, toán học Quorum và không rò rỉ khóa bí mật |
| [.github/workflows/](.github/workflows/verify-repository.yml) | Quy trình GitHub Actions CI tự động kiểm toán toàn bộ kho mã nguồn trên mỗi lượt push/pull request |

### Thứ tự đọc mã nguồn phục vụ bảo vệ vấn đáp

1. Đọc [week1-foundation.yaml](tuan_1/infrastructure/week1-foundation.yaml) để nắm cách rải 3 subnet vào 3 AZ bằng `!GetAZs`, cách khóa rule SG-to-SG cho cổng `9042`/`7000–7001`, cấu hình S3 `DenyInsecureTransport` và S3 Gateway Endpoint không tạo IAM mới.
2. Đọc [cassandra-schema.cql](tuan_1/infrastructure/cassandra-schema.cql) và [dynamodb-eventlog-schema.json](tuan_1/infrastructure/dynamodb-eventlog-schema.json) để giải thích khóa phân vùng ngày tránh wide-partition, thứ tự clustering giảm dần và chiến lược nén `TimeWindowCompactionStrategy`.
3. Đọc [deploy.ps1](tuan_1/scripts/deploy.ps1), [verify.ps1](tuan_1/scripts/verify.ps1) và [cleanup.ps1](tuan_1/scripts/cleanup.ps1) để hiểu quy trình kiểm tra tiền điều kiện `LabRole`, xác thực 14 bất biến hạ tầng và xóa sạch S3 versioned objects trước khi thu hồi stack.
4. Đọc [collect_week1_evidence.py](tuan_1/scripts/collect_week1_evidence.py) và [generate_week1_charts.py](tuan_1/scripts/generate_week1_charts.py) để theo dõi luồng từ kiểm thử AWS API trực tiếp sang 6 bảng CSV và 6 biểu đồ PNG.
5. Đọc [repository_audit.py](tuan_1/scripts/repository_audit.py) và [test_week1_foundation.py](tuan_1/tests/test_week1_foundation.py) để xem các chốt chặn toàn vẹn dữ liệu và bảo mật. Xem thêm [hướng dẫn đọc mã nguồn](docs/source-guide.md).

## Cài đặt và kiểm tra

Yêu cầu **Python 3.12 trở lên**. Các lệnh kiểm toán và unit test bên dưới đọc trực tiếp từ dữ liệu đã lưu trong repository, **không cần thông tin đăng nhập AWS**:

```powershell
git clone https://github.com/UTESnake/AWS_FinalTerm_UTE.git
cd AWS_FinalTerm_UTE
python -m pip install -r tuan_1/requirements.txt
```

Kiểm tra tính nhất quán của `csv_catalog.csv` (SHA-256), `worklog.csv` (≥ 8 giờ/SV), liên kết Markdown, kết quả kiểm chứng JSON và quét chống rò rỉ khóa AWS:

```powershell
python tuan_1/scripts/repository_audit.py --check
```

Chạy bộ kiểm thử đơn vị (unit tests) cho hạ tầng CloudFormation, chính sách bảo mật, mô hình Quorum `RF = 3` và toàn vẹn dữ liệu:

```powershell
python -m unittest discover -s tuan_1/tests -v
```

Khi có phiên **AWS Academy Learner Lab** đang hoạt động (đã cấu hình cục bộ tại `~/.aws/credentials`, ngoài repository), triển khai và kiểm chứng trực tiếp tại `us-east-1`:

```powershell
aws sts get-caller-identity --region us-east-1
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_1\scripts\deploy.ps1 -Region us-east-1 -Owner 24110345-24110348
python tuan_1/scripts/collect_week1_evidence.py
```

Thu hồi hoàn toàn nền tảng Tuần 1 khi kết thúc vòng thực nghiệm (xóa toàn bộ object versions trên S3 rồi xóa stack):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_1\scripts\cleanup.ps1 -Region us-east-1 -ConfirmCleanup
```

## Kế hoạch tiếp theo (Tuần 2–4) và định hướng chuyên đề lớn

| Giai đoạn | Phụ trách chính | Sản phẩm bàn giao và tiêu chí nghiệm thu |
| --- | --- | --- |
| **Tuần 2 — Cụm lõi & Ứng dụng** | Thủy: EC2/EBS/SSM · Thư: App & Schema | Dựng `3 × t3.large` (Cassandra `RF=3`) + `1 × t3.medium` (Driver) gắn `LabInstanceProfile`; tạo bảng DynamoDB; chạy ứng dụng ghi event-log và benchmark cơ sở `3/3` node |
| **Tuần 3 — Giám sát & Tự động hóa** | Thủy: CloudWatch/SSM · Thư: Pipeline đo | Tích hợp CloudWatch Unified Agent & Dashboard; tự động hóa điều khiển cụm qua SSM không mở SSH; đóng gói luồng đẩy raw benchmark + SHA-256 lên S3 |
| **Tuần 4 — Tắt 1 Node, FinOps & Demo** | Cả hai sinh viên | Thực nghiệm dừng 1 node (`2/3` node) đo `ONE`/`QUORUM`/`ALL` (≥ 3 lượt/kịch bản), đối sánh với DynamoDB, báo cáo chi phí cuối kỳ, thu hồi sạch tài nguyên và quay video demo ≤ 10 phút |
| **Phase 2 & Phase 3 (Chuyên đề mở rộng)** | Định hướng NCKH / Đồ án lớn | Mở rộng Multi-Datacenter trên 2 vùng (`us-east-1` & `us-west-2`), tối ưu `nodetool repair`/compaction và đối sánh thực nghiệm với engine C++ ScyllaDB |

## Tài liệu chi tiết

- [Trang hồ sơ và kết quả Tuần 2](tuan_2/README.md) · [Báo cáo thực nghiệm Tuần 2 (Markdown)](tuan_2/docs/FINAL_REPORT.md)
- [Trang hồ sơ và kết quả Tuần 1](tuan_1/README.md) · [Báo cáo học thuật 5 chương Tuần 1 (Markdown)](tuan_1/docs/FINAL_REPORT.md)
- [Báo cáo tổng hợp tiến độ đồ án](BAO_CAO.md)
- [Danh mục minh chứng trực tiếp trên GitHub](docs/EVIDENCE_INDEX.md)
- [Kiến trúc hệ thống và thiết kế mạng 3 AZ](docs/architecture.md)
- [Mô hình dữ liệu theo truy vấn và phương pháp thực nghiệm định lý CAP](docs/data-modeling-and-cap.md)
- [Hướng dẫn đọc mã nguồn phục vụ bảo vệ vấn đáp](docs/source-guide.md)
- [Hướng dẫn cài đặt, vận hành và quản lý phiên Learner Lab](docs/operation.md)
- [Nhật ký công việc, phân công nhóm (36,5 giờ) và công bố AI](worklog.csv)
- [Danh mục CSV, số dòng và mã băm SHA-256](docs/csv_catalog.csv)
- [Commit hạ tầng cụm Tuần 2 — f8bb00e](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/f8bb00e) — `feat(infra): add Week 2 CloudFormation template for 3-node Cassandra cluster and DynamoDB`
- [Commit benchmark & biểu đồ Tuần 2 — 376a3e5](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/376a3e55ca18eeb0b7393cd11f7192a07f6f05c9) — `feat(benchmark): add Week 2 Cassandra vs DynamoDB benchmark and chart scripts`
- [Commit dữ liệu đo CSV, log, biểu đồ & ảnh Console Tuần 2 — e9c2217](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e9c2217c5476d49f3fe5bdfd958c12363edb581b) — `data(results): add Week 2 experimental CSVs, stress logs, charts, and console screenshots`
- [Commit báo cáo thực nghiệm Tuần 2 — 272b71d](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/272b71dac28eb56ee5834cb9e299f440cdae606c) — `docs(report): add Week 2 experimental report and separate Week 1/Week 2 in README`
- [Commit khởi tạo nền tảng Tuần 1 — 207e922](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c) — `feat(aws): add week 1 foundation and architecture`
- [Commit lược đồ Cassandra & DynamoDB — e81b8e8](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344) — `feat(database): add query-driven cassandra and dynamodb schemas`
- [Commit cập nhật tag nhóm & kiểm chứng live AWS — fa6cc2e](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b) — `feat(aws): update week 1 stack for team tags and live verification`
- [Commit bộ kiểm toán & unit test — 779bd04](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/779bd04e700f8cfdf0b6c40a34364111b1185b48) — `test(aws): add repository integrity auditor and week 1 unit tests`
- [Commit hoàn thiện hồ sơ & danh mục minh chứng — 8eab823](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27) — `docs: rewrite readme, week 1 report, and team evidence catalog`

Repository công khai: [UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE).
