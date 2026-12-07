# Minh chứng Tuần 1

Thư mục này giữ các đầu ra đã đọc lại từ AWS sau triển khai. Tệp
`week1-live-verification.json` do `tuan_1/scripts/verify.ps1` tạo và chỉ chứa
metadata tài nguyên, trạng thái kiểm tra, ARN không bí mật và CloudFormation
outputs. Không lưu access key, secret key hay session token trong repository.

Một kết quả hợp lệ phải có:

- `stackStatus` là `CREATE_COMPLETE` hoặc `UPDATE_COMPLETE`;
- ba subnet nằm ở ba Availability Zone;
- không có inbound rule từ `0.0.0.0/0`;
- bucket bật AES256, versioning và đủ bốn S3 Block Public Access controls;
- S3 gateway endpoint ở trạng thái `available`;
- `LabInstanceProfile` chứa `LabRole` có sẵn của Learner Lab.
