# Kết quả triển khai và kiểm chứng trực tiếp Tuần 1 trên AWS

Stack CloudFormation `cassandra-dynamodb-week1` đã được triển khai và cập nhật thực tế tại vùng `us-east-1` trên tài khoản AWS Academy Learner Lab **`263713650682`**, đạt trạng thái **`UPDATE_COMPLETE`** tại mốc kiểm chứng `2026-12-07T13:26:07Z` (`20:26:07 UTC+7`).

| Hạng mục kiểm chứng | Kết quả đọc lại trực tiếp từ AWS |
| --- | --- |
| **Tài khoản & Vùng** | Account `263713650682` · Region `us-east-1` (`voclabs/user5661052=24110345@student.hcmute.edu.vn`) |
| **CloudFormation Resources** | **19/19** `UPDATE_COMPLETE` / `CREATE_COMPLETE` |
| **Thẻ Tag quản trị nhóm** | **12/12** phạm vi mang đủ 6 thẻ chuẩn (`Project=cassandra-dynamodb-lab`, `Owner=24110345-24110348`) |
| **Kiểm chứng CLI (`verify.ps1`)** | **14/14 PASS** ([week1-live-verification.json](week1-live-verification.json)) |
| **Kiểm chứng E2E Boto3** | **16/16 PASS** ([week1-s3-cw-evidence.json](week1-s3-cw-evidence.json)) |
| **VPC & Subnets (3 AZ)** | `vpc-0e07c466dca9165bd` (`10.20.0.0/16`) → `subnet-075a398a651817ae8` (`us-east-1a`), `subnet-0742aa160cd819ebc` (`us-east-1b`), `subnet-0078f0e6acb111a18` (`us-east-1c`) |
| **Cô lập Security Groups** | `sg-016c740b1b99c1cf3` (CQL `9042` từ `sg-04925539a7da21b24`, Internode `7000–7001` tự tham chiếu); **0 rule `0.0.0.0/0`** |
| **S3 Gateway VPC Endpoint** | `vpce-0539a85af3fbccb7a` (`State=available`, $0,00/giờ) |
| **S3 Evidence Bucket** | `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` (`AES256`, `Versioning=Enabled`, `BPA=4/4`, `IsPublic=false`, `BucketOwnerEnforced`) |
| **Kiểm thử S3 SHA-256 hai chiều** | **3/3 đối tượng** (`3.856 byte`) tải lên và đọc lại khớp mã băm `SHA-256` tuyệt đối |
| **CloudWatch Log Group** | `/aws/cassandra-dynamodb/cassandra-dynamodb-lab` (`RetentionInDays=7`, stream `week1-foundation-verification` đã xác thực ghi/đọc) |
| **IAM Learner Lab** | `LabInstanceProfile` liên kết đúng `LabRole` (`0` IAM user/role mới được tạo) |
| **Chi phí & Compute Tuần 1** | **`0` máy EC2**, AWS Cost Explorer ghi nhận **`0,00 USD`** |

![Bản chụp minh chứng thực thi CLI trực tiếp trên AWS](charts/06_cli_live_evidence_snapshot.png)

Toàn bộ tệp JSON và CSV kết quả đã được kiểm toán tự động để bảo đảm **không chứa** `aws_access_key_id`, `aws_secret_access_key` hay `aws_session_token`.
