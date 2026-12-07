# Thư mục kết quả kiểm chứng và biểu đồ Tuần 1

Thư mục này lưu giữ các bản ghi trạng thái đọc trực tiếp từ AWS Learner Lab (`Account 263713650682`, vùng `us-east-1`) và bộ 6 biểu đồ phân tích PNG được dựng tự động từ [6 bảng dữ liệu CSV](../docs/Bao_cao_tuan_1_CSV_24110345_24110348/).

| Tệp / Thư mục | Vai trò và cách tạo |
| --- | --- |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Bản tóm tắt định danh tài nguyên thực tế và trạng thái 16/16 phép kiểm chứng |
| [week1-live-verification.json](week1-live-verification.json) | Đầu ra của `tuan_1/scripts/verify.ps1` (14 phép kiểm tra AWS CLI trên 19 tài nguyên CloudFormation) |
| [week1-s3-cw-evidence.json](week1-s3-cw-evidence.json) | Đầu ra của `tuan_1/scripts/collect_week1_evidence.py` (kiểm thử E2E ghi/đọc 3 đối tượng S3 đối chiếu SHA-256, CloudWatch Logs và Cost Explorer) |
| [charts/](charts/) | Sáu biểu đồ PNG độ phân giải 180 DPI cùng [week1_chart_manifest.json](charts/week1_chart_manifest.json) truy vết tệp CSV nguồn và mã băm `SHA-256` |

## Nguyên tắc an toàn bảo mật cho tệp minh chứng

- Chỉ ghi nhận các định danh hạ tầng không bí mật (`Account ID`, `Stack ID`, `VPC/Subnet/SG/Endpoint ID`, `Role ARN`, `VersionId`, `SHA-256` và mốc thời gian).
- Tuyệt đối không ghi khóa truy cập tạm thời của phiên Learner Lab vào bất kỳ tệp kết quả nào. Công cụ `python tuan_1/scripts/repository_audit.py --check` tự động quét toàn bộ kho mã nguồn trước mỗi lần commit và trên GitHub Actions CI.
