# Cụm Cassandra 3 node trên EC2 so với Amazon DynamoDB

Đồ án thực hành học phần **Điện toán đám mây**: xây dựng cụm Apache Cassandra ba node trên Amazon EC2, ứng dụng ghi event-log theo mô hình truy vấn, thực nghiệm replication factor và consistency level, sau đó so sánh với Amazon DynamoDB về thông lượng, độ trễ, tính sẵn sàng và công sức vận hành.

Repository hiện hoàn thiện phạm vi **Tuần 1**: nghiên cứu dịch vụ, thiết kế kiến trúc, câu hỏi nghiên cứu, sơ đồ, mô hình dữ liệu, CloudFormation IaC cho nền tảng VPC/S3/CloudWatch, quy ước tag, script triển khai và script kiểm chứng. Cụm EC2 chưa được tạo trong Tuần 1 để tránh phát sinh chi phí trước khi bước sang phần triển khai lõi.

| Thông tin | Chi tiết |
| --- | --- |
| Học phần | Cloud Computing, HK1 2026–2027 |
| Nhóm đề tài | Databases |
| Giảng viên hướng dẫn | Huỳnh Xuân Phụng |
| Sinh viên | MSSV `24110345` |
| Vùng triển khai | `us-east-1`; chỉ dùng `us-west-2` khi cần |
| IAM | Dùng `LabRole` và `LabInstanceProfile` có sẵn; không tạo IAM user/role mới |
| IaC | AWS CloudFormation |
| Trạng thái | Tuần 1: mã nguồn và nền tảng triển khai được |

## Kết quả nổi bật Tuần 1

| Hạng mục | Kết quả | Hồ sơ đối chiếu |
| --- | --- | --- |
| Kiến trúc | Ba Cassandra node ở ba Availability Zone, một máy driver, DynamoDB, S3 và CloudWatch | [Sơ đồ và giải thích](tuan_1/docs/architecture.md) |
| Giới hạn tài nguyên | Kế hoạch 4 EC2, tổng 8 vCPU và 98 GiB EBS; không vượt giới hạn đề tài | [Báo cáo Tuần 1](tuan_1/docs/FINAL_REPORT.md) |
| Mạng | VPC `/16`, ba public subnet `/24`, Internet Gateway, S3 gateway endpoint; không mở SSH công khai | [CloudFormation](tuan_1/infrastructure/week1-foundation.yaml) |
| Bảo mật | S3 AES256, versioning, HTTPS-only và Block Public Access; CQL chỉ nhận từ application security group | [Kiểm soát bảo mật](tuan_1/docs/FINAL_REPORT.md#7-bảo-mật-và-quản-lý-phiên) |
| Nghiên cứu | RQ, giả thuyết, biến độc lập/phụ thuộc và ma trận thử nghiệm khi tắt một node | [Phương pháp thực nghiệm](tuan_1/docs/FINAL_REPORT.md#5-câu-hỏi-nghiên-cứu-và-phương-pháp-thực-nghiệm) |
| Tái lập | Một lệnh deploy, một lệnh verify và script cleanup có xác nhận | [Hướng dẫn Tuần 1](tuan_1/README.md) |
| Minh chứng | JSON được tạo từ trạng thái AWS sau deploy, không chứa khóa truy cập | [Thư mục kết quả](tuan_1/results/README.md) |

## Điều hướng nhanh

| Nội dung | Tài liệu |
| --- | --- |
| Trang Tuần 1 | [Mục tiêu, checklist, cách triển khai và cách đọc kết quả](tuan_1/README.md) |
| Báo cáo kỹ thuật | [Nghiên cứu dịch vụ, quyết định thiết kế, RQ và kế hoạch](tuan_1/docs/FINAL_REPORT.md) |
| Kiến trúc | [Sơ đồ Mermaid, luồng dữ liệu, mạng và security group](tuan_1/docs/architecture.md) |
| Nhật ký công việc | [Worklog Tuần 1 để sinh viên xác nhận trước khi nộp](tuan_1/docs/WORKLOG.md) |
| Nội dung nộp | [Văn bản tóm tắt có thể sao chép lên hệ thống lớp](tuan_1/docs/SUBMISSION.md) |
| Hạ tầng | [CloudFormation template](tuan_1/infrastructure/week1-foundation.yaml) |
| Triển khai | [deploy.ps1](tuan_1/scripts/deploy.ps1) |
| Kiểm chứng | [verify.ps1](tuan_1/scripts/verify.ps1) |
| Thu hồi tài nguyên | [cleanup.ps1](tuan_1/scripts/cleanup.ps1) |

## Mục tiêu và phạm vi

Đồ án trả lời câu hỏi: với cùng workload event-log thiên về ghi, một cụm Cassandra tự quản lý trên EC2 đánh đổi hiệu năng, consistency và khả năng chịu lỗi như thế nào so với DynamoDB được AWS quản lý?

Phạm vi bốn tuần:

1. **Tuần 1 — nền tảng:** nghiên cứu dịch vụ, thiết kế kiến trúc, mô hình dữ liệu, VPC/S3/CloudWatch, tag và kiểm chứng IaC.
2. **Tuần 2 — phiên bản chạy được:** tạo ba EC2 `t3.large`, keyspace RF=3, ứng dụng ghi event-log, bảng DynamoDB và benchmark cơ sở.
3. **Tuần 3 — tích hợp:** tự động hóa, CloudWatch agent/dashboard, bảo mật, chạy workload có kiểm soát và lưu bằng chứng.
4. **Tuần 4 — thực nghiệm và báo cáo:** tắt một node, thử `ONE`/`QUORUM`/`ALL`, đo p50/p95/p99, error rate, throughput, chi phí và hoàn thiện demo.

## Kiến trúc mục tiêu

```mermaid
flowchart LR
    DEV["Sinh viên / AWS CLI"] -->|"LabRole · CloudFormation"| AWS

    subgraph AWS["AWS Learner Lab · us-east-1"]
        subgraph VPC["VPC 10.20.0.0/16"]
            DRIVER["Event writer + benchmark\nt3.medium · 2 vCPU · 8 GiB"]
            N1["Cassandra node 1\nt3.large · AZ-a · 30 GiB gp3"]
            N2["Cassandra node 2\nt3.large · AZ-b · 30 GiB gp3"]
            N3["Cassandra node 3\nt3.large · AZ-c · 30 GiB gp3"]
            DRIVER -->|"CQL 9042"| N1
            DRIVER -->|"CQL 9042"| N2
            DRIVER -->|"CQL 9042"| N3
            N1 <-->|"gossip / internode"| N2
            N2 <-->|"gossip / internode"| N3
            N3 <-->|"gossip / internode"| N1
        end
        DRIVER -->|"AWS SDK"| DDB["DynamoDB event-log table"]
        DRIVER --> S3["S3 evidence bucket"]
        N1 --> CW["CloudWatch logs + metrics"]
        N2 --> CW
        N3 --> CW
        DRIVER --> CW
    end
```

Tuần 1 chỉ tạo các thành phần nền tảng không gồm EC2/DynamoDB. Chi tiết cổng mạng, CIDR, trách nhiệm từng thành phần và ranh giới triển khai nằm trong [tài liệu kiến trúc](tuan_1/docs/architecture.md).

## Quyết định thiết kế chính

- **Apache Cassandra là baseline:** yêu cầu đầu ra nêu `cassandra-stress`, RF=3 và các consistency level. ScyllaDB được giữ như hướng so sánh/mở rộng, không trộn hai engine trong cùng bộ đo cơ sở.
- **Ba AZ cho ba node:** mỗi node là một failure domain rõ ràng; `NetworkTopologyStrategy` với RF=3 đặt ba bản sao trong datacenter logic của Cassandra.
- **Public subnet nhưng không public inbound:** Learner Lab có thời lượng ngắn và NAT Gateway tạo chi phí cố định. EC2 có egress để cài package, quản trị qua Systems Manager với `LabInstanceProfile`; security group không mở SSH từ Internet.
- **Một driver độc lập:** `t3.medium` chạy ứng dụng và benchmark, tránh dùng CPU của Cassandra node làm client. Tổng 3 × 2 + 2 = **8 vCPU**.
- **Mô hình theo truy vấn:** Cassandra partition theo tenant/stream/ngày, DynamoDB dùng khóa tương đương; không dùng `Scan` làm luồng đọc chính.
- **Không coi consistency là tương đương tuyệt đối:** Cassandra consistency level điều chỉnh số replica phản hồi theo operation; DynamoDB cung cấp eventual/strong reads trong mô hình dịch vụ quản lý. Báo cáo hai hệ thống theo cùng SLO, không gán nhãn sai bản chất.

## Cấu trúc repository

```text
AWS_FinalTerm_UTE/
├── README.md
└── tuan_1/
    ├── README.md
    ├── docs/
    │   ├── FINAL_REPORT.md
    │   ├── SUBMISSION.md
    │   ├── WORKLOG.md
    │   └── architecture.md
    ├── infrastructure/
    │   └── week1-foundation.yaml
    ├── results/
    │   ├── README.md
    │   └── week1-live-verification.json   # có sau khi verify live
    └── scripts/
        ├── cleanup.ps1
        ├── deploy.ps1
        └── verify.ps1
```

## Triển khai và kiểm tra

Yêu cầu: PowerShell 7 hoặc Windows PowerShell 5.1, AWS CLI v2 và phiên AWS Learner Lab còn hiệu lực. Không lưu credentials trong repository.

```powershell
git clone https://github.com/UTESnake/AWS_FinalTerm_UTE.git
cd AWS_FinalTerm_UTE

# Xác nhận đúng tài khoản và phiên Lab
aws sts get-caller-identity --region us-east-1

# Tạo/cập nhật nền tảng Tuần 1 và tự chạy verify
.\tuan_1\scripts\deploy.ps1 -Region us-east-1 -Owner 24110345

# Đọc lại trạng thái bất kỳ lúc nào
.\tuan_1\scripts\verify.ps1 -Region us-east-1
```

`verify.ps1` kiểm tra stack, ba subnet/AZ, security group, S3 encryption/versioning/public access, gateway endpoint, `LabRole` và `LabInstanceProfile`; kết quả được ghi vào `tuan_1/results/week1-live-verification.json`.

Thu hồi toàn bộ nền tảng chỉ khi đã sao lưu minh chứng cần giữ:

```powershell
.\tuan_1\scripts\cleanup.ps1 -Region us-east-1 -ConfirmCleanup
```

Script cleanup yêu cầu cờ xác nhận, xóa object versions trong bucket rồi mới xóa stack. Khi sang Tuần 2, phải stop/terminate toàn bộ EC2 sau mỗi phiên; stop EC2 không xóa phí EBS.

## Đối chiếu yêu cầu Tuần 1

| Yêu cầu | Trạng thái | Sản phẩm |
| --- | --- | --- |
| Tìm hiểu EC2, EBS, DynamoDB, CloudWatch | Hoàn thành tài liệu | [FINAL_REPORT.md](tuan_1/docs/FINAL_REPORT.md) |
| Thiết kế kiến trúc | Hoàn thành | [architecture.md](tuan_1/docs/architecture.md) |
| Vẽ sơ đồ | Hoàn thành bằng Mermaid | [Sơ đồ](tuan_1/docs/architecture.md#sơ-đồ-kiến-trúc) |
| Dựng VPC | IaC + script deploy/verify | [Template](tuan_1/infrastructure/week1-foundation.yaml) |
| Dùng LabRole/LabInstanceProfile | Không tạo IAM mới; verify tài nguyên có sẵn | [deploy.ps1](tuan_1/scripts/deploy.ps1) |
| Dựng S3 | Mã hóa, versioning, BPA, HTTPS-only, lifecycle | [Template](tuan_1/infrastructure/week1-foundation.yaml) |
| Áp tag | `Project`, `Owner`, `Environment`, `Course`, `ManagedBy`, `Name` | [Quy ước tag](tuan_1/docs/FINAL_REPORT.md#6-nền-tảng-tuần-1-và-quy-ước-tag) |
| Kế hoạch 4 tuần và hướng nghiên cứu | Hoàn thành | [FINAL_REPORT.md](tuan_1/docs/FINAL_REPORT.md) |
| Worklog ít nhất 8 giờ/SV/tuần | Có bản nháp 8 giờ; SV phải xác nhận tính trung thực | [WORKLOG.md](tuan_1/docs/WORKLOG.md) |

## Bảo mật và chi phí

- Credentials chỉ nằm trong AWS CLI profile cục bộ; `.gitignore` chặn các định dạng secret phổ biến.
- Không mở `22`, `9042`, `7000` hoặc `7001` từ `0.0.0.0/0`.
- S3 từ chối HTTP, chặn toàn bộ public access, bật AES256 và versioning.
- Tuần 1 không tạo EC2, NAT Gateway hoặc DynamoDB table; VPC/IGW/security group không tạo tải tính toán thường trực. S3/CloudWatch chỉ có chi phí khi phát sinh lưu trữ/ghi log.
- Tuần 2 giới hạn đúng 4 EC2, 8 vCPU và 98 GiB EBS. Không chạy đồng thời tài nguyên ngoài kế hoạch.

## Tài liệu tham khảo chính

- [Apache Cassandra: replication và tunable consistency](https://cassandra.apache.org/doc/stable/cassandra/architecture/dynamo)
- [Apache Cassandra: cassandra-stress](https://cassandra.apache.org/doc/stable/cassandra/tooling/cassandra-stress.html)
- [Amazon DynamoDB read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)
- [EC2 IAM roles và instance profiles](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)
- [Amazon VPC Internet Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/working-with-igw.html)
- [Amazon S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
- [CloudWatch unified agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/QuickStartEC2Instance.html)

Repository nộp bài: [UTESnake/AWS_FinalTerm_UTE](https://github.com/UTESnake/AWS_FinalTerm_UTE).
