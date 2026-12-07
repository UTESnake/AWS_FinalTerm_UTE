# Kiến trúc hệ thống: Cụm Apache Cassandra 3 node trên EC2 đối sánh với Amazon DynamoDB

Tài liệu này phân tách rõ **ranh giới hạ tầng nền tảng đã triển khai thực tế trong Tuần 1** (khung nét liền trên sơ đồ) và **kiến trúc mục tiêu toàn khóa Tuần 2–4** (khung nét đứt). Cách tách lớp cho phép nhóm kiểm chứng hoàn chỉnh mạng đa vùng sẵn sàng (3 Availability Zone), chính sách bảo mật Security Group, kênh lưu trữ minh chứng S3 và nhật ký CloudWatch trước khi khởi tạo cụm 4 máy ảo EC2 phát sinh chi phí tính theo giờ.

![Sơ đồ kiến trúc hệ thống](architecture.png)

*Hình 1. Sơ đồ kiến trúc tổng thể tại vùng `us-east-1` (Account `263713650682`). Phiên bản vector độ phân giải cao: [architecture.svg](architecture.svg).*

## 1. Sơ đồ luồng kỹ thuật (Mermaid)

```mermaid
flowchart TB
    TEAM["Nhóm sinh viên: Huỳnh Hồng Thủy (24110345) · Phạm Uyên Thư (24110348)<br/>AWS CLI + PowerShell + Python Boto3"]
    IAM["IAM Learner Lab có sẵn<br/>LabRole & LabInstanceProfile"]
    CFN["AWS CloudFormation<br/>Stack: cassandra-dynamodb-week1 (19 tài nguyên)"]
    TEAM -->|"Phiên STS tạm thời"| IAM
    TEAM -->|"Triển khai & kiểm chứng"| CFN

    subgraph REGION["AWS Region: us-east-1 (Account 263713650682)"]
        subgraph VPC["VPC 10.20.0.0/16 (vpc-0e07c466dca9165bd)"]
            IGW["Internet Gateway<br/>igw-01153a43a8855cc21"]
            RT["Public Route Table<br/>rtb-057d626f5b0666233"]
            S3EP["S3 Gateway Endpoint<br/>vpce-0539a85af3fbccb7a ($0/giờ)"]

            subgraph AZA["AZ us-east-1a · 10.20.10.0/24 (subnet-075a398a651817ae8)"]
                DRIVER["Driver & Benchmark (Tuần 2)<br/>t3.medium · 2 vCPU · 4 GiB RAM<br/>8 GiB encrypted gp3 · App SG"]
                N1["Cassandra Node 1 - Seed (Tuần 2)<br/>t3.large · 2 vCPU · 8 GiB RAM<br/>30 GiB encrypted gp3 · Cass SG"]
            end
            subgraph AZB["AZ us-east-1b · 10.20.20.0/24 (subnet-0742aa160cd819ebc)"]
                N2["Cassandra Node 2 - Seed (Tuần 2)<br/>t3.large · 2 vCPU · 8 GiB RAM<br/>30 GiB encrypted gp3 · Cass SG"]
            end
            subgraph AZC["AZ us-east-1c · 10.20.30.0/24 (subnet-0078f0e6acb111a18)"]
                N3["Cassandra Node 3 (Tuần 2)<br/>t3.large · 2 vCPU · 8 GiB RAM<br/>30 GiB encrypted gp3 · Cass SG"]
            end

            RT --> IGW
            RT --> S3EP
            DRIVER -->|"CQL TCP 9042"| N1
            DRIVER -->|"CQL TCP 9042"| N2
            DRIVER -->|"CQL TCP 9042"| N3
            N1 <-->|"Gossip/Replication TCP 7000-7001"| N2
            N2 <-->|"Gossip/Replication TCP 7000-7001"| N3
            N3 <-->|"Gossip/Replication TCP 7000-7001"| N1
        end

        DDB["Amazon DynamoDB (Tuần 2)<br/>Bảng event-log (PK + SK)<br/>Managed Multi-AZ"]
        S3["Amazon S3 Evidence Bucket (Tuần 1)<br/>cassandra-dynamodb-lab-263713650682-us-east-1-evidence<br/>AES256 · Versioning · BPA 4/4 · HTTPS-only"]
        CW["Amazon CloudWatch (Tuần 1 & 3)<br/>/aws/cassandra-dynamodb/cassandra-dynamodb-lab<br/>Retention 7 ngày"]

        DRIVER -->|"AWS SDK PutItem / Query"| DDB
        DRIVER -->|"Raw Benchmark CSV/JSON"| S3
        S3EP -->|"Tuyến nội bộ AWS"| S3
        N1 --> CW
        N2 --> CW
        N3 --> CW
        DRIVER --> CW
    end

    CFN --> VPC
    CFN --> S3
    CFN --> CW
    IAM -.->|"Gắn Instance Profile ở Tuần 2"| N1
    IAM -.-> N2
    IAM -.-> N3
    IAM -.-> DRIVER
```

## 2. Trách nhiệm từng thành phần và luồng dữ liệu đầu-cuối

| Bước | Thành phần | Trách nhiệm kỹ thuật | Đầu ra và minh chứng đối chiếu |
| ---: | --- | --- | --- |
| 1 | **CloudFormation IaC** | Khởi tạo toàn bộ mạng VPC, 3 Subnet, IGW, Route Table, 2 Security Groups, S3 Gateway Endpoint, S3 Bucket và CloudWatch Log Group với bộ 6 thẻ tag chuẩn | 19/19 tài nguyên `UPDATE_COMPLETE` trong [cfn_stack_resources.csv](../tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/cfn_stack_resources.csv) |
| 2 | **Event Writer & Driver (`t3.medium`)** | Sinh luồng bản ghi event-log xác định (`tenant_id`, `stream_id`, `event_date`, `event_time`, `event_id`, `payload`, `checksum`) và chạy `cassandra-stress` độc lập với tài nguyên CPU/đĩa của node DB | Tách biệt tải client khỏi cụm lưu trữ; giữ tổng vCPU đúng trần `8/8` |
| 3 | **Cụm Apache Cassandra (`3 × t3.large`)** | Phân bố dữ liệu trên vòng băm (token ring) trải qua 3 AZ (`us-east-1a/b/c`) với `NetworkTopologyStrategy`, `RF = 3`; xử lý ghi/đọc theo `ONE`, `QUORUM`, `ALL` | Lược đồ [cassandra-schema.cql](../tuan_1/infrastructure/cassandra-schema.cql) và ma trận Quorum |
| 4 | **Amazon DynamoDB** | Nhận cùng tập sự kiện qua khóa phân vùng `pk` và khóa sắp xếp `sk`; đối sánh đặc tính dịch vụ quản lý hoàn toàn (Serverless/Managed) và chế độ đọc Eventual vs Strong | Định nghĩa bảng [dynamodb-eventlog-schema.json](../tuan_1/infrastructure/dynamodb-eventlog-schema.json) |
| 5 | **Thử nghiệm chịu lỗi (Fault Injection)** | Chủ động dừng 1 node Cassandra (`2/3` node còn sống) và đo sự thay đổi thông lượng, độ trễ phân vị `p50/p95/p99` và tỷ lệ lỗi `UnavailableException` ở từng Consistency Level | Ma trận kiểm chứng định lý CAP trong [consistency_quorum_matrix.csv](../tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/consistency_quorum_matrix.csv) |
| 6 | **S3 Evidence Bucket & CloudWatch** | Lưu trữ bất biến kết quả đo, manifest cấu hình, mã băm SHA-256 trên S3 qua Gateway Endpoint nội bộ và tập trung log/metric vận hành về CloudWatch | 3 đối tượng S3 đã kiểm chứng SHA-256 và luồng log trong [week1-s3-cw-evidence.json](../tuan_1/results/week1-s3-cw-evidence.json) |

## 3. Thiết kế mạng và ma trận cô lập Security Group

| Thành phần mạng / Bảo mật | Định danh thực tế trên AWS (`us-east-1`) | Cấu hình CIDR / Giao thức / Cổng | Chính sách bảo mật và lý do thiết kế |
| --- | --- | --- | --- |
| **Project VPC** | `vpc-0e07c466dca9165bd` | `10.20.0.0/16` | Bật `EnableDnsSupport` và `EnableDnsHostnames` cho định danh nội bộ và VPC Endpoint |
| **Public Subnet A** | `subnet-075a398a651817ae8` | `10.20.10.0/24` (`us-east-1a`) | Chứa Cassandra Node 1 (Seed) và máy Driver `t3.medium` |
| **Public Subnet B** | `subnet-0742aa160cd819ebc` | `10.20.20.0/24` (`us-east-1b`) | Chứa Cassandra Node 2 (Seed) — miền lỗi độc lập thứ hai |
| **Public Subnet C** | `subnet-0078f0e6acb111a18` | `10.20.30.0/24` (`us-east-1c`) | Chứa Cassandra Node 3 — miền lỗi độc lập thứ ba |
| **Internet Gateway** | `igw-01153a43a8855cc21` | Tuyến `0.0.0.0/0` trên `rtb-057d626f5b0666233` | Cho phép EC2 tải gói cài đặt Cassandra/JDK chiều ra mà **không tốn phí NAT Gateway** ($0,045/giờ) |
| **S3 Gateway Endpoint** | `vpce-0539a85af3fbccb7a` | Prefix list S3 gắn vào `rtb-057d626f5b0666233` | Lưu lượng ghi/đọc S3 đi trên mạng trục AWS, miễn phí theo giờ |
| **Application SG** | `sg-04925539a7da21b24` | **Inbound: KHÔNG CÓ** · Outbound: All | Máy Driver chỉ chủ động mở kết nối ra CQL 9042, DynamoDB API và SSM; chặn mọi kết nối từ Internet |
| **Cassandra SG** | `sg-016c740b1b99c1cf3` | TCP `9042` từ `sg-04925539a7da21b24`<br/>TCP `7000–7001` từ `sg-016c740b1b99c1cf3` | Chỉ nhận truy vấn CQL từ tầng ứng dụng và gossip/TLS liên node trong cùng cụm; **tuyệt đối không mở cổng `22`, `9042`, `7000` ra `0.0.0.0/0`** |

> **Lưu ý kiến trúc cho bảo vệ vấn đáp:** Việc đặt EC2 trong subnet có tuyến ra Internet Gateway nhưng khóa hoàn toàn chiều vào (0 public inbound rules) và quản trị qua **AWS Systems Manager Session Manager** (`LabInstanceProfile`) là mô hình tối ưu chi phí chuẩn cho AWS Learner Lab: vừa loại bỏ bề mặt tấn công SSH/CQL công khai, vừa tránh khoản phí cố định khoảng $32,40/tháng của NAT Gateway. Trong môi trường sản xuất doanh nghiệp (Production), các node dữ liệu sẽ đặt ở Private Subnet kết hợp VPC Interface Endpoints cho SSM/CloudWatch và mã hóa mTLS liên node.

## 4. Ranh giới triển khai Tuần 1 so với Tuần 2–4

| Nhóm hạng mục | Đã triển khai và kiểm chứng live trong Tuần 1 | Triển khai ở Tuần 2–4 (trên nền tảng Tuần 1) |
| --- | --- | --- |
| **Mạng & Định tuyến** | VPC `10.20.0.0/16`, IGW, Public Route Table, 3 Subnet ở `us-east-1a/b/c`, S3 Gateway Endpoint | Không cần tạo lại; tái sử dụng trực tiếp Stack Outputs |
| **Bảo mật & IAM** | `CassandraSecurityGroup`, `ApplicationSecurityGroup`, S3 Bucket Policy chặn HTTP, BPA 4/4, xác minh `LabRole` & `LabInstanceProfile` | Gắn `LabInstanceProfile`, bắt buộc IMDSv2 (`HttpTokens=required`) trên 4 máy EC2 |
| **Compute & Lưu trữ khối** | **0 máy EC2, 0 GiB EBS** (chi phí compute Tuần 1 = **$0,00**) | 3 × `t3.large` (90 GiB gp3) + 1 × `t3.medium` (8 GiB gp3) = **8 vCPU, 98 GiB EBS** |
| **Cơ sở dữ liệu** | Thiết kế và khóa lược đồ [cassandra-schema.cql](../tuan_1/infrastructure/cassandra-schema.cql) & [dynamodb-eventlog-schema.json](../tuan_1/infrastructure/dynamodb-eventlog-schema.json) | Khởi tạo cụm Apache Cassandra `RF=3`, bảng DynamoDB và ứng dụng ghi event-log |
| **Lưu trữ minh chứng & Giám sát** | S3 Evidence Bucket (`AES256`, `Versioning`, 3 tệp SHA-256 verified) và CloudWatch Log Group (retention 7 ngày, đã ghi/đọc log kiểm chứng) | CloudWatch Unified Agent, Dashboard theo dõi CPU/RAM/Disk I/O và bộ kết quả benchmark 3 lượt/kịch bản |
