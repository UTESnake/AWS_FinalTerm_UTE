# Danh mục minh chứng trực tiếp trên GitHub

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB — Group: Databases*).  
**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 năm học 2026–2027) · **GVHD:** ThS. Huỳnh Xuân Phụng.  
**Sinh viên thực hiện:** Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`).  
**Cập nhật danh mục:** 07/12/2026, UTC+7 (tài khoản AWS Learner Lab `263713650682`, vùng `us-east-1`).

Danh mục này kết nối báo cáo với mã hạ tầng CloudFormation, kết quả kiểm chứng trực tiếp trên AWS, các bảng dữ liệu CSV kèm mã băm `SHA-256`, sơ đồ kiến trúc, biểu đồ phân tích và nhật ký giờ công. Mọi liên kết đều ở dạng URL đầy đủ để giảng viên thuận tiện bấm mở hoặc sao chép.

- **Báo cáo tổng hợp tiến độ đồ án:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md).
- **Báo cáo học thuật Tuần 1 (5 chương):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md).

## 1. Tổng hợp các bộ dữ liệu và hồ sơ đã kiểm chứng

| Bộ hồ sơ | Quy mô dữ liệu | Phạm vi và đối chiếu toàn vẹn |
| --- | --- | --- |
| **Stack CloudFormation Tuần 1** | **19/19** tài nguyên `UPDATE_COMPLETE` | Đọc trực tiếp từ `us-east-1`, Account `263713650682`, tag `Owner=24110345-24110348` |
| **Kiểm chứng tự động AWS** | **14/14** check CLI (`verify.ps1`) & **16/16** check E2E Boto3 | Kiểm tra VPC 3 AZ, SG không mở `0.0.0.0/0`, IAM `LabRole`, S3 SHA-256, CloudWatch Logs và Cost Explorer |
| **Kho minh chứng S3 thực tế** | **3 đối tượng** (`3.856 byte`, `SSE=AES256`, `Versioning=Enabled`) | Tải lên và tải ngược đối chiếu khớp mã băm `SHA-256` 3/3 đối tượng tại `s3://cassandra-dynamodb-lab-263713650682-us-east-1-evidence/week1/` |
| **Bộ CSV và Biểu đồ Tuần 1** | **6 bảng CSV** + **1 sơ đồ kiến trúc** + **6 biểu đồ PNG** | Đăng ký mã băm `SHA-256` tại [docs/csv_catalog.csv](csv_catalog.csv) và [week1_chart_manifest.json](../tuan_1/results/charts/week1_chart_manifest.json) |
| **Nhật ký giờ công Tuần 1** | **18,5 giờ** (`9,5h` + `9,0h`) | Đạt yêu cầu `≥ 8,0 giờ/sinh viên/tuần`, gắn từng đầu việc `W1-01..W1-07` với tệp sản phẩm |

## 2. Minh chứng đầy đủ của Tuần 1

- **Báo cáo tổng hợp tiến độ đồ án (`BAO_CAO.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md).

- **Báo cáo chi tiết 5 chương trên GitHub (`FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md).

- **Sơ đồ kiến trúc hệ thống (`PNG`, `SVG` và thuyết minh kỹ thuật):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/architecture.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/architecture.md).

- **Template CloudFormation 19 tài nguyên (`week1-foundation.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/infrastructure/week1-foundation.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/infrastructure/week1-foundation.yaml).

- **Lược đồ dữ liệu mục tiêu Cassandra CQL (`RF=3`) & DynamoDB (`pk`/`sk`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure).

- **Thư mục 6 bảng CSV kiểm chứng AWS & mô hình định lượng Tuần 1:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348).

- **Sáu biểu đồ phân tích PNG và bản chụp CLI xác thực (Account/Region/Time):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts).

- **Bản ghi JSON kiểm chứng trực tiếp AWS (`week1-live-verification.json` & `week1-s3-cw-evidence.json`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results).

- **Nhật ký công việc, phân công 18,5 giờ và công bố sử dụng AI:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/WORKLOG.md).

- **Bộ script triển khai, kiểm chứng, thu thập bằng chứng và kiểm toán tự động:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/scripts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/scripts).

- **Commit `207e922`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c) — `feat(aws): add week 1 foundation and architecture`

- **Commit `e81b8e8`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344) — `feat(database): add query-driven cassandra and dynamodb schemas`

- **Commit `fa6cc2e`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b) — `feat(aws): update week 1 stack for team tags and live verification`

- **Commit `779bd04`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/779bd04e700f8cfdf0b6c40a34364111b1185b48](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/779bd04e700f8cfdf0b6c40a34364111b1185b48) — `test(aws): add repository integrity auditor and week 1 unit tests`

- **Commit `ae158ba`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/ae158ba8fa52c96bb282fdb47135fb016c7abc66](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/ae158ba8fa52c96bb282fdb47135fb016c7abc66) — `ci: add github actions workflow to verify repository and template`

- **Commit `8eab823`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27) — `docs: rewrite readme, week 1 report, and team evidence catalog`

## 3. Kiểm thử tự động và quy trình CI

- **Danh mục CSV và mã băm SHA-256:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/csv_catalog.csv](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/csv_catalog.csv).
- **Bộ unit test kiểm tra ràng buộc IaC, bảo mật và Quorum `RF=3`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/tests/test_week1_foundation.py](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/tests/test_week1_foundation.py).
- **Workflow GitHub Actions CI (`verify-repository.yml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/.github/workflows/verify-repository.yml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/.github/workflows/verify-repository.yml).
