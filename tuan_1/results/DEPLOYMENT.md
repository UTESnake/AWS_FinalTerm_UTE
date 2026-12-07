# Kết quả triển khai nền tảng Tuần 1

Stack `cassandra-dynamodb-week1` đã được triển khai thực tế tại `us-east-1` và đạt `CREATE_COMPLETE` lúc kiểm chứng `2026-12-07T12:44:44Z`.

| Hạng mục | Kết quả đọc lại từ AWS |
| --- | --- |
| CloudFormation resources | 19/19 `CREATE_COMPLETE` |
| Verification checks | 12/12 pass |
| VPC | `vpc-0e07c466dca9165bd` |
| Subnets | `subnet-075a398a651817ae8`, `subnet-0742aa160cd819ebc`, `subnet-0078f0e6acb111a18` |
| Availability Zones | `us-east-1a`, `us-east-1b`, `us-east-1c` |
| S3 evidence bucket | `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` |
| S3 policy status | `IsPublic=false` |
| IAM | `LabInstanceProfile` chứa `LabRole` |

Các kiểm tra xác nhận VPC/tag, ba subnet ở ba AZ, CQL 9042 chỉ nhận từ application security group, không có public inbound, S3 AES256/versioning/Block Public Access, S3 Gateway Endpoint hoạt động và đúng IAM resource của Learner Lab.

Dữ liệu máy đọc được đầy đủ nằm trong [week1-live-verification.json](week1-live-verification.json). Tệp này không chứa access key, secret key hoặc session token.
