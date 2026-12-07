# Hướng dẫn đọc mã nguồn và giải trình cấu hình khi bảo vệ vấn đáp

Theo quy định học phần, sinh viên được phép sử dụng AI/LLM để hỗ trợ sinh mã và gỡ lỗi, nhưng **phải hiểu và giải thích được mọi cấu hình, quyết định thiết kế và dòng mã khi kiểm tra vấn đáp**. Tài liệu này hướng dẫn thứ tự đọc mã nguồn và tóm tắt cơ chế hoạt động cốt lõi của từng tệp.

## 1. Thứ tự đọc mã nguồn được khuyến nghị

1. **Hạ tầng nền tảng CloudFormation — [week1-foundation.yaml](../tuan_1/infrastructure/week1-foundation.yaml):**
   - `Parameters`: khóa vùng hợp lệ, định dạng `ProjectName`, `Owner` (`24110345-24110348`) và nhận tên `LabRole` / `LabInstanceProfile` sẵn có mà **không khai báo bất kỳ tài nguyên `AWS::IAM::*` nào** (tuân thủ nghiêm ngặt hạn chế quyền IAM của AWS Learner Lab).
   - `ProjectVpc` (`10.20.0.0/16`) + `PublicSubnetA/B/C` (`10.20.10.0/24`, `10.20.20.0/24`, `10.20.30.0/24`): sử dụng hàm nội tại `!Select [0..2, !GetAZs '']` để tự động rải 3 subnet vào 3 Availability Zone độc lập (`us-east-1a`, `us-east-1b`, `us-east-1c`), làm cơ sở vật lý cho `RF = 3`.
   - `CassandraSecurityGroup` & `ApplicationSecurityGroup`: tách rule ingress thành `AWS::EC2::SecurityGroupIngress` riêng (`CassandraInternodeIngress` cho TCP `7000–7001` tự tham chiếu và `CassandraCqlIngress` cho TCP `9042` chỉ từ `ApplicationSecurityGroup`) để tránh chu trình phụ thuộc (circular dependency) và tuyệt đối không mở `0.0.0.0/0`.
   - `EvidenceBucket` & `EvidenceBucketPolicy`: bật đồng thời 5 lớp bảo vệ: mã hóa `AES256`, `Versioning=Enabled`, `BucketOwnerEnforced`, 4 cờ `PublicAccessBlockConfiguration=true`, và câu lệnh `DenyInsecureTransport` từ chối mọi request có `aws:SecureTransport=false` (chặn HTTP thường). Hai quy tắc `LifecycleConfiguration` tự hủy multipart dở dang sau 7 ngày và xóa phiên bản cũ sau 30 ngày.
   - `S3GatewayEndpoint`: loại `Gateway` gắn thẳng vào `PublicRouteTable`, chèn prefix list của S3 để EC2 đọc/ghi minh chứng nội bộ không tốn phí theo giờ.

2. **Lược đồ dữ liệu mục tiêu — [cassandra-schema.cql](../tuan_1/infrastructure/cassandra-schema.cql) và [dynamodb-eventlog-schema.json](../tuan_1/infrastructure/dynamodb-eventlog-schema.json):**
   - Giải thích vì sao khóa phân vùng ghép `((tenant_id, stream_id, event_date))` ngăn chặn phân vùng phình vô hạn theo thời gian, và vì sao `WITH CLUSTERING ORDER BY (event_time DESC, event_id DESC)` cho phép lấy `N` sự kiện mới nhất mà không phải quét/sắp xếp trong bộ nhớ.
   - Đối chiếu cách ghép chuỗi `pk = TENANT#<tenant>#STREAM#<stream>#DATE#<YYYY-MM-DD>` và `sk = TS#<ISO8601>#EVENT#<uuid>` trên DynamoDB để thực thi `Query` tương đương mà không bao giờ dùng `Scan`.

3. **Tự động hóa PowerShell — [deploy.ps1](../tuan_1/scripts/deploy.ps1), [verify.ps1](../tuan_1/scripts/verify.ps1), [cleanup.ps1](../tuan_1/scripts/cleanup.ps1):**
   - `deploy.ps1`: kiểm tra tiền điều kiện (`sts get-caller-identity`, `iam get-role`, `iam get-instance-profile`, `cloudformation validate-template`) trước khi gọi `cloudformation deploy --no-fail-on-empty-changeset`, giúp lệnh có tính **idempotent** (chạy lặp lại an toàn).
   - `verify.ps1`: truy vấn độc lập từng dịch vụ EC2, S3, CloudWatch Logs và IAM, đối chiếu 14 bất biến kỹ thuật, chỉ ghi ARN/ID công khai vào JSON và trả mã thoát khác 0 nếu có bất kỳ phép kiểm tra nào thất bại.
   - `cleanup.ps1`: xử lý đặc thù của S3 Versioning bằng cách lặp xóa toàn bộ `Versions` và `DeleteMarkers` qua `s3api delete-objects` trước khi xóa stack CloudFormation.

4. **Thu thập minh chứng, biểu đồ và kiểm toán — [collect_week1_evidence.py](../tuan_1/scripts/collect_week1_evidence.py), [generate_week1_charts.py](../tuan_1/scripts/generate_week1_charts.py), [repository_audit.py](../tuan_1/scripts/repository_audit.py):**
   - `collect_week1_evidence.py`: đo thời gian phản hồi thực tế của từng lời gọi AWS API, thực hiện kiểm thử đầu-cuối tải 3 tệp lên S3 rồi tải về đối chiếu mã băm `SHA-256`, ghi sự kiện kiểm chứng vào CloudWatch Logs rồi đọc lại xác nhận, sau đó xuất 6 bảng CSV chuẩn hóa dòng kết thúc LF (`\n`).
   - `generate_week1_charts.py`: đọc trực tiếp 6 bảng CSV để vẽ sơ đồ kiến trúc và 6 biểu đồ PNG kèm tệp `week1_chart_manifest.json` ghi nhận SHA-256 của từng hình, bảo đảm số liệu trên hình khớp tuyệt đối với bảng trong README và báo cáo Markdown.
   - `repository_audit.py` & [test_week1_foundation.py](../tuan_1/tests/test_week1_foundation.py): chốt chặn tự động trên GitHub Actions CI, bảo đảm không có đường dẫn gãy, không lệch SHA-256 CSV, đủ giờ công worklog và không rò rỉ thông tin đăng nhập AWS.
