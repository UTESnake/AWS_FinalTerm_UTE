# Báo cáo tổng hợp đồ án — Điện toán đám mây (Hồ sơ tiến độ Tuần 1)

**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 năm học 2026–2027)  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Trường:** Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (HCM-UTE) — Khoa Công nghệ Thông tin

**Sinh viên thực hiện:**
- **Huỳnh Hồng Thủy** — MSSV: `24110345`
- **Phạm Uyên Thư** — MSSV: `24110348`

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB — Group: Databases*).  
**Mốc kiểm chứng AWS trực tiếp Tuần 1:** 07/12/2026 (`20:26:07 UTC+7`, Account `263713650682`, Region `us-east-1`).  
**Kho lưu trữ chính:** [https://github.com/UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE).

---

## Tóm tắt điều hành (Executive Summary)

Đồ án nghiên cứu và thực nghiệm bài toán lưu trữ nhật ký sự kiện chịu tải ghi cao (*high-write event-log workload*) trên hai thái cực kiến trúc cơ sở dữ liệu phân tán trên đám mây AWS:
1. **Cụm cơ sở dữ liệu cột rộng tự quản lý trên IaaS:** Ba nút **Apache Cassandra** chạy trên `3 × t3.large` rải đều qua 3 Availability Zone (`us-east-1a`, `us-east-1b`, `us-east-1c`) với `NetworkTopologyStrategy` (`RF = 3`), kết hợp 1 máy phát tải độc lập `t3.medium` (tổng cộng đúng **8 vCPU** và **98 GiB EBS gp3**).
2. **Dịch vụ NoSQL quản lý hoàn toàn (Serverless/Managed):** **Amazon DynamoDB** với khóa phân vùng và khóa sắp xếp (`pk`, `sk`) ánh xạ tương đương 1-1 với bốn mẫu truy vấn (AP1–AP4) của Cassandra, đối chiếu trực tiếp chế độ đọc nhất quán cuối cùng (*Eventual Read*) và đọc nhất quán mạnh (*Strong Read*).

### Kết quả đã hoàn thành và kiểm chứng thực tế trong Tuần 1

- **Hạ tầng dưới dạng mã (CloudFormation IaC):** Đã triển khai stack `cassandra-dynamodb-week1` tại `us-east-1` đạt trạng thái **`UPDATE_COMPLETE` (19/19 tài nguyên)**, không tạo bất kỳ IAM user/role mới nào và xác nhận liên kết `LabRole` → `LabInstanceProfile`.
- **Cô lập mạng & bảo mật đa lớp:** Mạng `VPC 10.20.0.0/16` gồm 3 subnet `/24` trên 3 AZ, Internet Gateway phục vụ cài đặt gói chiều ra, **S3 Gateway VPC Endpoint** miễn phí theo giờ, hai Security Group khóa chặt `CQL 9042` (chỉ từ `Application SG`) và `Internode 7000–7001` (nội bộ `Cassandra SG`), tuyệt đối không mở `0.0.0.0/0`.
- **Kiểm chứng lưu trữ đầu-cuối (S3 SHA-256 & CloudWatch Logs):** Bucket `cassandra-dynamodb-lab-263713650682-us-east-1-evidence` bật `AES256`, `Versioning`, `BPA 4/4`, `BucketOwnerEnforced` và `HTTPS-only`; đã tải lên và tải ngược đối chiếu khớp mã băm `SHA-256` cho 3 tệp cấu hình/lược đồ (`3.856 byte`), đồng thời xác nhận ghi/đọc sự kiện kiểm chứng trên CloudWatch Log Group (retention 7 ngày).
- **Quản trị thẻ Tag & FinOps:** 12/12 phạm vi hỗ trợ tag mang đủ 6 thẻ chuẩn với `Owner=24110345-24110348`. Truy vấn AWS Cost Explorer xác nhận chi phí lũy kế Tuần 1 là **`0,00 USD`** (`0` máy EC2 đang chạy).
- **Hồ sơ học thuật trực tiếp trên GitHub:** Báo cáo 5 chương chi tiết ([FINAL_REPORT.md](tuan_1/docs/FINAL_REPORT.md)), [6 bảng CSV](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) kèm danh mục `SHA-256` ([csv_catalog.csv](docs/csv_catalog.csv)) và [6 biểu đồ PNG](tuan_1/results/charts/).
- **Tổng giờ công Tuần 1 đã xác nhận:** **18,5 giờ** (Huỳnh Hồng Thủy: `9,5 giờ`; Phạm Uyên Thư: `9,0 giờ`).

---

## Kiến trúc tổng thể và lộ trình 4 tuần

![Sơ đồ kiến trúc hệ thống](docs/architecture.png)

*Hình 1. Sơ đồ kiến trúc hệ thống tại vùng `us-east-1` phân tách nền tảng đã dựng ở Tuần 1 (nét liền) và cụm thực nghiệm Tuần 2–4 (nét đứt).*

| Giai đoạn | Trọng tâm kỹ thuật | Trạng thái & Hồ sơ đối chiếu |
| --- | --- | --- |
| **Tuần 1** | Nghiên cứu dịch vụ, thiết kế kiến trúc 3 AZ, khóa mô hình dữ liệu CQL/DynamoDB, dựng nền tảng VPC/IAM/S3/CloudWatch bằng CloudFormation và áp dụng bộ thẻ Tag nhóm | **ĐÃ HOÀN THÀNH (16/16 check PASS)** · [Trang Tuần 1](tuan_1/README.md) · [Báo cáo chi tiết](tuan_1/docs/FINAL_REPORT.md) |
| **Tuần 2** | Khởi tạo `3 × t3.large` (Cassandra `RF=3`) + `1 × t3.medium` (Driver), bảng DynamoDB, ứng dụng ghi event-log và chạy bộ đo cơ sở ở trạng thái 3/3 node khỏe | Đã khóa lược đồ [CQL](tuan_1/infrastructure/cassandra-schema.cql) & [DynamoDB](tuan_1/infrastructure/dynamodb-eventlog-schema.json) |
| **Tuần 3** | Tích hợp CloudWatch Unified Agent & Dashboard, tự động hóa quản trị qua AWS SSM không mở SSH, bảo mật và đóng gói quy trình thu thập bằng chứng lên S3 | Đã dựng sẵn Log Group & S3 Evidence Bucket |
| **Tuần 4** | Thử nghiệm tắt 1 node ở `ONE`/`QUORUM`/`ALL` (≥ 3 lượt/kịch bản), đối sánh toàn diện với DynamoDB, tổng kết chi phí FinOps, dọn sạch tài nguyên và quay video demo ≤ 10 phút | Đã thiết lập ma trận Quorum & script `cleanup.ps1` |

Chi tiết phân tích kỹ thuật, bảng số liệu và biểu đồ xem tại [README tổng quan](README.md) và [Báo cáo tiến độ Tuần 1](tuan_1/docs/FINAL_REPORT.md).
