# Danh mục minh chứng trực tiếp trên GitHub

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*3-node Cassandra/ScyllaDB cluster on EC2 versus DynamoDB — Group: Databases*).  
**Học phần:** Điện toán đám mây (Cloud Computing — Đợt 2, HK1 năm học 2026–2027) · **GVHD:** ThS. Huỳnh Xuân Phụng.  
**Sinh viên thực hiện:** Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`).  
**Cập nhật danh mục:** 01/01/2027, UTC+7 (tài khoản AWS Learner Lab `263713650682`, vùng `us-east-1`).

Danh mục này kết nối báo cáo với mã hạ tầng CloudFormation, kết quả kiểm chứng và đo đạc trực tiếp trên AWS, các bảng dữ liệu CSV kèm mã băm `SHA-256`, sơ đồ kiến trúc, biểu đồ phân tích, video demo và nhật ký giờ công. Mọi liên kết đều ở dạng URL đầy đủ để giảng viên thuận tiện bấm mở hoặc sao chép.

- **Báo cáo tổng hợp tiến độ đồ án (Tuần 1–4):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md).
- **Video Demo Đồ án (≤ 10 phút, Google Drive):** [https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing](https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing).
- **Báo cáo Tuần 4 (Kiểm thử Tổng thể AP1–AP4, FinOps TCO Break-Even & Dọn dẹp Zero-Leak):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/FINAL_REPORT.md).
- **Báo cáo Tuần 3 (Tích hợp, Bảo mật `15/15`, CloudWatch Unified Agent & Tự phục hồi SSM):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/FINAL_REPORT.md).
- **Báo cáo thực nghiệm Tuần 2 (`3×t3.large + 1×t3.medium`, `RF=3`, `CL=QUORUM`, DynamoDB & Teardown):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/FINAL_REPORT.md).
- **Báo cáo nền tảng Tuần 1 (5 chương):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md).

## 1. Tổng hợp các bộ dữ liệu và hồ sơ đã kiểm chứng

| Bộ hồ sơ | Quy mô dữ liệu | Phạm vi và đối chiếu toàn vẹn |
| --- | --- | --- |
| **Stack CloudFormation Tuần 1** | **19/19** tài nguyên `UPDATE_COMPLETE` | Đọc trực tiếp từ `us-east-1`, Account `263713650682`, tag `Owner=24110345-24110348` |
| **Kiểm chứng tự động AWS Tuần 1** | **14/14** check CLI (`verify.ps1`) & **16/16** check E2E Boto3 | Kiểm tra VPC 3 AZ, SG không mở `0.0.0.0/0`, IAM `LabRole`, S3 SHA-256, CloudWatch Logs và Cost Explorer |
| **Cụm thực nghiệm Tuần 2** | **3 × `t3.large`** (Cassandra `4.1.7` `RF=3`) + **1 × `t3.medium`** + **DynamoDB** | `8/8 vCPU`, `98/100 GiB EBS gp3`; `cassandra-stress` `CL=QUORUM`: `1.891` write / `2.363` read op/s; tắt 1 node: `QUORUM 100%`, `ALL 0%` |
| **Bộ CSV, Biểu đồ & Ảnh Console** | **46 tệp CSV** + **20 biểu đồ PNG** + **17 ảnh Console** | Toàn bộ 46 tệp CSV khớp mã băm `SHA-256` tại [docs/csv_catalog.csv](csv_catalog.csv); xác nhận teardown `DELETE_COMPLETE` (`8/8` Zero-Leak PASS) và chi phí MTD **`$0,34 / $50`** |
| **Nhật ký giờ công Tuần 1–4** | **74,0 giờ** (`18,5 + 18,0 + 19,0 + 18,5h`) | Đạt yêu cầu `≥ 8,0 giờ/sinh viên/tuần`, gắn từng đầu việc với tệp sản phẩm trong repository |

## 2. Minh chứng đầy đủ của Tuần 1

- **Báo cáo tổng hợp tiến độ đồ án (`BAO_CAO.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/BAO_CAO.md).

- **Báo cáo chi tiết 5 chương trên GitHub (`FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/docs/FINAL_REPORT.md).

- **Sơ đồ kiến trúc hệ thống (`PNG`, `SVG` và thuyết minh kỹ thuật):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/architecture.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/architecture.md).

- **Template CloudFormation 19 tài nguyên (`week1-foundation.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/infrastructure/week1-foundation.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/infrastructure/week1-foundation.yaml).

- **Lược đồ dữ liệu mục tiêu Cassandra CQL (`RF=3`) & DynamoDB (`pk`/`sk`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/infrastructure).

- **Thư mục 6 bảng CSV kiểm chứng AWS & mô hình định lượng Tuần 1:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348).

- **Sáu biểu đồ phân tích PNG và bản chụp CLI xác thực (Account/Region/Time):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results/charts).

- **Bản ghi JSON kiểm chứng trực tiếp AWS (`week1-live-verification.json` & `week1-s3-cw-evidence.json`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/results).

- **Nhật ký công việc và phân công nhóm:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/WORKLOG.md).

- **Bộ script triển khai, kiểm chứng, thu thập bằng chứng và kiểm toán tự động:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/scripts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_1/scripts).

- **Commit `207e922`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/207e922b92f70c3cfa4b077c89ba35fd1e10c25c) — `feat(aws): add week 1 foundation and architecture`

- **Commit `e81b8e8`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/e81b8e8488a4fcb6744106fb2835dfca6dd51344) — `feat(database): add query-driven cassandra and dynamodb schemas`

- **Commit `fa6cc2e`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/fa6cc2ea8e5c3fef24bb97198b325f744b1a9c7b) — `feat(aws): update week 1 stack for team tags and live verification`

- **Commit `779bd04`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/779bd04e700f8cfdf0b6c40a34364111b1185b48](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/779bd04e700f8cfdf0b6c40a34364111b1185b48) — `test(aws): add repository integrity auditor and week 1 unit tests`

- **Commit `ae158ba`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/ae158ba8fa52c96bb282fdb47135fb016c7abc66](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/ae158ba8fa52c96bb282fdb47135fb016c7abc66) — `ci: add github actions workflow to verify repository and template`

- **Commit `8eab823`:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27](https://github.com/UTESnake/AWS_FinalTerm_UTE/commit/8eab823a468797a7fd700293439ba40f48cb4c27) — `docs: rewrite readme, week 1 report, and team evidence catalog`

## 3. Minh chứng đầy đủ của Tuần 2

- **Trang hồ sơ Tuần 2 (`tuan_2/README.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/README.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/README.md).
- **Báo cáo thực nghiệm Tuần 2 (`tuan_2/docs/FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/FINAL_REPORT.md).
- **Template CloudFormation cụm Tuần 2 (`week2-cluster.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/infrastructure/week2-cluster.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/infrastructure/week2-cluster.yaml).
- **Năm bảng CSV tổng hợp kết quả Tuần 2:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/docs/Bao_cao_tuan_2_CSV_24110345_24110348).
- **Dữ liệu raw từng thao tác và log `cassandra-stress` (`healthy/` & `degraded/`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results).
- **Bốn biểu đồ phân tích thực nghiệm PNG Tuần 2:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/charts).
- **Tám ảnh chụp AWS Console & Learner Lab (`Used $0.2 of $50`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/screenshots](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_2/results/screenshots).
- **Nhật ký và phân công Tuần 2 (18,0 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/docs/WORKLOG.md).

## 4. Minh chứng đầy đủ của Tuần 3

- **Trang hồ sơ Tuần 3 (`tuan_3/README.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/README.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/README.md).
- **Báo cáo thực nghiệm & phân tích Tuần 3 (`tuan_3/docs/FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/FINAL_REPORT.md).
- **Template CloudFormation Bảo mật & Giám sát (`week3-monitoring-security.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/infrastructure/week3-monitoring-security.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/infrastructure/week3-monitoring-security.yaml).
- **Sáu bảng CSV tổng hợp kết quả Tuần 3:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/docs/Bao_cao_tuan_3_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/docs/Bao_cao_tuan_3_CSV_24110345_24110348).
- **Sáu biểu đồ PNG & đồ thị gốc từ AWS CloudWatch API:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/charts).
- **Năm ảnh chụp AWS Console Tuần 3 (S3 `week3/`, CloudWatch Logs, CFN `DELETE_COMPLETE`, EC2 `Terminated`, Billing `$0.16`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/screenshots](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/screenshots).
- **Dữ liệu raw 3 chặng, JSON Dashboard & Manifest `SHA-256` (`raw_s3/`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/raw_s3](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/raw_s3).
- **Bộ script tích hợp, kiểm toán bảo mật/CloudWatch & tự động hóa SSM:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/scripts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/scripts).
- **Nhật ký và phân công Tuần 3 (19,0 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/WORKLOG.md).

## 5. Minh chứng đầy đủ của Tuần 4

- **Trang hồ sơ Tuần 4 (`tuan_4/README.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/README.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/README.md).
- **Báo cáo Kiểm thử Tổng thể, FinOps & Tổng kết Tuần 4 (`tuan_4/docs/FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/FINAL_REPORT.md).
- **Video Demo Đồ án (≤ 10 phút, Google Drive):** [https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing](https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing).
- **Kịch bản Video Demo (`tuan_4/docs/DEMO_SCRIPT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/DEMO_SCRIPT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/DEMO_SCRIPT.md).
- **Template CloudFormation Tối ưu Chi phí (`week4-cost-optimized.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/infrastructure/week4-cost-optimized.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/infrastructure/week4-cost-optimized.yaml).
- **Sáu bảng CSV kết quả Tuần 4 (AP1–AP4, CAP, Cost Explorer, TCO Break-Even, Zero-Leak Cleanup, Longitudinal):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/docs/Bao_cao_tuan_4_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/docs/Bao_cao_tuan_4_CSV_24110345_24110348).
- **Bốn biểu đồ PNG phân tích Tuần 4:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/charts).
- **Bốn ảnh chụp AWS Console Tuần 4 (S3 `week4/`, CFN `DELETE_COMPLETE`, EC2 `Terminated`, Billing `$0.34`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/screenshots](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_4/results/screenshots).
- **Nhật ký và phân công Tuần 4 (18,5 giờ; lũy kế 74,0 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/docs/WORKLOG.md).

## 6. Kiểm thử tự động và quy trình CI

- **Danh mục CSV và mã băm SHA-256 (46 tệp):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/csv_catalog.csv](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/docs/csv_catalog.csv).
- **Bộ unit test Tuần 1 (IaC, bảo mật, Quorum `RF=3`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/tests/test_week1_foundation.py](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_1/tests/test_week1_foundation.py).
- **Bộ unit test Tuần 2 (Cụm 3+1, CSV thực nghiệm & CAP tắt 1 node):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/tests/test_week2_cluster.py](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_2/tests/test_week2_cluster.py).
- **Bộ unit test Tuần 3 (Cứng hóa bảo mật, CloudWatch telemetry & Tự phục hồi):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/tests/test_week3_monitoring_security.py](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/tests/test_week3_monitoring_security.py).
- **Bộ unit test Tuần 4 (Tối ưu chi phí IaC, AP1–AP4, CAP, TCO & Zero-Leak Cleanup):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/tests/test_week4_acceptance_finops.py](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_4/tests/test_week4_acceptance_finops.py).
- **Workflow GitHub Actions CI (`verify-repository.yml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/.github/workflows/verify-repository.yml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/.github/workflows/verify-repository.yml).
