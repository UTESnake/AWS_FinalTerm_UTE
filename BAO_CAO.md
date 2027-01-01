# Báo cáo tổng hợp đồ án — Điện toán đám mây (Tuần 1 – Tuần 4)

**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 năm học 2026–2027)  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Trường:** Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (HCM-UTE) — Khoa Công nghệ Thông tin

**Sinh viên thực hiện:**
- **Huỳnh Hồng Thủy** — MSSV: `24110345`
- **Phạm Uyên Thư** — MSSV: `24110348`

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB — Group: Databases*).  
**Các mốc thực nghiệm AWS trực tiếp:** Tuần 1 (`07/12/2026`) · Tuần 2 (`13/12/2026`) · Tuần 3 (`20/12/2026`) · Tuần 4 (`29/12/2026`) tại Account `263713650682`, Region `us-east-1`.  
**Kho lưu trữ chính:** [https://github.com/UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE)  
**Video Demo Đồ án (≤ 10 phút):** [https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing](https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing)

---

## Tóm tắt điều hành (Executive Summary)

Đồ án nghiên cứu, triển khai và vận hành bài toán lưu trữ nhật ký sự kiện chịu tải ghi cao (*high-write event-log workload*) trên hai thái cực kiến trúc cơ sở dữ liệu phân tán trên AWS:
1. **Cụm cơ sở dữ liệu cột rộng tự quản lý trên IaaS:** Ba nút **Apache Cassandra `4.1.7`** trên `3 × t3.large` rải đều qua 3 Availability Zone (`us-east-1a`, `us-east-1b`, `us-east-1c`) với `NetworkTopologyStrategy` (`RF = 3`), tách biệt máy phát tải/điều phối `1 × t3.medium` (đúng **8/8 vCPU** và **98/100 GiB EBS gp3** mã hóa KMS).
2. **Dịch vụ NoSQL quản lý hoàn toàn (Managed/Serverless):** **Amazon DynamoDB** (`PAY_PER_REQUEST`, bật `SSE` và `PITR`) với khóa ghép `pk`/`sk` ánh xạ tương đương 1-1 với bốn mẫu truy vấn (AP1–AP4) của Cassandra.

### Tổng hợp kết quả theo từng tuần

| Giai đoạn | Trọng tâm kỹ thuật | Kết quả thực tế trên AWS & Hồ sơ đối chiếu |
| --- | --- | --- |
| **Tuần 1 (Nền tảng & Lược đồ)** | Dựng nền tảng VPC 3 AZ, Security Groups (`0` rule `0.0.0.0/0`), S3 Evidence Bucket (`SHA-256`), CloudWatch Logs bằng CloudFormation (`19` tài nguyên); khóa lược đồ CQL & DynamoDB | **`UPDATE_COMPLETE` (19/19 tài nguyên, 16/16 E2E PASS, `$0.00`, `18,5` giờ công)** · [Trang Tuần 1](tuan_1/README.md) · [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) · [6 CSV Tuần 1](tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) |
| **Tuần 2 (Cụm thật, Đo đạc & Phân tích CAP)** | Dựng `3 × t3.large` + `1 × t3.medium` + DynamoDB (`cassandra-dynamodb-week2`); đo latency/consistency `ONE`/`QUORUM`/`ALL` vs DynamoDB; chạy `cassandra-stress` `5.000` ops; dừng 1 node EC2; giải trình cơ chế `CL=ALL` & hướng dẫn chọn CL theo workload | **`cassandra-stress` `1.891` W / `2.363` R `op/s`; tắt 1 node: `QUORUM 100%`, `ALL 0%`; `DELETE_COMPLETE` & `End Lab` (`Used $0.2 of $50`, `18,0` giờ công)** · [Trang Tuần 2](tuan_2/README.md) · [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) · [Phân tích CL & Workload](tuan_2/docs/CONSISTENCY_AND_WORKLOAD_ANALYSIS.md) |
| **Tuần 3 (Tích hợp, Bảo mật, CloudWatch & Tự động hóa SSM)** | Cứng hóa `IMDSv2`, `EBS KMS`, `DynamoDB SSE+PITR` (`15/15 PASS`); cài `amazon-cloudwatch-agent` (`10s`), Dashboard 5 khung, 4 Alarms, Log MetricFilter; tự động hóa SSM tiêm lỗi → kích hoạt `ALARM` → tự phục hồi `nodetool repair -pr` (`CL=ALL` `100% → 0% → 100%`) + đối soát `SHA-256`; teardown sạch | **`cassandra-stress` `10.000` ops đạt `2.464` W / `2.567` R `op/s` (`0` lỗi); `15/15` chốt bảo mật PASS; 2 CloudWatch Alarms kích hoạt thực tế; `DELETE_COMPLETE` (`19,0` giờ công)** · [Trang Tuần 3](tuan_3/README.md) · [Báo cáo Tuần 3](tuan_3/docs/FINAL_REPORT.md) · [6 CSV Tuần 3](tuan_3/docs/Bao_cao_tuan_3_CSV_24110345_24110348/) |
| **Tuần 4 (Kiểm thử Tổng thể, Tối ưu FinOps, Dọn dẹp Zero-Leak & Demo)** | Tối ưu IaC (`68 GiB` EBS gp3, Basic Monitoring `$0`, CWAgent `60s`, DynamoDB TTL `ttl_epoch`); nghiệm thu `100%` 4 mẫu truy vấn `AP1–AP4` với `1.000` sự kiện LogHub Apache + hồi quy CAP; mô hình Break-Even TCO; kiểm toán dọn dẹp `8/8` Zero-Leak & kịch bản Demo `08:45` | **`AP1–AP4` `100%` PASS (`2.000 WCU` phát hiện làm tròn `>1 KB`); AWS Cost Explorer MTD `$0,3436 / $50`; Break-Even `~45` & `~225 ops/s`; `8/8` Zero-Leak `PASS` (`18,5` giờ công; tổng `74,0h`)** · [Trang Tuần 4](tuan_4/README.md) · [Báo cáo Tuần 4](tuan_4/docs/FINAL_REPORT.md) · [Kịch bản Demo](tuan_4/docs/DEMO_SCRIPT.md) |

---

## Kiến trúc tổng thể

![Sơ đồ kiến trúc hệ thống](docs/architecture.png)

*Hình 1. Sơ đồ kiến trúc hệ thống tại vùng `us-east-1` kết nối nền tảng mạng/bảo mật/lưu trữ (Tuần 1), cụm thực nghiệm & đối sánh CAP (Tuần 2) với lớp cứng hóa bảo mật, giám sát đa tầng CloudWatch và tự động hóa tự phục hồi SSM (Tuần 3).*

Chi tiết đầy đủ về số đo thực nghiệm, cơ chế hệ thống và biểu đồ xem tại [README tổng quan](README.md), [Báo cáo Tuần 3](tuan_3/docs/FINAL_REPORT.md), [Báo cáo Tuần 2](tuan_2/docs/FINAL_REPORT.md) và [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md).
