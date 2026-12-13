# Báo cáo tổng hợp đồ án — Điện toán đám mây (Tuần 1 & Tuần 2)

**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 năm học 2026–2027)  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Trường:** Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (HCM-UTE) — Khoa Công nghệ Thông tin

**Sinh viên thực hiện:**
- **Huỳnh Hồng Thủy** — MSSV: `24110345`
- **Phạm Uyên Thư** — MSSV: `24110348`

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB — Group: Databases*).  
**Mốc kiểm chứng AWS trực tiếp:** Tuần 1 ngày `07/12/2026` · Tuần 2 ngày `13/12/2026` (Account `263713650682`, Region `us-east-1`).  
**Kho lưu trữ chính:** [https://github.com/UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE).

---

## Tóm tắt điều hành (Executive Summary)

Đồ án nghiên cứu và thực nghiệm bài toán lưu trữ nhật ký sự kiện chịu tải ghi cao (*high-write event-log workload*) trên hai kiến trúc cơ sở dữ liệu phân tán trên AWS:
1. **Cụm cơ sở dữ liệu cột rộng tự quản lý trên IaaS:** Ba nút **Apache Cassandra `4.1.7`** chạy trên `3 × t3.large` rải đều qua 3 Availability Zone (`us-east-1a`, `us-east-1b`, `us-east-1c`) với `NetworkTopologyStrategy` (`RF = 3`), kết hợp 1 máy phát tải độc lập `t3.medium` (tổng cộng **8/8 vCPU** và **98/100 GiB EBS gp3**).
2. **Dịch vụ NoSQL quản lý hoàn toàn (Managed/Serverless):** **Amazon DynamoDB** (`PAY_PER_REQUEST`) với khóa phân vùng và khóa sắp xếp (`pk`, `sk`) ánh xạ tương đương 1-1 với bốn mẫu truy vấn (AP1–AP4) của Cassandra, đối chiếu chế độ đọc *Eventual Read* và *Strong Read*.

### Kết quả thực hiện theo từng tuần

| Giai đoạn | Trọng tâm kỹ thuật | Kết quả thực tế trên AWS & Hồ sơ đối chiếu |
| --- | --- | --- |
| **Tuần 1 (Nền tảng & Lược đồ)** | Dựng nền tảng VPC 3 AZ, Security Groups (`0` rule `0.0.0.0/0`), S3 Evidence Bucket (`SHA-256`), CloudWatch Logs bằng CloudFormation (`19` tài nguyên); khóa lược đồ CQL & DynamoDB | **`UPDATE_COMPLETE` (19/19 tài nguyên, 16/16 E2E PASS, `$0.00`, `18,5` giờ công)** · [Trang Tuần 1](tuan_1/README.md) · [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) · [6 CSV Tuần 1](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) |
| **Tuần 2 (Cụm thật, Đo đạc & Teardown)** | Dựng `3 × t3.large` + `1 × t3.medium` + DynamoDB (`cassandra-dynamodb-week2`); đo latency/consistency `ONE`/`QUORUM`/`ALL` vs DynamoDB; chạy `cassandra-stress` `CL=QUORUM`; test dừng 1 node; teardown cuối phiên | **`cassandra-stress` `1.891` write / `2.363` read op/s (`0` lỗi); tắt 1 node: `QUORUM` `100%`, `ALL` `0%`; đã `DELETE_COMPLETE` (`$0.02` MTD trên Billing Console, `18,0` giờ công)** · [Trang Tuần 2](tuan_2/README.md) · [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) · [5 CSV Tuần 2](tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348/) |

---

## Kiến trúc tổng thể

![Sơ đồ kiến trúc hệ thống](docs/architecture.png)

*Hình 1. Sơ đồ kiến trúc hệ thống tại vùng `us-east-1` kết nối nền tảng mạng/bảo mật/lưu trữ (Tuần 1) với cụm thực nghiệm `3 × t3.large + 1 × t3.medium` và bảng DynamoDB (Tuần 2).*

Chi tiết đầy đủ về số đo thực nghiệm, biểu đồ và ảnh chụp AWS Console xem tại [README tổng quan](README.md), [Báo cáo thực nghiệm Tuần 2](tuan_2/docs/FINAL_REPORT.md) và [Báo cáo nền tảng Tuần 1](tuan_1/docs/FINAL_REPORT.md).
