# Cấu trúc Repository và sơ đồ tệp chuẩn

Repository được tổ chức theo tiến trình 4 tuần của học phần **Điện toán đám mây**, tách bạch giữa tài liệu kiến trúc dùng chung (`docs/`), mã hạ tầng/kiểm chứng từng tuần (`tuan_1/`) và các bộ dữ liệu CSV/JSON/PNG đã chốt minh chứng để giảng viên đối chiếu trực tiếp trên GitHub mà không cần chạy lại mã.

```text
AWS_FinalTerm_UTE/
├── README.md                          Điểm bắt đầu: tổng quan, kiến trúc, kết quả live, biểu đồ và điều hướng
├── BAO_CAO.md                         Báo cáo tổng hợp đồ án theo lộ trình học phần
├── worklog.csv                        Bảng giờ công chuẩn hóa toàn dự án (CSV có kiểm toán tự động)
├── .gitattributes                     Khóa byte/LF cho CSV và kết quả JSON để giữ nguyên mã băm SHA-256
├── .gitignore                         Chặn khóa truy cập AWS, tệp tạm và bộ nhớ đệm Python
├── .github/workflows/
│   └── verify-repository.yml          GitHub Actions CI kiểm toán CSV, worklog, IaC, liên kết và unit test
├── docs/
│   ├── README.md                      Mục lục tài liệu kỹ thuật chung
│   ├── architecture.md                Giải thích kiến trúc 3 AZ, Security Groups và ranh giới Tuần 1 vs Tuần 2
│   ├── architecture.png               Sơ đồ kiến trúc độ phân giải cao nhúng trực tiếp trên GitHub
│   ├── architecture.svg               Sơ đồ kiến trúc định dạng vector
│   ├── data-modeling-and-cap.md       Mô hình dữ liệu theo truy vấn (CQL vs PK/SK) và cơ sở toán học CAP/Quorum
│   ├── operation.md                   Hướng dẫn cài đặt, triển khai, kiểm chứng và quản lý phiên Learner Lab
│   ├── repository-layout.md           Bản đồ thư mục và vai trò từng nhóm tệp
│   ├── source-guide.md                Hướng dẫn đọc mã nguồn và câu hỏi trọng tâm phục vụ bảo vệ vấn đáp
│   ├── WORKLOG.md                     Phân công hai thành viên, giờ công và công bố phạm vi sử dụng AI
│   ├── EVIDENCE_INDEX.md              Danh mục liên kết GitHub đầy đủ để sao chép nộp bài và đối chiếu
│   └── csv_catalog.csv                Danh mục toàn bộ tệp CSV kèm số dòng, số cột và mã băm SHA-256
└── tuan_1/
    ├── README.md                      Trang hồ sơ Tuần 1 có bảng số liệu, biểu đồ và liên kết sao chép nhanh
    ├── requirements.txt               Thư viện Python cho kiểm chứng, dựng biểu đồ và kiểm thử
    ├── worklog.csv                    Bản ghi giờ công Tuần 1 (Huỳnh Hồng Thủy 9,5h; Phạm Uyên Thư 9,0h)
    ├── infrastructure/
    │   ├── week1-foundation.yaml      CloudFormation IaC dựng 19 tài nguyên nền tảng VPC/S3/CloudWatch/SG
    │   ├── cassandra-schema.cql       DDL Keyspace RF=3 (NetworkTopologyStrategy) và bảng event-log TWCS
    │   └── dynamodb-eventlog-schema.json  Định nghĩa bảng DynamoDB (pk/sk) đối sánh tương đương
    ├── scripts/
    │   ├── deploy.ps1                 Xác thực STS + LabRole, kiểm tra template, deploy stack và gọi verify
    │   ├── verify.ps1                 Đọc lại 14 hạng mục trực tiếp từ AWS CLI, xuất JSON minh chứng sạch
    │   ├── cleanup.ps1                Xóa toàn bộ object versions trên S3 và thu hồi stack có cờ xác nhận
    │   ├── collect_week1_evidence.py  Boto3 kiểm thử E2E S3 SHA-256 + CloudWatch Logs và xuất 6 bảng CSV
    │   ├── generate_week1_charts.py   Dựng sơ đồ kiến trúc và 6 biểu đồ phân tích từ bộ CSV nguồn
    │   └── repository_audit.py        Kiểm toán tự động SHA-256 CSV, worklog, liên kết Markdown và rò rỉ khóa
    ├── tests/
    │   └── test_week1_foundation.py   Bộ kiểm thử hồi quy cho template IaC, bảo mật, Quorum RF=3 và dữ liệu
    ├── docs/
    │   ├── FINAL_REPORT.md            Báo cáo học thuật 5 chương chi tiết của Tuần 1 trên GitHub
    │   ├── PHAN_CONG.md               Bảng phân công trách nhiệm chuyên môn giữa hai thành viên
    │   ├── WORKLOG.md                 Nhật ký đầu việc W1-01..W1-07 gắn trực tiếp với từng sản phẩm
    │   ├── SUBMISSION.md              Văn bản tóm tắt kèm URL đầy đủ để nộp lên hệ thống LMS
    │   └── Bao_cao_tuan_1_CSV_24110345_24110348/   (6 bảng CSV + README.txt)
    └── results/
        ├── README.md                  Giải thích ý nghĩa từng tệp kết quả và cách kiểm tra không lộ secret
        ├── DEPLOYMENT.md              Tóm tắt trạng thái stack thực tế tại us-east-1
        ├── week1-live-verification.json
        ├── week1-s3-cw-evidence.json
        └── charts/                    6 biểu đồ PNG + week1_chart_manifest.json
```

## Điểm vào chuẩn và mối liên hệ dữ liệu

| Chức năng | Tệp chuẩn | Đầu vào / Đầu ra |
| --- | --- | --- |
| Triển khai hạ tầng AWS | [week1-foundation.yaml](../tuan_1/infrastructure/week1-foundation.yaml) | Được gọi bởi [deploy.ps1](../tuan_1/scripts/deploy.ps1), tạo 19 tài nguyên mang tag `Owner=24110345-24110348` |
| Kiểm chứng AWS CLI | [verify.ps1](../tuan_1/scripts/verify.ps1) | Đọc trạng thái AWS, xuất [week1-live-verification.json](../tuan_1/results/week1-live-verification.json) |
| Kiểm chứng E2E & xuất CSV | [collect_week1_evidence.py](../tuan_1/scripts/collect_week1_evidence.py) | Ghi/đọc 3 tệp S3 + log CloudWatch, xuất [6 CSV](../tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/) và [week1-s3-cw-evidence.json](../tuan_1/results/week1-s3-cw-evidence.json) |
| Trực quan hóa dữ liệu | [generate_week1_charts.py](../tuan_1/scripts/generate_week1_charts.py) | Đọc 6 CSV + JSON minh chứng, xuất [architecture.png](architecture.png) và [6 biểu đồ PNG](../tuan_1/results/charts/) |
| Kiểm toán toàn vẹn Repo | [repository_audit.py](../tuan_1/scripts/repository_audit.py) | Cập nhật/kiểm tra [csv_catalog.csv](csv_catalog.csv), worklog, liên kết nội bộ và bí mật AWS |
