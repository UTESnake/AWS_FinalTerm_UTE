# Phân công thực hiện

**Học phần:** Điện toán đám mây — Cloud Computing Đợt 2, HK1 năm học 2026–2027  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Đề tài:** 3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB (Group: Databases)

| Thành viên | Phụ trách chính | Phần phối hợp chung |
| --- | --- | --- |
| **Huỳnh Hồng Thủy** — `24110345` | Hạ tầng CloudFormation IaC, VPC 3 AZ, Security Groups, S3 Evidence Bucket, S3 Gateway Endpoint, CloudWatch Log Group, IAM `LabRole`/`LabInstanceProfile`, quy ước Tag và bộ script tự động hóa (`deploy.ps1`, `verify.ps1`, `cleanup.ps1`) | Thiết kế kiến trúc tổng thể, xác lập ranh giới quota (≤ 8 vCPU, ≤ 100 GiB EBS), kiểm chứng trực tiếp trên AWS Learner Lab và rà soát báo cáo |
| **Phạm Uyên Thư** — `24110348` | Nghiên cứu cơ sở dữ liệu phân tán cột rộng (Cassandra RF=3, Consistency Levels `ONE`/`QUORUM`/`ALL`, ScyllaDB đối sánh DynamoDB), thiết kế mô hình dữ liệu event-log theo truy vấn (CQL DDL & DynamoDB PK/SK), phương pháp thực nghiệm CAP, mô hình FinOps, bộ CSV/biểu đồ và biên soạn báo cáo | Thiết kế kiến trúc tổng thể, xác lập câu hỏi nghiên cứu (RQ1–RQ3), đối chiếu minh chứng số liệu và hoàn thiện hồ sơ nộp |

- [Nhật ký Tuần 1](WORKLOG.md): Huỳnh Hồng Thủy **9,5 giờ**; Phạm Uyên Thư **9,0 giờ**; tổng cộng **18,5 giờ** (đạt yêu cầu ≥ 8 giờ/sinh viên/tuần).
- [CSV giờ công tổng hợp](../../worklog.csv) và [Nhật ký toàn dự án](../../docs/WORKLOG.md).
