# Hướng dẫn cài đặt, vận hành và quản lý vòng đời phiên AWS Learner Lab

Tài liệu này mô tả cách vận hành hạ tầng nền tảng Tuần 1 trên **AWS Academy Learner Lab** (`us-east-1`), cách chạy kiểm tra ngoại tuyến từ dữ liệu đã lưu và quy trình bắt buộc cuối mỗi phiên thực hành để bảo toàn ngân sách tín dụng Lab.

## 1. Yêu cầu môi trường

- **Hệ điều hành:** Windows 10/11 (PowerShell 5.1 hoặc PowerShell 7+) hoặc Linux/macOS cho bộ kiểm toán Python.
- **Python:** Phiên bản `3.12+` (cài đặt phụ thuộc qua `python -m pip install -r tuan_1/requirements.txt`).
- **AWS CLI v2:** Chỉ cần khi thực thi triển khai mới, cập nhật stack hoặc thu thập lại trạng thái trực tiếp từ AWS. Các lệnh kiểm toán kho mã nguồn và unit test chạy hoàn toàn ngoại tuyến, không yêu cầu thông tin xác thực AWS.

## 2. Cấu hình phiên tạm thời AWS Learner Lab (ngoài Repository)

1. Mở bảng điều khiển **AWS Academy Learner Lab**, bấm **Start Lab** và đợi biểu tượng chuyển sang màu xanh.
2. Mở mục **AWS Details** → **AWS CLI: Show**, sao chép khối `[default]` (`aws_access_key_id`, `aws_secret_access_key`, `aws_session_token`) vào tệp cục bộ `~/.aws/credentials` (trên Windows: `C:\Users\<User>\.aws\credentials`).
3. **Tuyệt đối không** lưu khóa truy cập vào thư mục repository, biến cứng trong script hay nội dung commit. Tệp `.gitignore` và bộ quét `repository_audit.py` chặn mọi mẫu khóa `ASIA...` / `AKIA...` / `aws_session_token`.
4. Kiểm tra phiên hợp lệ tại vùng `us-east-1`:

```powershell
aws sts get-caller-identity --region us-east-1
```

## 3. Triển khai và kiểm chứng trực tiếp Tuần 1

Từ thư mục gốc `AWS_FinalTerm_UTE`:

```powershell
# Triển khai/cập nhật stack 19 tài nguyên với thẻ Owner của hai thành viên nhóm
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_1\scripts\deploy.ps1 `
  -Region us-east-1 `
  -ProjectName cassandra-dynamodb-lab `
  -Owner 24110345-24110348 `
  -StackName cassandra-dynamodb-week1

# Chạy kiểm chứng độc lập bất kỳ lúc nào (ghi tuan_1/results/week1-live-verification.json)
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_1\scripts\verify.ps1 `
  -Region us-east-1 `
  -StackName cassandra-dynamodb-week1

# Thu thập đầy đủ 6 bảng CSV, kiểm thử ghi/đọc S3 SHA-256 và CloudWatch Logs
python tuan_1/scripts/collect_week1_evidence.py
```

## 4. Kiểm tra ngoại tuyến và tái tạo biểu đồ / báo cáo

```powershell
# Kiểm toán toàn bộ CSV catalog SHA-256, worklog >= 8h/SV, liên kết Markdown và quét bí mật
python tuan_1/scripts/repository_audit.py --check

# Chạy bộ unit test kiểm tra ràng buộc IaC, bảo mật và mô hình Quorum RF=3
python -m unittest discover -s tuan_1/tests -v

# Dựng lại sơ đồ kiến trúc PNG/SVG và 6 biểu đồ phân tích từ bộ 6 CSV đã lưu
python tuan_1/scripts/generate_week1_charts.py
```

## 5. Quy trình quản lý tài nguyên cuối phiên Lab (FinOps Guardrails)

- **Trong Tuần 1:** Stack `cassandra-dynamodb-week1` chỉ tạo VPC, Subnets, Internet Gateway, Route Table, Security Groups, S3 Gateway Endpoint ($0/giờ), S3 Evidence Bucket (3 tệp nhỏ = `3.856 byte`) và CloudWatch Log Group (retention 7 ngày). Không có EC2, EBS, NAT Gateway hay bảng DynamoDB Provisioned nào chạy ngầm; chi phí lũy kế đọc từ AWS Cost Explorer tại mốc kiểm chứng là **0,00 USD**.
- **Từ Tuần 2–4 (khi khởi chạy 3 × `t3.large` + 1 × `t3.medium`):**
  1. Trước khi đóng phiên Learner Lab, bắt buộc **Stop** hoặc **Terminate** toàn bộ 4 máy ảo EC2.
  2. Lưu ý: lệnh **Stop EC2** dừng tính phí vCPU ($0,2912/giờ) nhưng **không xóa 98 GiB EBS gp3** (khoảng $7,84/tháng). Khi đã đẩy toàn bộ kết quả raw benchmark và manifest lên S3 Evidence Bucket, ưu tiên **Terminate** cụm compute để giải phóng cả ổ đĩa EBS theo cờ `DeleteOnTermination=true`.
- **Thu hồi hoàn toàn nền tảng Tuần 1 (chỉ thực hiện khi kết thúc môn học hoặc muốn dựng lại từ đầu):**

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_1\scripts\cleanup.ps1 `
  -Region us-east-1 `
  -StackName cassandra-dynamodb-week1 `
  -ConfirmCleanup
```

Script `cleanup.ps1` yêu cầu cờ `-ConfirmCleanup` tường minh, tự động xóa toàn bộ object versions cùng delete markers trong S3 bucket có bật Versioning rồi mới gửi lệnh `delete-stack` tới CloudFormation.
