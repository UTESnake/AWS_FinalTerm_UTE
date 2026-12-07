# Kiến trúc hệ thống Tuần 1 — Cụm Cassandra 3 node trên EC2 đối sánh với DynamoDB

**Nhóm thực hiện:** Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) · **GVHD:** ThS. Huỳnh Xuân Phụng.

![Sơ đồ kiến trúc hệ thống](../../docs/architecture.png)

Tài liệu thuyết minh kiến trúc đầy đủ của dự án (gồm sơ đồ PNG/SVG, sơ đồ Mermaid, ma trận cổng mạng 3 Availability Zone `us-east-1a/b/c`, cơ chế cô lập `CassandraSecurityGroup`/`ApplicationSecurityGroup`, S3 Gateway VPC Endpoint và ranh giới triển khai Tuần 1 so với Tuần 2–4) được trình bày tập trung tại:

- **[Thuyết minh kiến trúc hệ thống (`docs/architecture.md`)](../../docs/architecture.md)**
- **[Mô hình dữ liệu theo truy vấn & toán học Quorum CAP (`docs/data-modeling-and-cap.md`)](../../docs/data-modeling-and-cap.md)**
- **[Template CloudFormation 19 tài nguyên (`tuan_1/infrastructure/week1-foundation.yaml`)](../infrastructure/week1-foundation.yaml)**
