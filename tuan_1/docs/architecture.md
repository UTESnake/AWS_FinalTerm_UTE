# Kiến trúc hệ thống Cassandra trên EC2 so với DynamoDB

Tài liệu này tách rõ **kiến trúc mục tiêu bốn tuần** và **tài nguyên thực sự tạo trong Tuần 1**. CloudFormation Tuần 1 chỉ dựng nền tảng mạng, S3 và CloudWatch; các EC2/DynamoDB trong sơ đồ là đầu vào đã khóa cho Tuần 2.

## Sơ đồ kiến trúc

```mermaid
flowchart TB
    STUDENT["Sinh viên<br/>AWS CLI + PowerShell"]
    IAM["LabRole / LabInstanceProfile<br/>Learner Lab quản lý"]
    CFN["AWS CloudFormation<br/>week1 foundation"]
    STUDENT -->|"temporary session"| IAM
    STUDENT --> CFN

    subgraph REGION["AWS Region: us-east-1"]
        subgraph VPC["VPC 10.20.0.0/16"]
            IGW["Internet Gateway<br/>outbound package install"]
            RT["Public route table"]
            S3EP["S3 Gateway Endpoint"]

            subgraph AZA["Availability Zone A · 10.20.10.0/24"]
                N1["Cassandra node 1<br/>t3.large · 2 vCPU<br/>30 GiB encrypted gp3"]
                DRIVER["Event writer + benchmark<br/>t3.medium · 2 vCPU<br/>8 GiB encrypted gp3"]
            end
            subgraph AZB["Availability Zone B · 10.20.20.0/24"]
                N2["Cassandra node 2<br/>t3.large · 2 vCPU<br/>30 GiB encrypted gp3"]
            end
            subgraph AZC["Availability Zone C · 10.20.30.0/24"]
                N3["Cassandra node 3<br/>t3.large · 2 vCPU<br/>30 GiB encrypted gp3"]
            end

            RT --> IGW
            RT --> S3EP
            DRIVER -->|"CQL TCP 9042"| N1
            DRIVER -->|"CQL TCP 9042"| N2
            DRIVER -->|"CQL TCP 9042"| N3
            N1 <-->|"internode TCP 7000–7001"| N2
            N2 <-->|"internode TCP 7000–7001"| N3
            N3 <-->|"internode TCP 7000–7001"| N1
        end

        DDB["Amazon DynamoDB<br/>event-log table"]
        S3["S3 evidence bucket<br/>raw metrics · reports · manifests"]
        CW["Amazon CloudWatch<br/>logs · metrics · dashboard"]

        DRIVER -->|"PutItem / BatchWriteItem"| DDB
        DRIVER -->|"benchmark JSON/CSV"| S3
        N1 -->|"unified agent"| CW
        N2 -->|"unified agent"| CW
        N3 -->|"unified agent"| CW
        DRIVER -->|"application metrics"| CW
        S3EP --> S3
    end

    CFN --> VPC
    CFN --> S3
    CFN --> CW
    IAM -.->|"attached in Week 2"| N1
    IAM -.-> N2
    IAM -.-> N3
    IAM -.-> DRIVER
```

## Luồng dữ liệu

| Bước | Thành phần | Hoạt động | Đầu ra có thể kiểm chứng |
| ---: | --- | --- | --- |
| 1 | Event writer | Tạo event có `tenant_id`, `stream_id`, `event_time`, `event_id`, payload và checksum | Manifest đầu vào cố định |
| 2 | Cassandra driver | Ghi cùng event vào keyspace RF=3 ở CL `ONE`, `QUORUM` hoặc `ALL` | latency, success/error, coordinator |
| 3 | AWS SDK | Ghi event tương đương vào DynamoDB, có cùng khóa logic | consumed capacity, latency, status code |
| 4 | Benchmark runner | Chạy warm-up và ba lần đo cho từng kịch bản | raw JSON/CSV có timestamp và cấu hình |
| 5 | Fault experiment | Dừng một Cassandra node rồi lặp lại ma trận consistency | availability/error rate và recovery time |
| 6 | CloudWatch/S3 | Thu CPU, disk, network, Cassandra/application logs và lưu evidence | metric export, log, manifest, hash |

Không dùng chung một phép đo để khẳng định hai dịch vụ có consistency tương đương. DynamoDB không cho phép người dùng chủ động “tắt một storage node”; failure experiment một node chỉ áp dụng cho Cassandra. DynamoDB được đánh giá bằng cùng workload/SLO và các lựa chọn eventually/strongly consistent read mà dịch vụ cung cấp.

## Thiết kế mạng

| Thành phần | CIDR / cổng | Quy tắc |
| --- | --- | --- |
| VPC | `10.20.0.0/16` | DNS support và DNS hostnames bật |
| Subnet A | `10.20.10.0/24` | node 1 và driver |
| Subnet B | `10.20.20.0/24` | node 2 |
| Subnet C | `10.20.30.0/24` | node 3 |
| Cassandra SG | TCP `7000–7001` | source là chính Cassandra SG |
| Cassandra SG | TCP `9042` | source chỉ là application SG |
| Application SG | không inbound | outbound cho CQL, AWS APIs và package repositories |
| SSH `22` | không mở | quản trị qua Systems Manager và `LabInstanceProfile` |

Public subnet là lựa chọn có chủ đích cho môi trường lab: tránh chi phí NAT Gateway, trong khi security group vẫn chặn toàn bộ inbound công khai. Production nên dùng private subnet, NAT/egress kiểm soát hoặc VPC endpoints phù hợp, TLS internode/client, Secrets Manager và IAM least privilege riêng.

## Phân bổ tài nguyên và giới hạn

| Vai trò | Số lượng | Loại | vCPU/instance | EBS/instance | Tổng vCPU | Tổng EBS |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Cassandra | 3 | `t3.large` | 2 | 30 GiB gp3 | 6 | 90 GiB |
| Driver | 1 | `t3.medium` | 2 | 8 GiB gp3 | 2 | 8 GiB |
| **Tổng** | **4** |  |  |  | **8** | **98 GiB** |

Kế hoạch nằm trong giới hạn đề tài: tối đa 9 EC2, tổng vCPU đồng thời không vượt 8 cho đề tài này và EBS không vượt 100 GiB. Không tạo thêm bastion host.

## Ranh giới triển khai Tuần 1

| Đã tạo bằng IaC | Chưa tạo trong Tuần 1 |
| --- | --- |
| VPC, IGW, route table, 3 subnet, route associations | 3 Cassandra EC2 |
| Cassandra/application security groups | benchmark driver EC2 |
| S3 gateway endpoint | DynamoDB table |
| S3 evidence bucket và bucket policy | Cassandra keyspace/table |
| CloudWatch log group | CloudWatch agent/dashboard/alarms |
| Stack tags và resource tags | fault experiment và benchmark |

Việc tách nền tảng khỏi compute giúp review kiến trúc và bảo mật trước khi bật các tài nguyên phát sinh chi phí theo giờ.
