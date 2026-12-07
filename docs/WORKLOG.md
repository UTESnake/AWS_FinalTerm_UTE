# Nhật ký công việc và phân công toàn dự án

**Học phần:** Điện toán đám mây — Cloud Computing Đợt 2, HK1 năm học 2026–2027  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Đề tài:** 3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB (Group: Databases)  
**Kho mã nguồn:** [https://github.com/UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE)

## 1. Bảng tổng hợp giờ công theo tuần

| Sinh viên | MSSV | Vai trò chuyên môn chính | Tuần 1 | Tuần 2 (Kế hoạch) | Tuần 3 (Kế hoạch) | Tuần 4 (Kế hoạch) | Tổng đã xác nhận |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Huỳnh Hồng Thủy** | `24110345` | CloudFormation IaC, VPC 3 AZ, Security Groups, S3/CloudWatch, IAM `LabRole`/`LabInstanceProfile`, vận hành EC2/SSM | **9,5 giờ** | ≥ 8,0 giờ | ≥ 8,0 giờ | ≥ 8,0 giờ | **9,5 giờ** |
| **Phạm Uyên Thư** | `24110348` | Kiến trúc dữ liệu Cassandra/DynamoDB, CQL & PK/SK schema, benchmark `cassandra-stress`, phân tích CAP/FinOps, biểu đồ & báo cáo | **9,0 giờ** | ≥ 8,0 giờ | ≥ 8,0 giờ | ≥ 8,0 giờ | **9,0 giờ** |
| **Toàn nhóm** | — | Thiết kế kiến trúc, tích hợp kiểm chứng AWS và hoàn thiện hồ sơ bảo vệ | **18,5 giờ** | ≥ 16,0 giờ | ≥ 16,0 giờ | ≥ 16,0 giờ | **18,5 giờ** |

Nguồn dữ liệu máy đọc được: [worklog.csv](../worklog.csv) và [tuan_1/worklog.csv](../tuan_1/worklog.csv). Công cụ kiểm toán tự động [repository_audit.py](../tuan_1/scripts/repository_audit.py) đối chiếu tổng giờ công của từng thành viên đạt ngưỡng tối thiểu `≥ 8,0 giờ/tuần` và xác minh toàn bộ đường dẫn minh chứng đều tồn tại trong repository.

## 2. Truy vết sản phẩm theo thành viên trong Tuần 1

| Thành viên | Sản phẩm chính đã bàn giao | Tệp đối chiếu trong repository |
| --- | --- | --- |
| **Huỳnh Hồng Thủy (`24110345`)** | Template CloudFormation 19 tài nguyên, quy ước 6 thẻ tag (`Owner=24110345-24110348`), script triển khai/kiểm chứng/thu hồi và JSON đọc lại trực tiếp từ AWS `us-east-1` | [week1-foundation.yaml](../tuan_1/infrastructure/week1-foundation.yaml) · [deploy.ps1](../tuan_1/scripts/deploy.ps1) · [verify.ps1](../tuan_1/scripts/verify.ps1) · [cleanup.ps1](../tuan_1/scripts/cleanup.ps1) · [week1-live-verification.json](../tuan_1/results/week1-live-verification.json) |
| **Phạm Uyên Thư (`24110348`)** | Lược đồ Cassandra CQL (`RF=3`, `TimeWindowCompactionStrategy`), thiết kế bảng DynamoDB (`pk`/`sk`), ma trận Quorum CAP, mô hình FinOps, 6 bảng CSV, 6 biểu đồ PNG và báo cáo học thuật | [cassandra-schema.cql](../tuan_1/infrastructure/cassandra-schema.cql) · [dynamodb-eventlog-schema.json](../tuan_1/infrastructure/dynamodb-eventlog-schema.json) · [6 tệp CSV](../tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) · [6 biểu đồ PNG](../tuan_1/results/charts/) · [FINAL_REPORT.md](../tuan_1/docs/FINAL_REPORT.md) |
| **Cả hai sinh viên** | Sơ đồ kiến trúc, báo cáo học thuật trên GitHub (`BAO_CAO.md`, `FINAL_REPORT.md`), kiểm chứng S3 SHA-256 & CloudWatch Logs và bộ kiểm thử tự động | [architecture.png](architecture.png) · [BAO_CAO.md](../BAO_CAO.md) · [FINAL_REPORT.md](../tuan_1/docs/FINAL_REPORT.md) · [csv_catalog.csv](csv_catalog.csv) |

## 3. Minh bạch phạm vi hỗ trợ của AI và chuẩn bị vấn đáp

- **Nguyên tắc:** Mọi tài nguyên hạ tầng trong báo cáo đều được triển khai và đọc lại trực tiếp từ tài khoản AWS Academy Learner Lab `263713650682` tại vùng `us-east-1`. Không có số liệu benchmark giả lập nào được trình bày như kết quả đo của cụm EC2 khi cụm chưa được bật ở Tuần 1.
- **Phạm vi AI hỗ trợ:** Sinh mã khung IaC/script kiểm toán, định dạng biểu đồ Matplotlib từ dữ liệu CSV nguồn và kiểm tra chính tả/cấu trúc báo cáo Markdown.
- **Trách nhiệm giải trình khi vấn đáp:** Cả hai thành viên nắm vững cơ chế định tuyến VPC 3 AZ, lý do dùng S3 Gateway Endpoint thay NAT Gateway, nguyên lý token ring / `NetworkTopologyStrategy` / Quorum `W + R > N` trong Apache Cassandra, sự khác biệt với cơ chế đọc nhất quán của Amazon DynamoDB, và quy trình thu hồi tài nguyên cuối phiên Lab.
