# Nhật ký công việc Tuần 1

**Học phần:** Điện toán đám mây — Cloud Computing Đợt 2, HK1 năm học 2026–2027  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (Group: Databases)

| Thành viên | Phụ trách chính | Phần phối hợp | Tổng giờ Tuần 1 |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy** — `24110345` | Hạ tầng CloudFormation IaC (VPC 3 AZ, IGW, Security Groups, S3 Evidence Bucket, S3 Gateway Endpoint, CloudWatch Log Group), IAM `LabRole`/`LabInstanceProfile`, thẻ Tag và script `deploy.ps1`/`verify.ps1`/`cleanup.ps1` | Kiến trúc tổng thể, ranh giới quota, kiểm chứng trực tiếp trên AWS Learner Lab và báo cáo | **9,5** |
| **Phạm Uyên Thư** — `24110348` | Nghiên cứu Cassandra RF=3, Consistency Level (`ONE`/`QUORUM`/`ALL`), DynamoDB Read Consistency, mô hình dữ liệu event-log theo truy vấn (CQL & PK/SK), ma trận thực nghiệm CAP, FinOps, bộ 6 CSV, 6 biểu đồ và báo cáo | Kiến trúc tổng thể, câu hỏi nghiên cứu (RQ1–RQ3), đối chiếu số liệu minh chứng và hồ sơ nộp | **9,0** |

**Tổng thời gian của nhóm trong Tuần 1: 18,5 giờ** (đáp ứng yêu cầu tối thiểu 8 giờ/sinh viên/tuần). Số giờ và phân công được nhóm thống nhất ghi nhận; Bảng 2.1 và mục 2.1 trong báo cáo dùng cùng thông tin này.

## Sản phẩm và nguồn đối chiếu

- [Báo cáo chi tiết 5 chương (FINAL_REPORT.md)](FINAL_REPORT.md) và [Báo cáo tổng hợp (BAO_CAO.md)](../../BAO_CAO.md): đầy đủ 5 chương học thuật, sơ đồ kiến trúc, 6 biểu đồ định lượng, công bố sử dụng AI và danh mục minh chứng.
- [Sáu tệp CSV Tuần 1](Bao_cao_tuan_1_CSV_24110345_24110348/) và [Danh mục SHA-256](../../docs/csv_catalog.csv): toàn bộ 19 tài nguyên CloudFormation, 16 phép kiểm chứng trực tiếp, ma trận 12 phạm vi tag, phân bổ quota 8 vCPU / 98 GiB EBS, ma trận Quorum RF=3 và phân tích chi phí phiên Lab.
- [Nhật ký CSV Tuần 1](../worklog.csv) và [CSV toàn khóa](../../worklog.csv): lưu tổng giờ theo sinh viên, vai trò và đường dẫn sản phẩm kiểm chứng.
- [Kiến trúc hệ thống](../../docs/architecture.md) và [Mô hình dữ liệu & CAP](../../docs/data-modeling-and-cap.md): phân tách rõ nền tảng đã dựng trong Tuần 1 và cụm thực nghiệm Tuần 2–4.
- [Minh chứng kiểm chứng trực tiếp AWS](../results/week1-live-verification.json) và [Minh chứng S3 SHA-256 & CloudWatch Logs](../results/week1-s3-cw-evidence.json): kết quả đọc lại từ tài khoản Learner Lab `263713650682` tại `us-east-1`.

## Các đầu việc đã ghi nhận trong Tuần 1

| Mã | Đầu việc | Người phụ trách | Giờ | Sản phẩm kiểm chứng |
| --- | --- | --- | ---: | --- |
| W1-01 | Nghiên cứu dịch vụ EC2, EBS gp3, VPC, IAM `LabRole`/`LabInstanceProfile`, S3 và CloudWatch | Huỳnh Hồng Thủy | 2,5 | [FINAL_REPORT.md](FINAL_REPORT.md) |
| W1-02 | Thiết kế mạng VPC `10.20.0.0/16` 3 AZ, Security Groups cô lập cổng `9042`/`7000–7001` và viết CloudFormation 19 tài nguyên | Huỳnh Hồng Thủy | 3,5 | [week1-foundation.yaml](../infrastructure/week1-foundation.yaml) |
| W1-03 | Xây dựng script `deploy.ps1`, `verify.ps1`, `cleanup.ps1`, triển khai và kiểm chứng live 16/16 check trên `us-east-1` | Huỳnh Hồng Thủy | 2,5 | [scripts/](../scripts/) · [week1-live-verification.json](../results/week1-live-verification.json) |
| W1-04 | Nghiên cứu Apache Cassandra (RF=3, `NetworkTopologyStrategy`, CL `ONE`/`QUORUM`/`ALL`, `cassandra-stress`) đối sánh ScyllaDB và DynamoDB | Phạm Uyên Thư | 2,5 | [FINAL_REPORT.md](FINAL_REPORT.md) · [data-modeling-and-cap.md](../../docs/data-modeling-and-cap.md) |
| W1-05 | Thiết kế mô hình dữ liệu event-log theo truy vấn (AP1–AP4), lược đồ CQL và khóa `pk`/`sk` của DynamoDB | Phạm Uyên Thư | 2,5 | [cassandra-schema.cql](../infrastructure/cassandra-schema.cql) · [dynamodb-eventlog-schema.json](../infrastructure/dynamodb-eventlog-schema.json) |
| W1-06 | Xây dựng ma trận thực nghiệm CAP khi tắt 1 node, mô hình FinOps, xuất 6 CSV và 6 biểu đồ PNG | Phạm Uyên Thư | 2,5 | [Bao_cao_tuan_1_CSV_24110345_24110348/](Bao_cao_tuan_1_CSV_24110345_24110348/) · [charts/](../results/charts/) |
| W1-07 | Phối hợp vẽ sơ đồ kiến trúc, đối chiếu số liệu, công bố phạm vi hỗ trợ AI và hoàn thiện báo cáo Markdown trên GitHub | Cả hai sinh viên (Thủy 1,0h; Thư 1,5h) | 2,5 | [architecture.png](../../docs/architecture.png) · [FINAL_REPORT.md](FINAL_REPORT.md) · [BAO_CAO.md](../../BAO_CAO.md) |

## Công bố minh bạch việc sử dụng công cụ AI (LLM Disclosure)

Theo đúng quy định học phần:
- **Phần có hỗ trợ AI (LLM):** Gợi ý khung cấu trúc CloudFormation YAML, chuẩn hóa cú pháp PowerShell/Python Boto3 để xuất bảng kiểm chứng JSON/CSV, dựng biểu đồ Matplotlib từ dữ liệu CSV thực tế và rà soát trình bày tài liệu học thuật.
- **Phần do sinh viên trực tiếp quyết định, vận hành và chịu trách nhiệm giải trình vấn đáp:** Khởi tạo phiên AWS Academy Learner Lab (`Account 263713650682`, `us-east-1`), lựa chọn thiết kế mạng 3 Availability Zone không dùng NAT Gateway để tiết kiệm chi phí, khóa ngân sách tài nguyên `3 × t3.large + 1 × t3.medium = 8 vCPU / 98 GiB EBS gp3`, thiết kế khóa phân vùng ngày tránh wide-partition hotspot, chạy lệnh triển khai/kiểm chứng thực tế trên AWS và kiểm tra an toàn bảo mật (không rò rỉ khóa truy cập, không mở cổng công khai `0.0.0.0/0`).
