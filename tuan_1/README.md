# Tuần 1 — nghiên cứu, kiến trúc và nền tảng AWS

Tuần 1 tạo một nền tảng có thể kiểm chứng nhưng chưa khởi chạy cụm Cassandra tính phí. Mục tiêu là khóa các quyết định kiến trúc, chuẩn bị IaC và chứng minh tài khoản Learner Lab có thể tạo đúng VPC/S3/CloudWatch với `LabRole`/`LabInstanceProfile` có sẵn.

## Sản phẩm bàn giao

| Sản phẩm | Đường dẫn | Tiêu chí hoàn thành |
| --- | --- | --- |
| Báo cáo nghiên cứu | [docs/FINAL_REPORT.md](docs/FINAL_REPORT.md) | Có dịch vụ, trade-off, mô hình dữ liệu, RQ, phương pháp và kế hoạch |
| Sơ đồ kiến trúc | [docs/architecture.md](docs/architecture.md) | Có AWS boundary, VPC, 3 AZ, Cassandra, DynamoDB, S3, CloudWatch và luồng dữ liệu |
| Hạ tầng dưới dạng mã | [infrastructure/week1-foundation.yaml](infrastructure/week1-foundation.yaml) | CloudFormation tạo lại được và mọi tài nguyên hỗ trợ tag đều có tag chuẩn |
| Tự động triển khai | [scripts/deploy.ps1](scripts/deploy.ps1) | Xác minh session/IAM, validate, deploy và gọi verify |
| Tự động kiểm chứng | [scripts/verify.ps1](scripts/verify.ps1) | Đọc lại AWS, tạo JSON evidence và trả mã lỗi khi check thất bại |
| Quản lý cuối phiên | [scripts/cleanup.ps1](scripts/cleanup.ps1) | Có cờ xác nhận, làm rỗng bucket versioned và xóa stack |
| Nhật ký | [docs/WORKLOG.md](docs/WORKLOG.md) | Đủ 8 giờ dự kiến và có cột để sinh viên xác nhận |
| Nội dung nộp | [docs/SUBMISSION.md](docs/SUBMISSION.md) | Tóm tắt ngắn, liên kết trực tiếp tới sản phẩm |

## Tài nguyên CloudFormation của Tuần 1

- VPC `10.20.0.0/16`, bật DNS.
- Ba subnet `10.20.10.0/24`, `10.20.20.0/24`, `10.20.30.0/24` ở ba AZ.
- Internet Gateway, route table và default route phục vụ cài đặt package ở Tuần 2.
- Cassandra security group: chỉ internode từ chính group và CQL 9042 từ application group.
- Application security group: không có inbound rule.
- S3 evidence bucket: AES256, versioning, BucketOwnerEnforced, Block Public Access, HTTPS-only và lifecycle cho multipart/noncurrent versions.
- S3 Gateway Endpoint để đường truy cập S3 không bắt buộc qua public Internet.
- CloudWatch Log Group retention 7 ngày.

Stack không tạo IAM, EC2 hoặc DynamoDB. Script chỉ kiểm tra `LabRole` và `LabInstanceProfile` do Learner Lab quản lý.

## Chạy triển khai

Từ thư mục gốc repository:

```powershell
aws sts get-caller-identity --region us-east-1
.\tuan_1\scripts\deploy.ps1 `
  -Region us-east-1 `
  -ProjectName cassandra-dynamodb-lab `
  -Owner 24110345 `
  -StackName cassandra-dynamodb-week1
```

Lệnh idempotent: chạy lại sẽ tạo change set và update stack; nếu không có thay đổi thì kết thúc thành công.

## Kiểm chứng độc lập

```powershell
.\tuan_1\scripts\verify.ps1 `
  -Region us-east-1 `
  -StackName cassandra-dynamodb-week1
```

Kết quả mặc định: `tuan_1/results/week1-live-verification.json`. Tệp không chứa secret. Trước khi commit, kiểm tra:

```powershell
git diff -- tuan_1/results/week1-live-verification.json
git grep -n -E "(aws_access_key_id|aws_secret_access_key|aws_session_token)"
```

Lệnh `git grep` không được trả về credentials. Các tên biến trong tài liệu kiểm tra bảo mật có thể xuất hiện, nhưng không được có giá trị.

## Thu hồi tài nguyên

Chỉ chạy khi muốn xóa toàn bộ nền tảng Tuần 1:

```powershell
.\tuan_1\scripts\cleanup.ps1 `
  -Region us-east-1 `
  -StackName cassandra-dynamodb-week1 `
  -ConfirmCleanup
```

Vì bucket bật versioning, xóa object hiện hành chưa đủ. Script xóa cả versions/delete markers trước khi yêu cầu CloudFormation xóa stack.

## Definition of Done

- [x] Kiến trúc và mô hình dữ liệu đã được ghi thành tài liệu.
- [x] Tổng tài nguyên Tuần 2 dự kiến không vượt 8 vCPU, 9 EC2 hoặc 100 GiB EBS.
- [x] IaC không tạo IAM user/role và chỉ tham chiếu tài nguyên Lab có sẵn.
- [x] Không có SSH/CQL/Cassandra internode public ingress.
- [x] S3 có encryption, versioning, BPA, HTTPS-only và lifecycle.
- [x] Mọi tài nguyên hỗ trợ tag có bộ tag thống nhất.
- [x] Có script deploy, verify và cleanup.
- [ ] `week1-live-verification.json` có tất cả check `passed: true` sau phiên deploy.
- [ ] Sinh viên xác nhận tên và số giờ thực tế trong worklog trước khi nộp.

## Chuyển giao sang Tuần 2

Tuần 2 dùng outputs của stack để tạo ba node `t3.large` và một driver `t3.medium`. Mỗi EC2 gắn `LabInstanceProfile`, bắt buộc IMDSv2, dùng EBS gp3 mã hóa và nhận tag chuẩn. Các node không nhận SSH public; quản trị qua Systems Manager. Cassandra sẽ dùng RF=3, `NetworkTopologyStrategy`, workload event-log và cùng tập dữ liệu với bảng DynamoDB.
