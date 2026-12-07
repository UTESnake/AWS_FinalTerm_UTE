# Nội dung nộp bài Tuần 1 (Sao chép lên hệ thống LMS)

**Đề tài:** 3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB (Group: Databases)  
**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 2026–2027) · **GVHD:** ThS. Huỳnh Xuân Phụng  
**Nhóm sinh viên thực hiện:**
- Huỳnh Hồng Thủy — MSSV: `24110345` (`9,5 giờ`)
- Phạm Uyên Thư — MSSV: `24110348` (`9,0 giờ`)  
**Tổng thời gian làm việc Tuần 1 đã xác nhận:** `18,5 giờ`

## Tóm tắt kết quả thực hiện Tuần 1

Trong Tuần 1, nhóm đã hoàn thành nghiên cứu chuyên sâu các dịch vụ EC2, EBS gp3, VPC, IAM Learner Lab, S3, CloudWatch, Apache Cassandra (`RF = 3`, Consistency Level `ONE`/`QUORUM`/`ALL`) và Amazon DynamoDB; thiết kế kiến trúc 3 Availability Zone khóa chặt ngân sách `3 × t3.large + 1 × t3.medium = 8 vCPU, 98 GiB EBS gp3` (tuân thủ trần `≤ 8 vCPU`, `≤ 100 GiB EBS`); đồng thời thiết kế lược đồ dữ liệu event-log theo truy vấn tương đương giữa CQL (`TimeWindowCompactionStrategy`) và DynamoDB (`pk`/`sk`, không dùng `Scan`).

Về triển khai thực tế trên AWS Academy Learner Lab (`Account 263713650682`, vùng `us-east-1`), nhóm đã triển khai stack CloudFormation `cassandra-dynamodb-week1` đạt trạng thái `UPDATE_COMPLETE` với đủ **19/19 tài nguyên** (VPC `10.20.0.0/16`, 3 subnet ở `us-east-1a/b/c`, Internet Gateway, S3 Gateway Endpoint miễn phí theo giờ, 2 Security Group cô lập cổng `9042` và `7000–7001` không mở bất kỳ rule `0.0.0.0/0` nào, S3 Evidence Bucket bật `AES256`/`Versioning`/`BPA 4/4`/`HTTPS-only` và CloudWatch Log Group lưu giữ 7 ngày). Toàn bộ 12/12 phạm vi tài nguyên hỗ trợ gắn thẻ đều mang bộ 6 thẻ chuẩn với `Project=cassandra-dynamodb-lab` và `Owner=24110345-24110348`; tuyệt đối không tạo IAM user/role mới mà xác minh trực tiếp `LabRole` gắn trong `LabInstanceProfile`. Bộ kiểm chứng tự động đạt **16/16 PASS**, bao gồm kiểm thử tải 3 tệp lên S3 đối chiếu khớp mã băm `SHA-256` (`3.856 byte`), ghi/đọc sự kiện trên CloudWatch Logs và xác nhận chi phí thực tế trên AWS Cost Explorer bằng `0,00 USD` (`0` máy EC2 chạy trong Tuần 1). Báo cáo công bố rõ các phần có sự hỗ trợ của công cụ AI/LLM và trách nhiệm giải trình của từng thành viên.

## Danh sách liên kết sản phẩm và minh chứng trực tiếp trên GitHub

- **Kho mã nguồn chính (GitHub Repository):** https://github.com/UTESnake/AWS_FinalTerm_UTE
- **Trang tổng quan dự án (Root README):** https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/README.md
- **Hồ sơ tổng hợp Tuần 1:** https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/README.md
- **Báo cáo học thuật Tuần 1 (Markdown 5 chương):** https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md
- **Báo cáo tổng hợp đồ án:** https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md
- **Sơ đồ kiến trúc hệ thống (PNG/SVG & giải thích):** https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/architecture.md
- **Template CloudFormation 19 tài nguyên & lược đồ CQL/DynamoDB:** https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure
- **Sáu bảng CSV kiểm chứng AWS & phân tích định lượng:** https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348
- **Sáu biểu đồ phân tích và bản chụp CLI xác thực (Account/Region/Time):** https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts
- **Minh chứng JSON đọc trực tiếp từ AWS (`week1-live-verification.json` & `week1-s3-cw-evidence.json`):** https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results
- **Nhật ký công việc, phân công nhóm (18,5 giờ) và công bố AI:** https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md
- **Commit `e81b8e8`:** https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344 — `feat(database): add query-driven cassandra and dynamodb schemas`
- **Commit `fa6cc2e`:** https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b — `feat(aws): update week 1 stack for team tags and live verification`
- **Commit `8eab823`:** https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27 — `docs: rewrite readme, week 1 report, and team evidence catalog`
