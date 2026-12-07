# Tuần 1: Nghiên cứu dịch vụ, kiến trúc 3 AZ và nền tảng AWS — Cụm Apache Cassandra 3 node trên EC2 đối sánh với Amazon DynamoDB (Group: Databases)

**Huỳnh Hồng Thủy (`24110345`)**, **Phạm Uyên Thư (`24110348`)** — Học phần Điện toán đám mây (Cloud Computing Đợt 2, HK1 2026–2027). GVHD: **ThS. Huỳnh Xuân Phụng**.

[Báo cáo Tổng hợp](../BAO_CAO.md) · [Tổng quan dự án](../README.md) · [Kiến trúc & Mạng 3 AZ](../docs/architecture.md) · [Mô hình dữ liệu & CAP](../docs/data-modeling-and-cap.md) · [Danh mục minh chứng](../docs/EVIDENCE_INDEX.md)

## Mục tiêu và phần đã thực hiện trong Tuần 1

Tuần 1 hoàn thiện toàn bộ khảo sát dịch vụ, thiết kế kiến trúc đa vùng sẵn sàng, khóa mô hình dữ liệu theo truy vấn (*Query-Driven Data Modeling*) cho cả Apache Cassandra (`RF = 3`) lẫn Amazon DynamoDB (`pk`/`sk`), đồng thời dựng và kiểm chứng trực tiếp hạ tầng nền tảng trên **AWS Academy Learner Lab** (`Account 263713650682`, vùng `us-east-1`) bằng CloudFormation mà chưa bật máy ảo EC2 để giữ chi phí tính toán bằng **0,00 USD**.

Ba script vận hành [deploy.ps1](scripts/deploy.ps1), [verify.ps1](scripts/verify.ps1) và [cleanup.ps1](scripts/cleanup.ps1) kết hợp cùng công cụ thu thập Boto3 [collect_week1_evidence.py](scripts/collect_week1_evidence.py) xác thực **19/19 tài nguyên CloudFormation `UPDATE_COMPLETE`** và **16/16 phép kiểm chứng trực tiếp đạt `PASS`** (bao gồm kiểm thử ghi/đọc 3 đối tượng S3 đối chiếu mã băm `SHA-256` và luồng log CloudWatch).

## Phân công, thời gian và công bố sử dụng AI

| Sinh viên | Phần chuyên môn chính | Phần phối hợp chung | Giờ Tuần 1 |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy (`24110345`)** | CloudFormation 19 tài nguyên, VPC 3 AZ, Security Groups, S3/CW, IAM `LabRole`, hệ thống thẻ Tag và script PowerShell | Kiến trúc tổng thể, ranh giới quota, kiểm chứng trực tiếp trên AWS và báo cáo | **9,5** |
| **Phạm Uyên Thư (`24110348`)** | Nghiên cứu Cassandra/DynamoDB, lược đồ CQL & `pk`/`sk`, ma trận Quorum CAP, mô hình FinOps, 6 bảng CSV, 6 biểu đồ và báo cáo | Kiến trúc tổng thể, câu hỏi nghiên cứu RQ1–RQ3, đối chiếu SHA-256 và hồ sơ nộp | **9,0** |

Tổng **18,5 giờ** đã được hai thành viên thống nhất xác nhận theo tuần (đạt yêu cầu `≥ 8,0 giờ/sinh viên/tuần`). Phạm vi hỗ trợ của công cụ AI/LLM và trách nhiệm giải trình vấn đáp được trình bày rõ tại [Nhật ký Tuần 1](docs/WORKLOG.md) · [CSV giờ công](worklog.csv) · [Phân công](docs/PHAN_CONG.md).

## Kết quả triển khai thực tế trên AWS Learner Lab (`us-east-1`)

Mốc kiểm chứng trực tiếp `2026-12-07T13:26:07Z` (`20:26:07 UTC+7`) trên tài khoản **`263713650682`** ghi nhận toàn bộ nền tảng mạng, bảo mật, lưu trữ minh chứng và thẻ quản trị nhóm hoạt động đúng thiết kế:

| Nhóm hạng mục | Định danh thực tế trên AWS (`us-east-1`) | Trạng thái / Chỉ số đã xác thực |
| --- | --- | --- |
| **CloudFormation Stack** | `cassandra-dynamodb-week1` | `UPDATE_COMPLETE` (**19/19** tài nguyên, `Owner=24110345-24110348`) |
| **VPC & 3 AZ Subnets** | `vpc-0e07c466dca9165bd` (`10.20.0.0/16`) | `subnet-075a398a651817ae8` (`1a`), `subnet-0742aa160cd819ebc` (`1b`), `subnet-0078f0e6acb111a18` (`1c`) |
| **Security Groups** | `sg-016c740b1b99c1cf3` & `sg-04925539a7da21b24` | CQL `9042` chỉ từ `App SG`; Internode `7000–7001` tự tham chiếu; **0 rule `0.0.0.0/0`** |
| **S3 Gateway Endpoint** | `vpce-0539a85af3fbccb7a` | `State=available`, định tuyến nội bộ sang S3, **$0,00/giờ** |
| **S3 Evidence Bucket** | `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` | `AES256`, `Versioning=Enabled`, `BPA=4/4`, `HTTPS-only`; **3/3 đối tượng (`3.856 byte`) khớp SHA-256** |
| **CloudWatch Log Group** | `/aws/cassandra-dynamodb/cassandra-dynamodb-lab` | `RetentionInDays=7`; đã ghi và đọc lại thành công log stream `week1-foundation-verification` |
| **IAM & Chi phí Tuần 1** | `LabRole` gắn trong `LabInstanceProfile` | `0` IAM mới; `0` máy EC2 đang chạy; **AWS Cost Explorer = `0,00 USD`** |

![Bản chụp minh chứng thực thi CLI trực tiếp trên AWS](results/charts/06_cli_live_evidence_snapshot.png)

![Cơ cấu 19 tài nguyên CloudFormation và độ trễ 16 phép kiểm chứng API](results/charts/02_cfn_provisioning_and_checks.png)

![Phân bổ hạn mức 8 vCPU và 98 GiB EBS gp3](results/charts/01_quota_and_resource_budget.png)

![Mô hình toán học Quorum RF=3 và tính sẵn sàng khi tắt node](results/charts/03_rf3_quorum_fault_tolerance.png)

## Sáu bảng CSV và sáu biểu đồ đầy đủ của Tuần 1

| Tệp CSV nguồn | Quy mô | Nội dung đối chiếu |
| --- | --- | --- |
| [cfn_stack_resources.csv](docs/Bao_cao_tuan_1_CSV_24110345_24110348/cfn_stack_resources.csv) | 19 dòng | Toàn bộ 19 tài nguyên CloudFormation thực tế, Physical ID, trạng thái và số lượng thẻ tag |
| [live_security_and_network_checks.csv](docs/Bao_cao_tuan_1_CSV_24110345_24110348/live_security_and_network_checks.csv) | 16 dòng | 16 phép kiểm chứng mạng, bảo mật, IAM, S3 SHA-256, CloudWatch Logs và độ trễ API (ms) |
| [tag_compliance_audit.csv](docs/Bao_cao_tuan_1_CSV_24110345_24110348/tag_compliance_audit.csv) | 12 dòng | Kiểm toán trực tiếp 6 thẻ tag chuẩn (`Owner=24110345-24110348`) trên Stack và 11 tài nguyên |
| [resource_quota_and_capacity.csv](docs/Bao_cao_tuan_1_CSV_24110345_24110348/resource_quota_and_capacity.csv) | 6 dòng | Phân bổ `3 × t3.large + 1 × t3.medium = 8 vCPU, 98 GiB EBS gp3` đối chiếu trần đề tài |
| [consistency_quorum_matrix.csv](docs/Bao_cao_tuan_1_CSV_24110345_24110348/consistency_quorum_matrix.csv) | 10 dòng | Mô hình Quorum $W + R > 3$ của Cassandra (`3/3`, `2/3`, `1/3` node) đối sánh DynamoDB |
| [session_cost_projection.csv](docs/Bao_cao_tuan_1_CSV_24110345_24110348/session_cost_projection.csv) | 7 dòng | Phân tích FinOps tại `us-east-1`, so sánh `Terminate`, `Stop` giữ EBS và rủi ro quên tắt 24/7 |

[Sáu biểu đồ PNG và manifest nguồn](results/charts/) gồm đối chiếu quota (`01`), cấu trúc CloudFormation & độ trễ kiểm chứng (`02`), mô hình Quorum & chịu lỗi tắt node (`03`), mô hình FinOps phiên Lab (`04`), ma trận kiểm toán thẻ tag (`05`) và bản chụp CLI xác thực Account/Region/Timestamp (`06`).

## Chạy triển khai, kiểm chứng và thu hồi tài nguyên

```powershell
# Xác nhận phiên AWS Learner Lab
aws sts get-caller-identity --region us-east-1

# Triển khai/cập nhật nền tảng Tuần 1 (idempotent) và tự động gọi verify.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_1\scripts\deploy.ps1 `
  -Region us-east-1 `
  -ProjectName cassandra-dynamodb-lab `
  -Owner 24110345-24110348 `
  -StackName cassandra-dynamodb-week1

# Kiểm toán ngoại tuyến toàn bộ CSV catalog SHA-256, worklog, liên kết và unit test
python tuan_1/scripts/repository_audit.py --check
python -m unittest discover -s tuan_1/tests -v

# Chỉ chạy khi muốn xóa toàn bộ nền tảng Tuần 1 (tự làm rỗng S3 versioned bucket trước khi xóa stack)
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_1\scripts\cleanup.ps1 `
  -Region us-east-1 `
  -StackName cassandra-dynamodb-week1 `
  -ConfirmCleanup
```

## Definition of Done (Tiêu chí hoàn thành Tuần 1)

- [x] Nghiên cứu đầy đủ dịch vụ bắt buộc (EC2, EBS gp3, VPC, IAM `LabRole`, S3, CloudWatch, Cassandra `RF=3`, DynamoDB) và công bố rõ phạm vi hỗ trợ AI.
- [x] Kiến trúc 3 AZ và mô hình dữ liệu theo truy vấn (`cassandra-schema.cql`, `dynamodb-eventlog-schema.json`) đã khóa, tổng tài nguyên dự kiến `8/8 vCPU` và `98/100 GiB EBS`.
- [x] IaC không tạo IAM user/role mới; Security Groups không có bất kỳ rule `0.0.0.0/0` nào (`SSH`/`CQL`/`Internode` cô lập hoàn toàn).
- [x] S3 Evidence Bucket bật `AES256`, `Versioning`, `Block Public Access 4/4`, `BucketOwnerEnforced`, `HTTPS-only` và Lifecycle; đã kiểm thử tải và đối chiếu `SHA-256` cho 3 đối tượng.
- [x] Mọi tài nguyên hỗ trợ tag mang đồng nhất 6 thẻ chuẩn với `Owner=24110345-24110348` (`12/12 PASS`).
- [x] `week1-live-verification.json` (`14/14 PASS`) và `week1-s3-cw-evidence.json` (`16/16 PASS`) đã xác thực thực tế trên AWS mà không chứa bất kỳ khóa bí mật nào.
- [x] Hai sinh viên Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) đã ghi nhận đầy đủ phân công và `18,5 giờ` công trong worklog cùng bộ báo cáo học thuật trên GitHub.

## Các tài liệu báo cáo và nộp bài

[Báo cáo chi tiết 5 chương trên GitHub](docs/FINAL_REPORT.md) · [Báo cáo tổng hợp đồ án](../BAO_CAO.md) · [Danh mục CSV & SHA-256](../docs/csv_catalog.csv) · [Danh mục minh chứng](../docs/EVIDENCE_INDEX.md)

## Liên kết minh chứng để sao chép

- **Báo cáo đầy đủ 5 chương và hồ sơ Tuần 1:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md).

- **Báo cáo tổng hợp toàn dự án (`BAO_CAO.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md).

- **Sáu bảng CSV kiểm chứng trực tiếp AWS và mô hình định lượng:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348).

- **Sáu biểu đồ phân tích Tuần 1 và bản chụp CLI xác thực:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts).

- **Template CloudFormation 19 tài nguyên và lược đồ CQL / DynamoDB:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure).

- **Nhật ký và phân công Tuần 1 (18,5 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md).

- **Commit `e81b8e8`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344) — `feat(database): add query-driven cassandra and dynamodb schemas`

- **Commit `fa6cc2e`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b) — `feat(aws): update week 1 stack for team tags and live verification`

- **Commit `8eab823`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27) — `docs: rewrite readme, week 1 report, and team evidence catalog`

Danh mục tổng hợp toàn bộ đường dẫn minh chứng của dự án: [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/EVIDENCE_INDEX.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/EVIDENCE_INDEX.md).
