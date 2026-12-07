BỘ DỮ LIỆU CSV KIỂM CHỨNG VÀ PHÂN TÍCH ĐỊNH LƯỢNG TUẦN 1
Đề tài: Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (Group: Databases)
Sinh viên thực hiện: Huỳnh Hồng Thủy (24110345) và Phạm Uyên Thư (24110348)
Giảng viên hướng dẫn: ThS. Huỳnh Xuân Phụng
Mốc thu thập trực tiếp trên AWS Learner Lab: 2026-12-07T13:26:07Z (Account 263713650682, Region us-east-1)

Danh sách 6 tệp CSV:
1. cfn_stack_resources.csv: Toàn bộ 19 tài nguyên CloudFormation thực tế của stack cassandra-dynamodb-week1.
2. live_security_and_network_checks.csv: 16 phép kiểm chứng mạng, bảo mật, IAM, S3 SHA-256 và CloudWatch Logs cùng độ trễ API (ms).
3. tag_compliance_audit.csv: Đối chiếu 6 thẻ tag chuẩn (Name, Project, Owner=24110345-24110348, Environment, Course, ManagedBy) trên 12 phạm vi.
4. resource_quota_and_capacity.csv: Phân bổ vCPU, RAM, EBS gp3 của cụm 3x t3.large + 1x t3.medium đối chiếu trần 8 vCPU / 100 GiB EBS.
5. consistency_quorum_matrix.csv: Mô hình toán học Quorum W+R>N cho Cassandra RF=3 (3/3, 2/3, 1/3 node) và DynamoDB Eventual/Strong Read.
6. session_cost_projection.csv: Phân tích FinOps chi phí theo phiên Lab tại us-east-1, chứng minh quy tắc Stop/Terminate cuối phiên.
