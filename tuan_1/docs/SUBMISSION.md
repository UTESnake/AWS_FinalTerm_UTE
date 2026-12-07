# Nội dung nộp Tuần 1

## Tóm tắt

Tuần 1 của đề tài “3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB” đã hoàn thành phần nghiên cứu dịch vụ, kiến trúc, mô hình dữ liệu theo truy vấn, câu hỏi nghiên cứu và nền tảng AWS bằng CloudFormation. Kiến trúc mục tiêu dùng ba Cassandra node `t3.large` ở ba Availability Zone và một driver `t3.medium`, tổng 8 vCPU và 98 GiB EBS, đáp ứng giới hạn đề tài. Keyspace dự kiến dùng `NetworkTopologyStrategy`, RF=3; thí nghiệm Tuần 4 đo `ONE`, `QUORUM`, `ALL` ở trạng thái 3/3 và 2/3 node, đối chiếu với DynamoDB bằng cùng event workload và SLO.

CloudFormation Tuần 1 tạo VPC, ba subnet, Internet Gateway, route table, security groups, S3 Gateway Endpoint, bucket evidence private/mã hóa/versioned/HTTPS-only và CloudWatch Log Group. Template không tạo IAM mới, EC2 hoặc DynamoDB; script xác nhận `LabRole` và `LabInstanceProfile` do Learner Lab cung cấp. Toàn bộ tài nguyên hỗ trợ tag dùng `Project`, `Owner`, `Environment`, `Course`, `ManagedBy` và `Name`.

## Liên kết sản phẩm

- Repository: <https://github.com/UTESnake/AWS_FinalTerm_UTE>
- README tổng quan: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/README.md>
- Trang Tuần 1: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/README.md>
- Báo cáo kỹ thuật: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md>
- Sơ đồ kiến trúc: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/architecture.md>
- CloudFormation: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/infrastructure/week1-foundation.yaml>
- Script deploy: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/scripts/deploy.ps1>
- Script verify: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/scripts/verify.ps1>
- Minh chứng live: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/results/week1-live-verification.json>
- Worklog: <https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md>

## Lưu ý trước khi gửi

- Chỉ giữ liên kết “Minh chứng live” khi tệp đã được tạo và mọi check đều pass.
- Cập nhật họ tên/số giờ thật trong worklog.
- Không dán AWS access key, secret key hoặc session token vào nội dung nộp.
