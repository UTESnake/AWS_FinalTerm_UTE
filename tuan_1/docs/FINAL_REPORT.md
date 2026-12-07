# Báo cáo tiến độ Tuần 1

## TÓM TẮT

Báo cáo trình bày kết quả nghiên cứu, thiết kế kiến trúc và triển khai hạ tầng nền tảng Tuần 1 của đề tài **Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB** (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB — Group: Databases*). Đề tài hướng tới phân tích định lượng cơ sở dữ liệu phân tán cột rộng thông qua hệ số nhân bản (*Replication Factor* `RF = 3`), mức nhất quán có thể tinh chỉnh (*Consistency Level* `ONE`, `QUORUM`, `ALL`) và thiết kế mô hình dữ liệu theo truy vấn (*Query-Driven Data Modeling*) cho bài toán ghi nhật ký sự kiện tốc độ cao (*event-log write workload*), đối chiếu trực tiếp với dịch vụ quản lý hoàn toàn Amazon DynamoDB.

Trong Tuần 1, nhóm đã triển khai thực tế stack CloudFormation `cassandra-dynamodb-week1` tại vùng `us-east-1` trên tài khoản AWS Academy Learner Lab `263713650682`. Toàn bộ **19/19 tài nguyên hạ tầng** đạt trạng thái `UPDATE_COMPLETE`, gồm mạng `VPC 10.20.0.0/16`, ba subnet `/24` phân bổ trên ba vùng sẵn sàng độc lập (`us-east-1a`, `us-east-1b`, `us-east-1c`), Internet Gateway, bảng định tuyến, hai Security Group cô lập chặt cổng `CQL 9042` và `Internode 7000–7001` (không mở bất kỳ cổng `0.0.0.0/0` nào), S3 Gateway VPC Endpoint ($0/giờ), S3 Evidence Bucket (`AES256`, `Versioning`, `Block Public Access 4/4`, `HTTPS-only`) và CloudWatch Log Group (lưu giữ 7 ngày). Bộ kiểm chứng tự động ghi nhận **16/16 phép kiểm tra trực tiếp đạt PASS**, bao gồm kiểm thử đầu-cuối tải 3 đối tượng minh chứng (`3.856 byte`) lên S3 đối chiếu khớp mã băm `SHA-256`, ghi/đọc sự kiện nhật ký trên CloudWatch Logs và xác nhận chi phí thực tế qua AWS Cost Explorer ở mức **0,00 USD** (0 máy ảo EC2 khởi chạy trong Tuần 1).

Theo phân công nhóm đã thống nhất xác nhận, sinh viên **Huỳnh Hồng Thủy (`24110345`)** phụ trách hạ tầng CloudFormation IaC, thiết kế mạng VPC 3 AZ, bảo mật S3/Security Group, kiểm tra `LabRole`/`LabInstanceProfile` và bộ script tự động hóa (`9,5 giờ`); sinh viên **Phạm Uyên Thư (`24110348`)** phụ trách nghiên cứu kiến trúc Cassandra/ScyllaDB/DynamoDB, thiết kế lược đồ dữ liệu CQL và khóa `pk`/`sk`, xây dựng mô hình toán học Quorum CAP, phân tích chi phí FinOps, xuất 6 bảng CSV và 6 biểu đồ (`9,0 giờ`). Tổng thời gian làm việc của nhóm trong Tuần 1 đạt **18,5 giờ**.

## LỜI MỞ ĐẦU

Đề tài thuộc nhóm **Databases** của học phần **Điện toán đám mây (Cloud Computing — Đợt 2, HK1 năm học 2026–2027)** do **ThS. Huỳnh Xuân Phụng** hướng dẫn tại Trường Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (HCM-UTE). Hệ thống được thiết kế và triển khai trực tiếp trên môi trường **AWS Academy Learner Lab** tại vùng `us-east-1`, tuân thủ nghiêm ngặt các giới hạn tài nguyên của đề tài: tổng năng lực tính toán đồng thời không vượt quá `8 vCPU`, dung lượng lưu trữ khối EBS không vượt quá `100 GiB`, sử dụng duy nhất `LabRole` và `LabInstanceProfile` có sẵn (không tạo IAM user hoặc role mới), gắn thẻ quản trị `Project`/`Owner` trên mọi tài nguyên và tắt/thu hồi tài nguyên tính phí sau mỗi phiên làm việc.

Mã nguồn, template hạ tầng, dữ liệu kiểm chứng CSV/JSON và báo cáo được quản lý công khai tại kho GitHub: [https://github.com/UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE). Hồ sơ chuyên biệt của tuần đầu nằm tại: [Hồ sơ Tuần 1](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1).

Báo cáo tuân thủ nguyên tắc trung thực thực nghiệm: phân tách tường minh giữa **tài nguyên nền tảng đã triển khai và đo đạc thực tế trên AWS trong Tuần 1** (19 tài nguyên CloudFormation, 16 phép kiểm chứng API, 3 đối tượng S3 SHA-256, luồng log CloudWatch, 12 phạm vi thẻ tag) với **mô hình định lượng thiết kế cho cụm thực nghiệm Tuần 2–4** (ngân sách 4 máy EC2, mô hình Quorum `RF = 3` và kịch bản chi phí phiên Lab). Báo cáo không trình bày bất kỳ số liệu giả lập nào như kết quả đo benchmark của cụm Cassandra khi các máy EC2 chưa được khởi tạo ở Tuần 1.

Bố cục báo cáo gồm năm chương. Chương 1 trình bày tổng quan đề tài, kiến trúc mục tiêu và định hướng chuyên đề lớn (Phase 1–3); Chương 2 ghi nhận tiến độ, phân công hai thành viên và công bố minh bạch việc sử dụng công cụ AI; Chương 3 phân tích chuyên sâu dịch vụ AWS, kiến trúc Cassandra/DynamoDB và thiết kế mô hình dữ liệu theo truy vấn; Chương 4 trình bày kết quả kiểm chứng trực tiếp trên tài khoản AWS `263713650682` qua 6 bảng CSV và 6 biểu đồ; Chương 5 phân tích quản trị chi phí FinOps, quy trình cuối phiên và lộ trình Tuần 2–4.

## Chương 1 Tổng quan đề tài, định hướng chuyên đề lớn và yêu cầu học phần

### 1.1 Bối cảnh, mục tiêu và phạm vi

Các hệ thống ghi nhận sự kiện thời gian thực (*event-log ingestion*, nhật ký kiểm toán, luồng hành vi người dùng và cảm biến IoT) đặt ra yêu cầu thông lượng ghi liên tục rất cao, độ trễ đuôi thấp và khả năng tiếp tục phục vụ ngay cả khi một nút phần cứng hoặc một vùng sẵn sàng gặp sự cố. Trong nhóm cơ sở dữ liệu NoSQL phân tán, kỹ sư hệ thống thường đứng trước hai hướng tiếp cận tiêu biểu trên đám mây:

- **Tự triển khai cụm cơ sở dữ liệu cột rộng mã nguồn mở trên hạ tầng IaaS (Apache Cassandra / ScyllaDB trên Amazon EC2 + EBS):** Cho phép kiểm soát hoàn toàn cấu hình JVM/OS, thuật toán nén SSTable (*Compaction*), cấu trúc vòng băm (*Token Ring*) và tinh chỉnh linh hoạt mức độ nhất quán (*Tunable Consistency*: `ONE`, `QUORUM`, `ALL`) trên từng thao tác đọc/ghi, đổi lại chi phí công sức vận hành cụm, sửa lỗi đồng bộ (*nodetool repair*) và quản lý dung lượng đĩa.
- **Sử dụng dịch vụ NoSQL được quản lý hoàn toàn (Amazon DynamoDB):** AWS chịu trách nhiệm phân vùng tự động, nhân bản dữ liệu bền vững qua nhiều Availability Zone bằng giao thức đồng thuận nội bộ, cung cấp hai chế độ đọc (*Eventually Consistent Read* và *Strongly Consistent Read*) cùng mô hình tính phí theo yêu cầu hoặc theo công suất cấp phát mà không cần quản trị máy chủ.

Mục tiêu xuyên suốt 4 tuần của đồ án (tương ứng **Phase 1** của hướng chuyên đề lớn):

1. Xây dựng cụm **Apache Cassandra 3 node** trên 3 máy ảo `t3.large` đặt tại 3 Availability Zone độc lập của vùng `us-east-1`, kết hợp 1 máy ảo `t3.medium` đóng vai trò trình ghi sự kiện (*event-log writer*) và máy chạy tải chuẩn (`cassandra-stress` / trình đo DynamoDB), giữ tổng tài nguyên đúng bằng **8 vCPU** và **98 GiB EBS gp3**.
2. Thiết kế mô hình dữ liệu theo truy vấn (*Query-Driven Data Modeling*) đồng nhất ngữ nghĩa giữa keyspace Cassandra (`NetworkTopologyStrategy`, `RF = 3`) và bảng Amazon DynamoDB (`pk` + `sk`).
3. Thực hiện thí nghiệm chịu lỗi có kiểm soát: dừng 1 node Cassandra (`2/3` node còn hoạt động) để đo đạc sự thay đổi về tính sẵn sàng, thông lượng (`ops/s`), phân phối độ trễ (`p50`, `p95`, `p99`) và tỷ lệ lỗi giữa `ONE`, `QUORUM` và `ALL`, từ đó kiểm chứng định lý **CAP / PACELC** bằng số liệu thực tế trên AWS.
4. Đối sánh toàn diện giữa cụm Cassandra tự quản lý trên EC2 và Amazon DynamoDB về hiệu năng, mô hình nhất quán, chi phí thực tế theo phiên và độ phức tạp vận hành.

### 1.2 Đối chiếu yêu cầu học phần và kết quả triển khai Tuần 1

Bảng 1.1. Đối chiếu yêu cầu đề bài và sản phẩm thực tế đã hoàn thành trong Tuần 1

| Hạng mục yêu cầu Tuần 1 | Cấu hình hoặc kết quả đã kiểm chứng | Nguồn đối chiếu trong Repository |
| --- | --- | --- |
| Nghiên cứu dịch vụ cốt lõi | Phân tích vai trò, giới hạn và đánh đổi của EC2, EBS gp3, VPC, IAM `LabRole`, S3, DynamoDB, CloudWatch và Cassandra `RF=3` | Chương 3 báo cáo này; `docs/data-modeling-and-cap.md` |
| Thiết kế kiến trúc & vẽ sơ đồ | Kiến trúc 3 AZ tách riêng cụm lưu trữ (`3 × t3.large`) và máy tạo tải (`1 × t3.medium`), sơ đồ PNG/SVG và Mermaid | `docs/architecture.png`, `docs/architecture.svg`, `docs/architecture.md` |
| Dựng nền tảng mạng & lưu trữ | CloudFormation stack `cassandra-dynamodb-week1` tạo 19/19 tài nguyên `UPDATE_COMPLETE` tại `us-east-1` (`Account 263713650682`) | `tuan_1/infrastructure/week1-foundation.yaml`, `cfn_stack_resources.csv` |
| Tuân thủ IAM Learner Lab | Tuyệt đối không tạo IAM user/role mới; kiểm chứng trực tiếp `LabRole` gắn trong `LabInstanceProfile` | `tuan_1/scripts/deploy.ps1`, `tuan_1/scripts/verify.ps1` |
| Áp dụng bộ thẻ Tag chuẩn | 12/12 phạm vi tài nguyên mang đủ thẻ `Project=cassandra-dynamodb-lab`, `Owner=24110345-24110348`, `Environment`, `Course`, `ManagedBy`, `Name` | `tag_compliance_audit.csv`, Hình 4.4 |
| Tuân thủ trần quota & chi phí | Kế hoạch Tuần 2 khóa ở `4 EC2`, `8/8 vCPU`, `98/100 GiB EBS`; Tuần 1 giữ `0 EC2`, Cost Explorer xác nhận `0,00 USD` | `resource_quota_and_capacity.csv`, `week1-s3-cw-evidence.json` |
| Nhật ký nhóm & minh bạch AI | Hai thành viên ghi nhận tổng cộng `18,5 giờ` (`9,5h + 9,0h ≥ 8h/SV`); công bố rõ phạm vi sử dụng AI/LLM | `worklog.csv`, `tuan_1/docs/WORKLOG.md`, Mục 2.3 |

### 1.3 Kiến trúc tổng thể

![Sơ đồ kiến trúc hệ thống](../../docs/architecture.png)

Hình 1.1. Kiến trúc hệ thống đối sánh cụm Apache Cassandra 3 node trên EC2 với Amazon DynamoDB tại `us-east-1`

Sơ đồ Hình 1.1 phân định rõ hai ranh giới kỹ thuật: các khối **khung nét liền** là hạ tầng nền tảng đã được CloudFormation khởi tạo và kiểm chứng hoạt động trong Tuần 1 (`VPC 10.20.0.0/16`, 3 Subnet trên 3 AZ, Internet Gateway, Route Table, `CassandraSecurityGroup`, `ApplicationSecurityGroup`, S3 Gateway Endpoint, S3 Evidence Bucket và CloudWatch Log Group); các khối **khung nét đứt** là cụm 3 node Cassandra `t3.large`, máy Driver `t3.medium` và bảng `Amazon DynamoDB` đã được khóa thông số thiết kế và lược đồ để khởi tạo trong Tuần 2.

Bảng 1.2. Đối chiếu từng luồng trong sơ đồ kiến trúc với bằng chứng thực tế Tuần 1

| Luồng trong Hình 1.1 | Trách nhiệm kỹ thuật | Bằng chứng đã kiểm chứng và ranh giới Tuần 1 |
| --- | --- | --- |
| Sinh viên CLI → CloudFormation → VPC/S3/CW | Khởi tạo hạ tầng tự động bằng mã (IaC) và gắn thẻ quản trị nhóm | Stack `cassandra-dynamodb-week1` đạt `UPDATE_COMPLETE` với 19/19 tài nguyên (`cfn_stack_resources.csv`) |
| IAM `LabRole` / `LabInstanceProfile` → Cụm EC2 | Cấp quyền tạm thời cho EC2 truy cập SSM, S3, CloudWatch và DynamoDB không cần lưu khóa cứng | Đã xác minh ARN `arn:aws:iam::263713650682:role/LabRole` nằm trong `LabInstanceProfile` (`CHK-13`) |
| Driver (`App SG`) → Cụm Cassandra (`Cass SG`) | Kết nối truy vấn dữ liệu qua cổng `CQL TCP 9042` và giao tiếp liên node `TCP 7000–7001` | Security Group `sg-016c740b1b99c1cf3` đã cấu hình rule SG-to-SG; chặn hoàn toàn `0.0.0.0/0` (`CHK-06..08`) |
| VPC Route Table → S3 Gateway Endpoint → S3 Bucket | Lưu trữ raw benchmark, manifest cấu hình và mã băm SHA-256 qua mạng nội bộ AWS | `vpce-0539a85af3fbccb7a` ở trạng thái `available`; đã tải và đối chiếu SHA-256 cho 3 đối tượng (`3.856 byte`, `CHK-14`) |
| Hệ thống → CloudWatch Log Group | Tập trung nhật ký kiểm chứng và log vận hành với vòng đời tự xóa 7 ngày | Log Group `/aws/cassandra-dynamodb/cassandra-dynamodb-lab` đã nhận và đọc lại thành công sự kiện kiểm chứng (`CHK-15`) |

### 1.4 Định hướng phát triển lên chuyên đề quy mô lớn (Phase 1 → Phase 3)

Theo đề cương môn học, kết quả của 4 tuần học phần đóng vai trò **Phase 1** (phiên bản hoạt động hoàn chỉnh kèm báo cáo, mã IaC tái sử dụng được và bộ bằng chứng đo đạc trên AWS Learner Lab). Toàn bộ cấu trúc tham số hóa trong `week1-foundation.yaml` và lược đồ dữ liệu được thiết kế sẵn để kế thừa trực tiếp cho các giai đoạn nghiên cứu tiếp theo:

- **Phase 2 — Triển khai đa trung tâm dữ liệu (Multi-Datacenter trên 2 AWS Regions `us-east-1` và `us-west-2`):** Mở rộng cấu hình `NetworkTopologyStrategy` thành `{'us-east': 3, 'us-west': 3}`, đo độ trễ đồng bộ liên vùng qua VPC Peering, đánh giá `LOCAL_QUORUM` so với `EACH_QUORUM` và đối sánh với **Amazon DynamoDB Global Tables**.
- **Phase 3 — Tối ưu hóa vận hành chuyên sâu (Operational Optimization):** Thực nghiệm chu kỳ `nodetool repair` (anti-entropy), so sánh chiến lược nén `TimeWindowCompactionStrategy` với `LeveledCompactionStrategy` dưới tải ghi kèm TTL/tombstone, tinh chỉnh bộ thu gom rác JVM (G1GC/ZGC) hoặc đối sánh thực nghiệm cùng phần cứng với kiến trúc C++ Seastar của **ScyllaDB**.
- **Trục nghiên cứu khoa học xuyên suốt:** Kiểm chứng thực nghiệm định lý **CAP** và mô hình mở rộng **PACELC** trong hệ quản trị cơ sở dữ liệu phân tán chịu tải ghi cường độ cao.

## Chương 2 Báo cáo tiến độ, phân công nhóm và công bố sử dụng AI Tuần 1

### 2.1 Mục tiêu và phân công thực hiện

Nhóm gồm hai sinh viên phối hợp thực hiện đề tài theo hai mảng chuyên môn bổ trợ chặt chẽ: mảng **Hạ tầng đám mây – Mạng – Bảo mật – Tự động hóa IaC** và mảng **Kiến trúc cơ sở dữ liệu phân tán – Mô hình hóa dữ liệu – Phương pháp thực nghiệm & Phân tích định lượng**.

Bảng 2.1. Phân công công việc và thời lượng thực hiện Tuần 1 do nhóm xác nhận

| Thành viên | Phần việc chuyên môn phụ trách chính | Phần phối hợp chung | Giờ công Tuần 1 |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy**<br/>MSSV: `24110345` | Thiết kế mạng VPC 3 AZ, Security Groups, S3 Bucket Policy, S3 Gateway Endpoint, CloudWatch Log Group; viết template CloudFormation 19 tài nguyên; kiểm tra `LabRole`/`LabInstanceProfile`; xây dựng `deploy.ps1`, `verify.ps1`, `cleanup.ps1` và vận hành phiên AWS Learner Lab. | Thiết kế kiến trúc tổng thể, khóa hạn mức quota `8 vCPU / 98 GiB EBS`, kiểm chứng trực tiếp trên AWS và rà soát báo cáo. | **9,5 giờ** |
| **Phạm Uyên Thư**<br/>MSSV: `24110348` | Nghiên cứu chuyên sâu Apache Cassandra (`RF=3`, `ONE`/`QUORUM`/`ALL`), ScyllaDB và DynamoDB; thiết kế mô hình dữ liệu theo truy vấn (`cassandra-schema.cql`, `dynamodb-eventlog-schema.json`); lập câu hỏi nghiên cứu CAP, phân tích FinOps, xuất 6 bảng CSV, dựng 6 biểu đồ và biên soạn báo cáo. | Thiết kế kiến trúc tổng thể, xác lập ma trận thử nghiệm tắt 1 node, đối chiếu toàn vẹn mã băm SHA-256 và hoàn thiện hồ sơ nộp. | **9,0 giờ** |
| **Tổng cộng nhóm** | Hoàn thành 100% mục tiêu nền tảng, tài liệu kiến trúc, IaC, kiểm chứng live và báo cáo Tuần 1 | Đạt yêu cầu `≥ 8,0 giờ/sinh viên/tuần` | **18,5 giờ** |

Chi tiết 7 đầu việc từ `W1-01` đến `W1-07` và đường dẫn đối chiếu từng sản phẩm được lưu tại `tuan_1/docs/WORKLOG.md` và `worklog.csv`.

### 2.2 Nguồn số liệu và sáu bảng dữ liệu chuẩn của Tuần 1

Để đảm bảo mọi nhận định trong báo cáo đều có thể kiểm tra chéo và tái tạo tự động, toàn bộ số liệu cấu hình hạ tầng, kết quả kiểm chứng trực tiếp và mô hình phân tích của Tuần 1 được chuẩn hóa thành 6 tệp CSV lưu trong thư mục `tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/` và đăng ký mã băm `SHA-256` tại `docs/csv_catalog.csv`.

Bảng 2.2. Danh mục 6 bộ dữ liệu CSV phục vụ kiểm chứng và phân tích Tuần 1

| Tệp dữ liệu CSV | Quy mô | Nội dung và nguồn hình thành |
| --- | --- | --- |
| `cfn_stack_resources.csv` | 19 dòng × 8 cột | Toàn bộ 19 tài nguyên thực tế của stack `cassandra-dynamodb-week1` đọc từ API `list-stack-resources` và `describe-stack-events` tại `us-east-1` |
| `live_security_and_network_checks.csv` | 16 dòng × 8 cột | Kết quả 16 phép kiểm chứng trực tiếp (STS, CloudFormation, VPC, 3 AZ, Route, SG, S3 SHA-256, CloudWatch Logs, IAM, Cost/Quota) kèm độ trễ phản hồi API (ms) |
| `tag_compliance_audit.csv` | 12 dòng × 10 cột | Kết quả đọc trực tiếp 6 thẻ tag (`Name`, `Project`, `Owner`, `Environment`, `Course`, `ManagedBy`) trên Stack và 11 tài nguyên hỗ trợ gắn thẻ |
| `resource_quota_and_capacity.csv` | 6 dòng × 13 cột | Cấu hình chi tiết từng thành phần dự kiến cho Tuần 2 (`3 × t3.large` + `1 × t3.medium`) đối chiếu trần hạn mức đề tài (`8 vCPU`, `100 GiB EBS`, `9 EC2`) |
| `consistency_quorum_matrix.csv` | 10 dòng × 10 cột | Mô hình toán học Quorum ($W, R, N=3$) của Cassandra ở trạng thái `3/3`, `2/3`, `1/3` node và DynamoDB `Eventual`/`Strong Read` |
| `session_cost_projection.csv` | 7 dòng × 10 cột | Mô hình chi phí FinOps theo biểu giá On-Demand vùng `us-east-1`, so sánh chính sách `Terminate` xóa EBS, `Stop` giữ EBS và rủi ro chạy 24/7 |

### 2.3 Công bố minh bạch việc sử dụng AI (LLM Disclosure)

Thực hiện đúng quy định học phần về sử dụng công cụ AI/LLM (ChatGPT, Claude, Gemini, Copilot):

1. **Các hạng mục có sự hỗ trợ của AI:**
   - Gợi ý cấu trúc chuẩn hóa cho template CloudFormation YAML và script kiểm chứng tự động bằng PowerShell / Python Boto3.
   - Sinh mã dựng biểu đồ trực quan hóa Matplotlib từ các bảng CSV đã thu thập và hỗ trợ trình bày báo cáo học thuật trên GitHub Markdown.
   - Rà soát lỗi chính tả, kiểm tra tính toàn vẹn của liên kết Markdown nội bộ và cấu trúc trình bày học thuật.
2. **Các hạng mục do sinh viên trực tiếp thiết kế, thực thi trên AWS và chịu trách nhiệm giải trình vấn đáp:**
   - Khởi tạo, cấu hình phiên làm việc thực tế trên AWS Academy Learner Lab (`Account 263713650682`, vùng `us-east-1`), chạy lệnh triển khai stack `cassandra-dynamodb-week1` và thu thập bằng chứng trực tiếp từ tài khoản AWS của nhóm.
   - Quyết định kiến trúc mạng 3 Availability Zone sử dụng Public Subnet khóa hoàn toàn chiều vào (`0` public inbound rules) kết hợp **S3 Gateway Endpoint** để vừa bảo đảm cô lập an ninh, vừa tiết kiệm hoàn toàn chi phí NAT Gateway.
   - Tính toán phân bổ ngân sách phần cứng `3 × t3.large + 1 × t3.medium = 8 vCPU, 98 GiB EBS gp3` để tách biệt tài nguyên máy phát tải khỏi cụm cơ sở dữ liệu mà không vượt trần `8 vCPU` của đề tài.
   - Thiết kế khóa phân vùng ghép theo ngày `((tenant_id, stream_id, event_date))` và chiến lược nén `TimeWindowCompactionStrategy` cho Cassandra đối ứng với khóa `pk`/`sk` trên DynamoDB; cả hai thành viên đều hiểu rõ từng thông số để trình bày tại buổi bảo vệ vấn đáp.

## Chương 3 Nghiên cứu dịch vụ AWS, cơ sở dữ liệu phân tán và thiết kế mô hình dữ liệu

### 3.1 Phân tích các dịch vụ nền tảng AWS trong phạm vi đề tài

Bảng 3.1. Vai trò kỹ thuật và quyết định cấu hình của các dịch vụ AWS sử dụng trong đồ án

| Dịch vụ AWS | Mô hình dịch vụ | Cấu hình lựa chọn trong đồ án | Lý do kỹ thuật và ràng buộc Learner Lab |
| --- | --- | --- | --- |
| **Amazon EC2** | IaaS Compute | `3 × t3.large` (2 vCPU, 8 GiB RAM) cho Cassandra; `1 × t3.medium` (2 vCPU, 4 GiB RAM) cho Driver | Cần quyền kiểm soát OS, JVM heap, tiến trình `cassandra` và thao tác dừng 1 node; tách máy Driver tránh nhiễu CPU lên phép đo DB; tổng đúng `8 vCPU` |
| **Amazon EBS** | Block Storage | `3 × 30 GiB gp3` + `1 × 8 GiB gp3` = `98 GiB`, mã hóa, `DeleteOnTermination=true` | `gp3` cung cấp baseline cố định `3.000 IOPS` và `125 MiB/s` độc lập với dung lượng đĩa (ổn định hơn `gp2`), nằm dưới trần `100 GiB` |
| **Amazon VPC** | Networking | `10.20.0.0/16`, 3 subnet `/24` ở `us-east-1a/b/c`, IGW + S3 Gateway Endpoint | Đảm bảo mỗi replica của `RF = 3` nằm ở một miền lỗi vật lý (AZ) riêng biệt; S3 Gateway Endpoint truyền dữ liệu nội bộ miễn phí |
| **AWS IAM** | Identity | Tái sử dụng `LabRole` và `LabInstanceProfile` sẵn có | Learner Lab cấm lệnh `iam:CreateRole`/`CreateUser`; Instance Profile cấp khóa tạm thời qua IMDSv2 để quản trị máy qua AWS SSM |
| **Amazon S3** | Object Storage | Bucket `...-evidence` bật `AES256`, `Versioning`, `BPA 4/4`, `HTTPS-only`, Lifecycle 7/30 ngày | Lưu trữ bất biến kết quả raw benchmark, manifest cấu hình và bảng kiểm chứng có đối chiếu `SHA-256` |
| **Amazon DynamoDB** | Managed NoSQL | Bảng `pk` (HASH) + `sk` (RANGE), mã hóa SSE, đối sánh `PAY_PER_REQUEST` | Đại diện tiêu biểu cho kiến trúc NoSQL quản lý hoàn toàn trên AWS; không tốn công quản trị node hay phân vùng thủ công |
| **Amazon CloudWatch** | Observability | Log Group `/aws/cassandra-dynamodb/...` (retention 7 ngày) + Unified Agent ở Tuần 3 | Tập trung log kiểm chứng, log hệ thống Cassandra và các chỉ số CPU, RAM, Disk I/O, CPU Credit của dòng máy burstable `t3` |

### 3.2 Cơ sở dữ liệu cột rộng phân tán: Apache Cassandra, ScyllaDB và Amazon DynamoDB

#### Lựa chọn Apache Cassandra làm hệ quy chiếu cơ sở (Baseline)

Đề bài nêu tên nhóm công nghệ `Cassandra/ScyllaDB` nhưng phần sản phẩm dự kiến chỉ định tường minh công cụ benchmark chuẩn **`cassandra-stress`**, keyspace **`RF = 3`** và kịch bản tắt 1 node ở nhiều mức Consistency Level. Cả Apache Cassandra và ScyllaDB đều chia sẻ kiến trúc vòng băm nhất quán (*Consistent Hashing Ring*) không có nút chủ (*masterless peer-to-peer*), giao thức truyền tin trạng thái *Gossip* và ngôn ngữ truy vấn *CQL* qua cổng `TCP 9042`. Điểm khác biệt cốt lõi nằm ở tầng thực thi: Apache Cassandra viết bằng Java chạy trên JVM (chịu ảnh hưởng của cơ chế thu gom rác Garbage Collection), trong khi ScyllaDB viết lại bằng C++ theo mô hình *shared-nothing thread-per-core* trên framework Seastar. Để giữ biến độc lập hoàn toàn nhất quán với công cụ `cassandra-stress` và tài liệu chuẩn của môn học, nhóm khóa **Apache Cassandra** làm baseline xuyên suốt Tuần 2–4; sự khác biệt kiến trúc với ScyllaDB được giữ làm nội dung phân tích mở rộng ở Phase 3.

#### Cơ chế nhân bản `RF = 3` và Consistency Level có thể tinh chỉnh

Trong cụm Cassandra 3 node đặt tại 3 Availability Zone (`us-east-1a`, `us-east-1b`, `us-east-1c`) cấu hình `NetworkTopologyStrategy` với hệ số nhân bản `dc1 = 3`, mọi khóa phân vùng sau khi băm bằng hàm `Murmur3Partitioner` đều được sao chép sang cả 3 node ở 3 AZ. Bất kỳ node nào nhận kết nối từ Driver cũng có thể đóng vai trò **Coordinator** điều phối yêu cầu đến các replica. Mức độ nhất quán được chọn linh hoạt trên từng câu lệnh:

- **`CL = ONE` ($W=1$ hoặc $R=1$):** Coordinator chỉ cần nhận xác nhận từ 1 replica gần/nhanh nhất để trả thành công cho ứng dụng; hai replica còn lại được cập nhật bất đồng bộ ở hậu cảnh (kèm cơ chế *Hinted Handoff* nếu một node tạm thời mất kết nối). Độ trễ thấp nhất, chịu được sự cố mất tới 2 node, nhưng đọc ngay sau ghi có thể gặp dữ liệu cũ (*eventual consistency*).
- **`CL = QUORUM` ($W=2, R=2$ với $\lfloor 3/2 \rfloor + 1 = 2$):** Đòi hỏi đa số quá bán (2 trên 3 replica) phản hồi. Vì $W + R = 2 + 2 = 4 > 3$, tập đọc và tập ghi luôn giao nhau ít nhất 1 replica giữ bản ghi mới nhất, vừa bảo đảm tính nhất quán mạnh (*strong read-after-write*), vừa chịu được sự cố chết 1 node (1 AZ).
- **`CL = ALL` ($W=3$ hoặc $R=3$):** Bắt buộc cả 3 replica ở cả 3 AZ phải xác nhận. Độ trễ đuôi (`p99`) bị neo vào node/AZ chậm nhất và **khả năng chịu lỗi bằng 0**: ngay khi 1 node dừng hoạt động, Coordinator lập tức trả lỗi `UnavailableException` để bảo toàn yêu cầu đồng thuận tuyệt đối.

#### Đối sánh bản chất với Amazon DynamoDB

Bảng 3.2. So sánh kiến trúc và mô hình vận hành giữa cụm Cassandra trên EC2 và Amazon DynamoDB

| Tiêu chí kỹ thuật | Apache Cassandra 3 node trên EC2 | Amazon DynamoDB (Managed Service) |
| --- | --- | --- |
| Mô hình quản trị | Tự cài đặt, cấu hình mạng, vá lỗi OS/JVM, chạy `nodetool repair`, giám sát đầy đủ ổ đĩa EBS | Serverless / Managed hoàn toàn; AWS tự động chia tách partition, sao lưu replica và thay thế phần cứng lỗi |
| Kiến trúc ghi dữ liệu | Masterless: ghi vào CommitLog tuần tự + Memtable trên các replica; người dùng tự chọn `ONE`, `QUORUM`, `ALL` | Leader-based Storage Quorum (Paxos đa AZ): mọi lệnh `PutItem` luôn chờ đa số storage replica xác nhận bền vững trước khi trả thành công |
| Kiến trúc đọc dữ liệu | Đọc theo `ONE`, `QUORUM` hoặc `ALL`; có cơ chế *Read Repair* ngầm khi phát hiện lệch timestamp | Chọn theo từng request: `ConsistentRead=false` (đọc 1 replica bất kỳ, `0,5 RCU/4 KB`) hoặc `ConsistentRead=true` (đọc từ leader, `1,0 RCU/4 KB`) |
| Phản ứng khi tắt 1 node | Thực hiện được trực tiếp trên EC2 ở Tuần 4: `ONE`/`QUORUM` sống sót, `ALL` thất bại | Người dùng không truy cập được storage node vật lý; dịch vụ tự động chuyển đổi dự phòng nội bộ dưới ngưỡng SLA 99,99% |
| Cơ cấu chi phí | Tính theo thời gian chạy vCPU EC2 ($0,2912/giờ cho 4 máy) + dung lượng EBS cấp phát ($7,84/tháng cho 98 GiB) dù không có truy vấn | On-Demand tính thuần túy theo số đơn vị yêu cầu thực tế ($1,25 / triệu WRU, $0,25 / triệu RRU) + dung lượng GB dữ liệu thực lưu |

### 3.3 Thiết kế mô hình dữ liệu Event-Log theo truy vấn (Query-Driven Data Modeling)

Ứng dụng mục tiêu ghi nhận dòng sự kiện nhật ký hệ thống (*event-log*) với bốn mẫu truy vấn cốt lõi: **AP1** (ghi sự kiện mới tốc độ cao, idempotent), **AP2** (đọc `N` sự kiện mới nhất của một luồng trong ngày), **AP3** (truy vấn sự kiện theo khoảng thời gian trong ngày) và **AP4** (tra cứu chính xác một sự kiện theo định danh).

Bảng 3.3. Ánh xạ lược đồ dữ liệu tương đương giữa Apache Cassandra và Amazon DynamoDB

| Thành phần lược đồ | Apache Cassandra (`eventlog.events_by_stream_day`) | Amazon DynamoDB (`cassandra-dynamodb-lab-events`) | Mục đích thiết kế theo truy vấn |
| --- | --- | --- | --- |
| **Khóa phân vùng (Partition Key)** | `((tenant_id, stream_id, event_date))` | `pk = "TENANT#<tenant>#STREAM#<stream>#DATE#<YYYY-MM-DD>"` | Phân tán đều tải ghi qua nhiều luồng và đóng khung kích thước partition theo từng ngày (*time-bucketing*), triệt tiêu rủi ro *hot/wide partition* |
| **Khóa sắp xếp (Clustering / Sort Key)** | `event_time DESC, event_id DESC` (`timestamp`, `timeuuid`) | `sk = "TS#<ISO8601_UTC_MS>#EVENT#<uuid>"` | Lưu trữ có thứ tự thời gian; hỗ trợ đọc `N` bản ghi mới nhất (AP2) và lọc đoạn thời gian (AP3) bằng `Query` mà không bao giờ dùng `Scan` |
| **Trường tải dữ liệu (Payload & Kiểm toàn vẹn)** | `event_type`, `source_host`, `severity`, `payload_bytes`, `payload`, `checksum`, `schema_version` | Các thuộc tính JSON cùng tên và cùng kích thước payload chuẩn hóa (ví dụ `1 KB`) | Giữ kích thước bản ghi và ngữ nghĩa nghiệp vụ đồng nhất 100% giữa hai hệ thống khi đo benchmark |
| **Tối ưu lưu trữ vật lý** | `TimeWindowCompactionStrategy` (cửa sổ `1 DAY`), `gc_grace_seconds = 86400` | Bật mã hóa `SSESpecification`, quản lý phân vùng tự động | Tối ưu đặc thù dữ liệu chuỗi thời gian chỉ ghi nối tiếp (append-only), giảm chi phí I/O trộn SSTable |

Hai tệp định nghĩa lược đồ chuẩn đã được đóng băng trong kho mã nguồn tại `tuan_1/infrastructure/cassandra-schema.cql` và `tuan_1/infrastructure/dynamodb-eventlog-schema.json`, đồng thời được tải lên S3 Evidence Bucket kèm mã băm `SHA-256`.

### 3.4 Thiết kế bảo mật mạng, quản trị không mở SSH và quy ước Tag

Một sai lầm phổ biến khi dựng cụm Cassandra trên môi trường thực hành là mở cổng `SSH 22`, `CQL 9042` hoặc `JMX 7199` ra `0.0.0.0/0` để tiện kết nối từ máy cá nhân, khiến cụm cơ sở dữ liệu bị phơi bày trực tiếp ra Internet. Kiến trúc Tuần 1 của nhóm khắc phục triệt để vấn đề này thông qua ba lớp kiểm soát:

1. **Cô lập Security Group theo nguyên lý đặc quyền tối thiểu (*Least Privilege SG-to-SG*):** `ApplicationSecurityGroup` (`sg-04925539a7da21b24`) gắn cho máy Driver không có bất kỳ rule chiều vào (inbound) nào. `CassandraSecurityGroup` (`sg-016c740b1b99c1cf3`) chỉ chấp nhận kết nối `TCP 9042` xuất phát từ chính `ApplicationSecurityGroup` và kết nối `TCP 7000–7001` tự tham chiếu trong nội bộ `CassandraSecurityGroup`.
2. **Quản trị qua AWS Systems Manager (SSM) thay cho SSH công khai:** Các máy ảo EC2 ở Tuần 2 sẽ gắn `LabInstanceProfile` (chứa quyền SSM của `LabRole`) và bắt buộc giao thức metadata `IMDSv2`, cho phép nhóm mở phiên điều khiển từ xa an toàn qua AWS API mà không cần mở cổng `22` hay quản lý tệp khóa `.pem`.
3. **Bảo vệ kho minh chứng S3 nhiều lớp:** Bucket `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` bật mã hóa mặc định `AES256`, `Versioning=Enabled`, `BucketOwnerEnforced`, khóa toàn bộ 4 cờ `PublicAccessBlock` và áp dụng Bucket Policy `DenyInsecureTransport` từ chối mọi truy cập không qua TLS/HTTPS.

## Chương 4 Kết quả triển khai thực tế trên AWS Learner Lab và phân tích định lượng Tuần 1

### 4.1 Kết quả triển khai Stack CloudFormation 19 tài nguyên tại `us-east-1`

Tại mốc kiểm chứng trực tiếp ngày **07/12/2026 (`13:26:07 UTC`, tức `20:26:07 giờ Việt Nam`)** trên tài khoản AWS Academy Learner Lab **`263713650682`** (phiên `voclabs/user5661052=24110345@student.hcmute.edu.vn`), stack CloudFormation `cassandra-dynamodb-week1` đã hội tụ hoàn tất ở trạng thái **`UPDATE_COMPLETE`** với đủ **19/19 tài nguyên**.

![Ảnh chụp màn hình AWS Console thực tế tại Amazon S3](../results/charts/06_aws_console_s3_evidence.png)

Hình 4.1. Ảnh chụp màn hình AWS Management Console thực tế hiển thị Account ID `2637-1365-0682`, Region `us-east-1`, principal `voclabs/user5661052=24110345@student.hcmute.edu...` và bucket `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` tạo lúc `December 7, 2026, 19:43:51 (UTC+07:00)`

Bảng 4.1. Danh mục tài nguyên thực tế đã khởi tạo của stack `cassandra-dynamodb-week1` (trích xuất từ `cfn_stack_resources.csv`)

| Logical ID | Loại tài nguyên AWS | Physical ID thực tế trên `us-east-1` | Trạng thái |
| --- | --- | --- | --- |
| `ProjectVpc` | `AWS::EC2::VPC` | `vpc-0e07c466dca9165bd` (`10.20.0.0/16`) | `UPDATE_COMPLETE` |
| `InternetGateway` | `AWS::EC2::InternetGateway` | `igw-01153a43a8855cc21` | `UPDATE_COMPLETE` |
| `PublicRouteTable` | `AWS::EC2::RouteTable` | `rtb-057d626f5b0666233` | `UPDATE_COMPLETE` |
| `PublicSubnetA` | `AWS::EC2::Subnet` | `subnet-075a398a651817ae8` (`us-east-1a`, `10.20.10.0/24`) | `UPDATE_COMPLETE` |
| `PublicSubnetB` | `AWS::EC2::Subnet` | `subnet-0742aa160cd819ebc` (`us-east-1b`, `10.20.20.0/24`) | `UPDATE_COMPLETE` |
| `PublicSubnetC` | `AWS::EC2::Subnet` | `subnet-0078f0e6acb111a18` (`us-east-1c`, `10.20.30.0/24`) | `UPDATE_COMPLETE` |
| `CassandraSecurityGroup` | `AWS::EC2::SecurityGroup` | `sg-016c740b1b99c1cf3` | `UPDATE_COMPLETE` |
| `ApplicationSecurityGroup` | `AWS::EC2::SecurityGroup` | `sg-04925539a7da21b24` | `UPDATE_COMPLETE` |
| `CassandraCqlIngress` | `AWS::EC2::SecurityGroupIngress` | `sgr-0281e07e80c75519b` (`TCP 9042` từ `App SG`) | `CREATE_COMPLETE` |
| `CassandraInternodeIngress` | `AWS::EC2::SecurityGroupIngress` | `sgr-0df437356a7371d7e` (`TCP 7000–7001` từ `Cass SG`) | `CREATE_COMPLETE` |
| `S3GatewayEndpoint` | `AWS::EC2::VPCEndpoint` | `vpce-0539a85af3fbccb7a` (`com.amazonaws.us-east-1.s3`) | `UPDATE_COMPLETE` |
| `EvidenceBucket` | `AWS::S3::Bucket` | `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` | `UPDATE_COMPLETE` |
| `EvidenceBucketPolicy` | `AWS::S3::BucketPolicy` | `DenyInsecureTransport` (`aws:SecureTransport=false`) | `CREATE_COMPLETE` |
| `ProjectLogGroup` | `AWS::Logs::LogGroup` | `/aws/cassandra-dynamodb/cassandra-dynamodb-lab` (7 ngày) | `UPDATE_COMPLETE` |
| *5 tài nguyên liên kết mạng* | `Attachment` / `Route` / `SubnetRouteTableAssociation` (×3) | Gắn IGW, tuyến `0.0.0.0/0` và liên kết 3 subnet vào `rtb-057d626f5b0666233` | `CREATE_COMPLETE` |

### 4.2 Kết quả 16 phép kiểm chứng hạ tầng, bảo mật và lưu trữ đầu-cuối

![Cơ cấu 19 tài nguyên CloudFormation và độ trễ 16 phép kiểm chứng API](../results/charts/02_cfn_provisioning_and_checks.png)

Hình 4.2. Cơ cấu 19 tài nguyên CloudFormation và thời gian phản hồi thực tế của 16 phép kiểm chứng trực tiếp trên AWS (`16/16 PASS`). Nguồn: `cfn_stack_resources.csv` và `live_security_and_network_checks.csv`

Toàn bộ 16 phép kiểm tra tự động trong `collect_week1_evidence.py` đều đạt kết quả **`PASS`** (0 lỗi). Đáng chú ý, bên cạnh việc đọc siêu dữ liệu cấu hình (metadata), nhóm đã thực hiện **hai phép kiểm thử vận hành đầu-cuối (End-to-End Round-trip)** trên chính các dịch vụ vừa tạo:

1. **Kiểm chứng ghi/đọc mã hóa S3 đối chiếu mã băm SHA-256 (`CHK-14`):** Ba tệp chuẩn của Tuần 1 đã được tải lên S3 bucket với mã hóa phía máy chủ `SSEAlgorithm = AES256` và `Versioning = Enabled`, sau đó tải ngược từ S3 về bộ nhớ để tính lại mã băm `SHA-256`. Cả 3/3 đối tượng khớp byte tuyệt đối với tổng dung lượng **`3.856 byte`**:

Bảng 4.2. Danh mục 3 đối tượng minh chứng lưu trữ thực tế trên S3 Evidence Bucket (đọc từ `week1-s3-cw-evidence.json`)

| Khóa đối tượng S3 (`s3://...-evidence/...`) | Dung lượng | Phiên bản (`VersionId`) | Mã băm `SHA-256` đối chiếu hai chiều | Khớp mã băm |
| --- | ---: | --- | --- | --- |
| `week1/foundation-manifest.json` | 1.115 B | `ooOE1f0WeEOGnzee7bnAD_FxmYzzELTn` | `42e6ff65949b756249c1f01f7f153496...` | `PASS (AES256)` |
| `week1/cassandra-schema.cql` | 1.304 B | `2JBvq3.Jsfad3KF4PvKomqXj84Ky75P9` | `bc6d9c1d05aa46ef1cf23be00600e995...` | `PASS (AES256)` |
| `week1/dynamodb-eventlog-schema.json` | 1.437 B | `ZORAsQqPXP84VGGhwdPdjklE69bhdK4K` | `52c70f72b4f52ac2862d48f3a8184ea4...` | `PASS (AES256)` |

2. **Kiểm chứng luồng nhật ký CloudWatch Logs (`CHK-15`):** Script tạo log stream `week1-foundation-verification` bên trong Log Group `/aws/cassandra-dynamodb/cassandra-dynamodb-lab` (đã xác nhận chính sách tự xóa `retentionInDays = 7`), đẩy bản ghi JSON `WEEK1_FOUNDATION_VERIFIED` qua API `PutLogEvents` và đọc ngược lại thành công qua `GetLogEvents`.

### 4.3 Kiểm toán tuân thủ hệ thống thẻ Tag quản trị nhóm

![Ma trận kiểm toán 6 thẻ Tag trên 12 phạm vi tài nguyên](../results/charts/05_tag_compliance_matrix.png)

Hình 4.3. Ma trận kiểm toán trực tiếp 6 thẻ Tag bắt buộc trên CloudFormation Stack và 11 tài nguyên hạ tầng (`12/12 PASS`). Nguồn: `tag_compliance_audit.csv`

Kết quả đọc trực tiếp từ AWS API xác nhận cả 12 phạm vi hỗ trợ gắn thẻ (cấp Stack cùng 11 tài nguyên VPC, IGW, Route Table, 3 Subnet, 2 Security Group, S3 Bucket, S3 Gateway Endpoint và CloudWatch Log Group) đều mang đồng nhất bộ thẻ: `Project = cassandra-dynamodb-lab`, `Owner = 24110345-24110348` (ghi nhận rõ mã số của cả hai thành viên nhóm), `Environment = lab`, `Course = CloudComputing`, `ManagedBy = CloudFormation` và thẻ `Name` định danh từng thành phần. Bảy tài nguyên liên kết phụ trợ không hỗ trợ thuộc tính `Tags` riêng trong đặc tả CloudFormation (`VPCGatewayAttachment`, `Route`, 3 `SubnetRouteTableAssociation`, 2 `SecurityGroupIngress`, `BucketPolicy`) được truy vết thông qua thẻ cấp Stack.

### 4.4 Phân tích định lượng hạn mức tài nguyên và mô hình Quorum `RF = 3`

![Phân bổ ngân sách 8 vCPU và 98 GiB EBS gp3](../results/charts/01_quota_and_resource_budget.png)

Hình 4.4. Tỷ lệ sử dụng hạn mức tài nguyên thiết kế cho Tuần 2 so với trần đề tài (`8/8 vCPU = 100%`, `98/100 GiB EBS = 98%`, `4/9 EC2 = 44,4%`). Nguồn: `resource_quota_and_capacity.csv`

Bảng 4.3 và Hình 4.4 chứng minh tính chặt chẽ của bài toán phân bổ tài nguyên dưới trần ràng buộc `Total vCPU ≤ 8` và `EBS ≤ 100 GiB`:

- Ba node cơ sở dữ liệu dùng cấu hình **`t3.large`** (`2 vCPU`, `8 GiB RAM`, ổ đĩa `30 GiB gp3` với `3.000 IOPS` và `125 MiB/s` cho mỗi node), chiếm `6 vCPU` và `90 GiB EBS`. Mức RAM `8 GiB` là ngưỡng an toàn cần thiết để tiến trình JVM của Apache Cassandra cấp phát `4 GiB Heap` mà vẫn còn `4 GiB` cho OS Page Cache đệm SSTable.
- Vì trần đề tài chỉ còn đúng **`2 vCPU`** và **`10 GiB EBS`** khả dụng, máy phát tải và thu thập số liệu (*Event Writer & Benchmark Driver*) được chọn chính xác là **`1 × t3.medium`** (`2 vCPU`, `4 GiB RAM`, ổ gốc `8 GiB gp3`). Nhờ đó, toàn bộ hệ thống sử dụng `4` máy ảo (`44,4%` trần 9 máy), khớp tuyệt đối `8/8 vCPU` (`100%`) và `98/100 GiB EBS` (`98%`), không vi phạm bất kỳ quy định nào của học phần.

![Mô hình toán học Quorum W + R > N và tính sẵn sàng khi tắt node](../results/charts/03_rf3_quorum_fault_tolerance.png)

Hình 4.5. Điều kiện Quorum ($W + R > 3$) và dự báo khả năng chấp nhận lệnh ghi khi tắt 1 hoặc 2 node trên cụm Cassandra `RF = 3`. Nguồn: `consistency_quorum_matrix.csv`

Hình 4.5 tổng hợp các giả thuyết định lượng từ bảng `consistency_quorum_matrix.csv` làm mốc đối chiếu cho thực nghiệm Tuần 2–4: ở trạng thái **tắt 1 node (`2/3` replica còn sống)**, `CL = ONE` ($W=1 \le 2$) và `CL = QUORUM` ($W=2 \le 2$) được kỳ vọng duy trì `100%` khả năng chấp nhận ghi (với `QUORUM` vẫn giữ giao thoa đọc-ghi mạnh $2 + 2 > 3$), trong khi `CL = ALL` ($W=3 > 2$) buộc phải từ chối phục vụ (`0%` availability, phát sinh `UnavailableException`). Đây chính là biểu hiện thực nghiệm trực quan nhất của sự đánh đổi giữa **Consistency (C)** và **Availability (A)** trong định lý CAP khi xuất hiện phân hoạch/mất mát nút mạng.

## Chương 5 Quản lý chi phí FinOps, quy trình cuối phiên, kế hoạch Tuần 2–4 và kết luận

### 5.1 Kiểm toán chi phí thực tế Tuần 1 và mô hình FinOps theo phiên Lab

Tại thời điểm kiểm chứng ngày `07/12/2026`, truy vấn trực tiếp **AWS Cost Explorer API** (`ce:GetCostAndUsage`, độ chi tiết `MONTHLY`, chỉ số `UnblendedCost`) trên tài khoản `263713650682` trả về mức tiêu dùng lũy kế tháng hiện hành là **`0,00 USD`**, đồng thời bộ lọc EC2 xác nhận **`0` máy ảo** thuộc dự án đang chạy hoặc dừng (`activeProjectEc2Count = 0`).

![Mô hình chi phí FinOps theo kịch bản vận hành phiên Lab](../results/charts/04_session_cost_comparison.png)

Hình 5.1. Cơ cấu chi phí ước tính tại `us-east-1` theo thời lượng phiên thực hành và so sánh với ngân sách tín dụng AWS Learner Lab ($50). Nguồn: `session_cost_projection.csv`

Bảng 5.1. Đối chiếu các kịch bản chi phí vận hành cụm thực nghiệm tại vùng `us-east-1` (trích từ `session_cost_projection.csv`)

| Mã kịch bản | Mô tả chính sách vận hành | Giờ chạy EC2 | Chi phí EC2 | Chi phí EBS 98 GiB | DynamoDB + S3/CW | Tổng ước tính | Đánh giá so với quỹ Lab $50 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `SCEN-W1` | **Tuần 1 thực tế** (chỉ VPC, SG, S3 Endpoint, 3 tệp S3, Log Group) | 0 giờ | $0,00 | $0,00 | ≤ $0,01 | **$0,00 – $0,01** | Đã xác nhận `0,00 USD` trên Cost Explorer |
| `SCEN-4H` | 1 buổi Benchmark 4 giờ rồi `Terminate` xóa EBS cuối buổi | 4 giờ | $1,16 | $0,04 | $0,33 | **$1,53** | Rất an toàn (khoảng 3,1% quỹ Lab) |
| `SCEN-16H-TERM` | **Lộ trình khuyến nghị Tuần 2–4:** 16 giờ chạy, `Terminate` cuối mỗi phiên | 16 giờ | $4,66 | $0,17 | $1,65 | **$6,48** | Tối ưu FinOps (khoảng 13,0% quỹ Lab) |
| `SCEN-16H-STOP` | 16 giờ chạy nhưng chỉ `Stop` EC2, giữ `98 GiB EBS` suốt 21 ngày | 16 giờ | $4,66 | $5,49 | $1,65 | **$11,80** | Phí EBS nhàn rỗi chiếm tới 46,5% tổng chi phí |
| `SCEN-DDB-ONLY` | Riêng nhánh DynamoDB On-Demand (2 triệu ghi 1 KB + 2 triệu đọc 4 KB) | 0 giờ | $0,00 | $0,00 | $3,05 | **$3,05** | Minh chứng ưu thế $0 phí nhàn rỗi của Serverless |
| `SCEN-24X7-RISK` | **Rủi ro quên tắt 4 máy EC2** chạy liên tục 30 ngày (720 giờ) | 720 giờ | $209,66 | $7,84 | $2,00 | **$219,50** | **Làm cạn sạch quỹ $50 chỉ sau khoảng 6,5 ngày!** |

Phân tích ở Bảng 5.1 và Hình 5.1 mang lại hai kết luận vận hành then chốt cho Tuần 2–4: (1) bắt buộc tự động hóa việc cài đặt cụm Cassandra bằng IaC / UserData để có thể **`Terminate` giải phóng cả ổ đĩa EBS 98 GiB** sau khi đẩy kết quả đo lên S3, giúp tiết kiệm khoảng 45% chi phí so với chỉ `Stop` máy ảo; và (2) việc để quên cụm 4 máy chạy qua đêm nhiều ngày sẽ đốt cháy toàn bộ ngân sách $50 của Learner Lab trước khi tới tuần bảo vệ.

### 5.2 Lộ trình triển khai Tuần 2–4

Bảng 5.2. Kế hoạch thực hiện chi tiết từ Tuần 2 đến Tuần 4

| Tuần | Mục tiêu trọng tâm | Sản phẩm bàn giao & Tiêu chí nghiệm thu (Definition of Done) |
| --- | --- | --- |
| **Tuần 2** | Triển khai cụm lõi & ứng dụng ghi Event-Log | Dựng 3 node `t3.large` (Apache Cassandra `RF=3` trải trên 3 subnet Tuần 1) + 1 Driver `t3.medium` gắn `LabInstanceProfile`; tạo bảng DynamoDB `cassandra-dynamodb-lab-events`; viết ứng dụng ghi/đọc AP1–AP4 cho cả hai hệ và chạy benchmark cơ sở (`3/3` node khỏe). |
| **Tuần 3** | Tích hợp, bảo mật, giám sát CloudWatch & tự động hóa | Cài đặt CloudWatch Unified Agent thu thập CPU, RAM, Disk I/O, CPU Credit; dựng CloudWatch Dashboard; hoàn thiện script tự động dựng/dừng cụm không cần SSH (qua AWS SSM) và đẩy tự động raw log + SHA-256 lên S3 Evidence Bucket. |
| **Tuần 4** | Thử nghiệm tắt 1 node, đối sánh CAP/FinOps, dọn dẹp & Demo | Thực thi đủ ma trận `ONE`/`QUORUM`/`ALL` khi tắt 1 node (`2/3` node) với tối thiểu 3 lượt lặp/kịch bản; tổng hợp phân vị `p50/p95/p99`, thông lượng, tỷ lệ lỗi đối sánh với DynamoDB; báo cáo chi phí thực tế cuối kỳ, thu hồi sạch tài nguyên tính phí và quay video demo ≤ 10 phút. |

### 5.3 Kết luận Tuần 1

Nhóm đã hoàn thành đầy đủ toàn bộ yêu cầu của Tuần 1: nghiên cứu sâu sắc đặc tính kỹ thuật và sự đánh đổi giữa cụm Apache Cassandra tự quản lý trên EC2 với Amazon DynamoDB; thiết kế kiến trúc đa vùng sẵn sàng (3 AZ) tuân thủ tuyệt đối trần `8 vCPU` và `100 GiB EBS`; khóa lược đồ dữ liệu event-log theo truy vấn cho cả hai hệ thống; triển khai thành công 19/19 tài nguyên nền tảng bằng CloudFormation với đủ bộ 6 thẻ tag nhóm `Owner=24110345-24110348`; và vượt qua 16/16 phép kiểm chứng trực tiếp trên tài khoản AWS Learner Lab `263713650682` với chi phí phát sinh bằng `0,00 USD`. Toàn bộ dữ liệu CSV, mã nguồn, biểu đồ và báo cáo đã sẵn sàng làm nền tảng vững chắc để bước sang giai đoạn triển khai cụm thực nghiệm ở Tuần 2.

## Phụ lục A Liên kết minh chứng trực tiếp trên GitHub

Các đường dẫn dưới đây hiển thị đầy đủ URL trên nhánh `main` của kho mã nguồn công khai để giảng viên thuận tiện bấm mở hoặc sao chép đối chiếu:

- **Kho mã nguồn chính của nhóm:** [https://github.com/UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE).
- **Trang tổng quan dự án (Root README):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/README.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/README.md).
- **Báo cáo chi tiết Tuần 1 (Markdown 5 chương):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md).
- **Báo cáo tổng hợp tiến độ đồ án:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md).
- **Sáu tệp CSV dữ liệu kiểm chứng & mô hình định lượng Tuần 1:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348).
- **Sơ đồ kiến trúc và 6 biểu đồ phân tích PNG:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts).
- **Template CloudFormation 19 tài nguyên & lược đồ CQL/DynamoDB:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure).
- **Minh chứng JSON đọc trực tiếp từ AWS (`14/14` & `16/16` PASS):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results).
- **Nhật ký công việc và phân công nhóm (18,5 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md).
- **Danh mục minh chứng tổng hợp toàn dự án:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/EVIDENCE_INDEX.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/EVIDENCE_INDEX.md).
- **Commit `207e922`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c) — `feat(aws): add week 1 foundation and architecture`
- **Commit `e81b8e8`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344) — `feat(database): add query-driven cassandra and dynamodb schemas`
- **Commit `fa6cc2e`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b) — `feat(aws): update week 1 stack for team tags and live verification`
- **Commit `8eab823`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27) — `docs: rewrite readme, week 1 report, and team evidence catalog`
