# Báo cáo Tuần 1 — Cassandra/ScyllaDB trên EC2 so với DynamoDB

## 1. Tóm tắt

Tuần 1 hoàn thiện nền tảng cho đề tài cơ sở dữ liệu phân tán thiên về ghi. Sản phẩm gồm nghiên cứu EC2, EBS, VPC, IAM, S3, DynamoDB và CloudWatch; kiến trúc ba Cassandra node; mô hình event-log theo truy vấn; câu hỏi nghiên cứu và ma trận thực nghiệm; CloudFormation tạo VPC/S3/CloudWatch; script deploy, verify và cleanup.

Baseline được chọn là **Apache Cassandra** vì đầu ra bắt buộc dùng `cassandra-stress`, replication factor 3 và thử consistency level khi tắt một node. ScyllaDB có kiến trúc và API CQL liên quan nhưng không được trộn vào baseline Tuần 2–4; nếu còn ngân sách thời gian, nó là một nhánh mở rộng độc lập với cấu hình và kết quả tách riêng.

## 2. Mục tiêu và tiêu chí chấp nhận

| Mục tiêu Tuần 1 | Tiêu chí chấp nhận | Sản phẩm |
| --- | --- | --- |
| Hiểu dịch vụ bắt buộc | Nêu vai trò, trade-off và cách dùng trong đề tài | Mục 3 |
| Thiết kế kiến trúc | Có boundary, network, compute, storage, IAM, monitoring | [architecture.md](architecture.md) |
| Không vượt quota | ≤ 8 vCPU, ≤ 9 EC2, ≤ 100 GiB EBS | Mục 4.4 |
| Dựng foundation | Template tạo được VPC, S3, CloudWatch, SG và tags | [week1-foundation.yaml](../infrastructure/week1-foundation.yaml) |
| Dùng IAM đúng ràng buộc | Không tạo IAM mới; xác nhận LabRole/LabInstanceProfile | [deploy.ps1](../scripts/deploy.ps1) |
| Có bằng chứng | Verify đọc lại AWS và ghi JSON không chứa secret | [verify.ps1](../scripts/verify.ps1) |
| Quản lý cuối phiên | Có quy trình xóa stack an toàn | [cleanup.ps1](../scripts/cleanup.ps1) |

## 3. Nghiên cứu dịch vụ

### 3.1 Amazon EC2

EC2 chạy Cassandra vì đề tài cần quyền kiểm soát hệ điều hành, cấu hình JVM, topology, quá trình node và thao tác dừng một node. Ba `t3.large` cung cấp tổng 6 vCPU cho cluster; một `t3.medium` 2 vCPU làm event writer/benchmark driver. Tách driver tránh dùng CPU/disk của database node để tạo tải, giảm sai lệch phép đo.

Các instance Tuần 2 phải:

- gắn `LabInstanceProfile`, không lưu access key trên máy;
- bắt buộc IMDSv2;
- dùng EBS gp3 mã hóa và `DeleteOnTermination=true`;
- không mở SSH từ Internet, quản trị bằng Systems Manager nếu quyền Lab cho phép;
- đồng bộ thời gian và ghi version/config vào manifest trước benchmark;
- stop/terminate sau mỗi phiên.

### 3.2 Amazon EBS

Mỗi Cassandra node dùng 30 GiB gp3 mã hóa; driver dùng root volume 8 GiB. Tổng 98 GiB, còn dưới trần 100 GiB. gp3 tách cấu hình dung lượng khỏi baseline hiệu năng tốt hơn gp2 cho một bài benchmark có kiểm soát. Vì EBS gắn theo Availability Zone, mỗi volume đi cùng node của nó; đây không phải storage dùng chung giữa Cassandra nodes.

Dừng EC2 không xóa EBS và vẫn có thể phát sinh phí lưu trữ. Kết thúc vòng thực nghiệm phải quyết định rõ stop (giữ volume) hay terminate (xóa volume theo `DeleteOnTermination`).

### 3.3 Amazon VPC và security group

VPC `10.20.0.0/16` có ba subnet `/24` ở ba AZ. Môi trường lab dùng public subnet để EC2 có outbound cài package mà không cần NAT Gateway. “Public subnet” không đồng nghĩa public service: không có inbound `0.0.0.0/0`; CQL 9042 chỉ nhận từ application SG, internode 7000–7001 chỉ nhận từ Cassandra SG.

S3 Gateway Endpoint được thêm vào route table để traffic S3 có đường AWS-managed trong VPC. Endpoint loại Gateway không tạo chi phí theo giờ như interface endpoint.

### 3.4 IAM Learner Lab

Đề tài bắt buộc dùng `LabRole`/`LabInstanceProfile` có sẵn và không tạo IAM user/role. EC2 dùng instance profile để nhận temporary credentials. CloudFormation Tuần 1 không có resource `AWS::IAM::*`; script deploy gọi `get-role` và `get-instance-profile` trước khi tạo stack. Tuần 2 chỉ được pass đúng profile Lab được cấp.

### 3.5 Amazon S3

S3 giữ evidence thay vì làm database chính: benchmark raw JSON/CSV, manifests, cấu hình đã làm sạch secret, báo cáo và hash. Bucket bật:

- server-side encryption AES256;
- versioning;
- BucketOwnerEnforced;
- cả bốn Block Public Access controls;
- bucket policy từ chối non-TLS (`aws:SecureTransport=false`);
- lifecycle hủy multipart upload dang dở sau 7 ngày và xóa noncurrent version sau 30 ngày.

### 3.6 Amazon CloudWatch

CloudWatch thu metric EC2 mặc định và, từ Tuần 3, metric/log trong guest qua unified agent: CPU, memory, disk usage, disk I/O, network, Cassandra log, application latency/error. Log group Tuần 1 có retention 7 ngày để tránh giữ log vô thời hạn trong Lab.

### 3.7 Apache Cassandra

Cassandra phân phối partition theo token ring, sao chép dữ liệu theo replication strategy và cho phép chọn consistency level theo operation. Keyspace dùng `NetworkTopologyStrategy` và RF=3. Với ba replica:

- `ONE`: cần một replica phản hồi;
- `QUORUM`: cần đa số, tức hai replica;
- `ALL`: cần cả ba replica.

Khi dừng một node, dự kiến `ONE` và `QUORUM` vẫn có thể thành công nếu hai replica còn lại khỏe; `ALL` không đủ ba phản hồi và phải thất bại/timeout. Đây là giả thuyết cần đo, không phải kết quả được tuyên bố trước thực nghiệm.

`cassandra-stress` vẫn đáp ứng đầu ra môn học và hỗ trợ user profile cho schema/query riêng. Tài liệu Apache hiện ghi công cụ này đã deprecated và đề xuất NoSQLBench; do yêu cầu đề tài nêu rõ `cassandra-stress`, dự án dùng nó làm benchmark bắt buộc và có thể dùng NoSQLBench như kiểm tra chéo nếu thời gian cho phép.

### 3.8 Amazon DynamoDB

DynamoDB là baseline managed/serverless: không quản trị node, replication nội bộ, patch hoặc compaction. Bảng dùng key theo cùng access pattern với Cassandra. DynamoDB cung cấp eventually consistent read mặc định và strongly consistent read cho table/LSI qua tham số `ConsistentRead`; GSI không hỗ trợ strongly consistent read.

Để benchmark có ranh giới chi phí rõ, Tuần 2 sẽ chọn một capacity mode và ghi nó vào manifest. On-demand đơn giản cho workload biến động; provisioned giúp đặt trần throughput dễ đối chiếu hơn. Không đổi capacity mode giữa các lần đo trong cùng một bộ thí nghiệm.

## 4. Kiến trúc và mô hình dữ liệu

### 4.1 Thành phần

1. Ba Cassandra node, mỗi node ở một AZ, RF=3.
2. Một driver EC2 chạy event writer, `cassandra-stress` và chương trình đo DynamoDB.
3. Một DynamoDB table nhận cùng event logic.
4. S3 evidence bucket giữ raw result và manifest.
5. CloudWatch giữ metric/log trong cửa sổ thử nghiệm.

Sơ đồ đầy đủ: [architecture.md](architecture.md).

### 4.2 Access patterns

| Mã | Câu hỏi | Tần suất | Yêu cầu |
| --- | --- | --- | --- |
| AP1 | Ghi một event mới vào stream | rất cao | idempotent theo event ID |
| AP2 | Đọc N event mới nhất của một stream trong một ngày | cao | không scan toàn bảng |
| AP3 | Đọc event theo khoảng thời gian của stream | trung bình | thứ tự thời gian |
| AP4 | Tìm đúng một event khi biết stream/date/event ID | thấp | khóa xác định |

Không thiết kế truy vấn tùy ý theo mọi thuộc tính payload; wide-column/DynamoDB đều yêu cầu mô hình theo truy vấn.

### 4.3 Cassandra schema dự kiến

```sql
CREATE KEYSPACE eventlog
WITH replication = {
  'class': 'NetworkTopologyStrategy',
  'dc1': 3
};

CREATE TABLE eventlog.events_by_stream_day (
  tenant_id text,
  stream_id text,
  event_date date,
  event_time timestamp,
  event_id timeuuid,
  event_type text,
  payload text,
  checksum text,
  PRIMARY KEY ((tenant_id, stream_id, event_date), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC, event_id DESC);
```

Ngày nằm trong partition key để giới hạn kích thước partition. `event_time` và `event_id` làm clustering columns, phục vụ range query và thứ tự mới nhất trước.

### 4.4 DynamoDB key design dự kiến

| Thuộc tính | Giá trị |
| --- | --- |
| `pk` | `TENANT#<tenant>#STREAM#<stream>#DATE#<yyyy-mm-dd>` |
| `sk` | `TS#<ISO-8601>#EVENT#<event-id>` |
| dữ liệu | `event_type`, `payload`, `checksum`, `created_at`, `schema_version` |

AP2/AP3 dùng `Query` với `pk` và điều kiện trên `sk`; không dùng `Scan`. Item size và consumed capacity được ghi trong kết quả để tránh so sánh workload không tương đương.

### 4.5 Phân bổ giới hạn

| Tài nguyên | Số lượng | vCPU | EBS |
| --- | ---: | ---: | ---: |
| 3 × `t3.large` | 3 | 6 | 90 GiB |
| 1 × `t3.medium` | 1 | 2 | 8 GiB |
| **Tổng** | **4 EC2** | **8 vCPU** | **98 GiB** |

Kế hoạch đáp ứng trần đề tài. Tuần 1 không tạo bốn instance này.

## 5. Câu hỏi nghiên cứu và phương pháp thực nghiệm

### 5.1 Câu hỏi nghiên cứu

**RQ1.** Với cùng workload ghi event-log, throughput, p95 latency và error rate của Cassandra RF=3 thay đổi thế nào giữa CL `ONE`, `QUORUM`, `ALL` khi đủ ba node và khi dừng một node?

**RQ2.** Với cùng event schema và request rate, Cassandra tự quản lý và DynamoDB khác nhau thế nào về latency, throughput đạt được, error/throttle rate, chi phí quan sát được và thao tác vận hành?

**RQ3.** Chi phí của consistency/availability thể hiện ra sao: số replica acknowledgement ở Cassandra và eventually/strongly consistent read ở DynamoDB ảnh hưởng thế nào đến SLO đọc-sau-ghi?

### 5.2 Giả thuyết

- H1: tăng từ `ONE` lên `QUORUM`/`ALL` làm write latency tăng vì phải chờ thêm replica.
- H2: khi một Cassandra node dừng, `ONE`/`QUORUM` tiếp tục phục vụ phần lớn request nhưng `ALL` thất bại hoặc timeout.
- H3: DynamoDB giảm công sức vận hành và phục hồi node; kết quả hiệu năng phụ thuộc capacity mode, partition-key distribution và item size.
- H4: khóa phân vùng phân bố đều giúp cả hai hệ thống tránh hotspot tốt hơn một khóa stream đơn lẻ.

### 5.3 Biến và chỉ số

| Nhóm | Biến |
| --- | --- |
| Biến độc lập | engine, Cassandra CL, node state 3/3 hoặc 2/3, concurrency, request rate, read consistency DynamoDB |
| Biến kiểm soát | event count, payload size, key distribution, Region, instance type, EBS, warm-up, test duration |
| Biến phụ thuộc | throughput ops/s, p50/p95/p99 ms, success/error %, timeout/throttle, CPU, memory, disk I/O, network |
| Vận hành | thời gian deploy, số bước khôi phục, thời gian node rejoin, thời gian cleanup, chi phí phiên |

### 5.4 Ma trận tối thiểu

| Hệ thống | Trạng thái | Chế độ | Lặp |
| --- | --- | --- | ---: |
| Cassandra | 3/3 node | `ONE`, `QUORUM`, `ALL` | 3 lần/chế độ |
| Cassandra | 2/3 node | `ONE`, `QUORUM`, `ALL` | 3 lần/chế độ |
| DynamoDB | normal | write + eventual read | 3 lần |
| DynamoDB | normal | write + strong read | 3 lần |

Mỗi lượt có warm-up riêng; thứ tự kịch bản nên được luân phiên để giảm bias do burst credit/cache. Không chạy hai benchmark đồng thời. Raw output không bị ghi đè và phải có manifest chứa commit SHA, timestamp UTC, Region, instance/table config và hash input.

### 5.5 Nguyên tắc diễn giải

- Không so sánh `ALL` với “strong read” như hai cơ chế giống nhau.
- Không dùng một lượt chạy duy nhất làm kết luận.
- Báo cả phân phối latency và error rate, không chỉ average.
- Tách lỗi do client/timeout/throttle khỏi lỗi dữ liệu.
- Ghi rõ burstable instance credit và giới hạn Lab nếu ảnh hưởng kết quả.

## 6. Nền tảng Tuần 1 và quy ước tag

CloudFormation tạo VPC, IGW, route table, ba subnet, hai security groups, hai ingress rules, S3 bucket/policy, S3 Gateway Endpoint và CloudWatch Log Group. Template cố ý không tạo compute/database để review trước khi phát sinh chi phí.

| Tag | Giá trị mặc định | Mục đích |
| --- | --- | --- |
| `Name` | theo từng resource | dễ tìm trên Console |
| `Project` | `cassandra-dynamodb-lab` | gom tài nguyên dự án |
| `Owner` | `24110345` | truy trách nhiệm |
| `Environment` | `lab` | phân biệt môi trường |
| `Course` | `CloudComputing` | liên kết học phần |
| `ManagedBy` | `CloudFormation` | không chỉnh tay ngoài stack |

CloudFormation stack cũng nhận bộ tag này. Resource không hỗ trợ tags trực tiếp (route, association, bucket policy, SG ingress) được truy vết qua stack.

## 7. Bảo mật và quản lý phiên

- Chỉ dùng temporary credentials của Learner Lab; không commit `.aws/credentials`, `.env` hoặc token.
- S3 private, encrypted, versioned, HTTPS-only.
- Không public ingress; không tạo key pair/bastion.
- LabRole/Profile chỉ được đọc kiểm tra, không sửa policy.
- Evidence phải được rà secret trước commit.
- Tuần 2–4: sau demo/benchmark, dừng hoặc terminate toàn bộ EC2; kiểm tra EBS và Elastic IP còn sót; giữ DynamoDB/S3 chỉ khi cần bằng chứng.
- Cleanup Tuần 1 yêu cầu cờ `-ConfirmCleanup` và làm rỗng bucket versioned trước khi xóa stack.

## 8. Kết quả kiểm chứng cần lưu

Sau deploy, [verify.ps1](../scripts/verify.ps1) tạo `tuan_1/results/week1-live-verification.json` với:

1. account/principal ARN không bí mật và timestamp UTC;
2. stack status và outputs;
3. danh sách resource/status;
4. kết quả kiểm tra VPC tag, ba subnet/ba AZ;
5. security group không có public ingress;
6. S3 encryption, versioning, Block Public Access;
7. gateway endpoint state;
8. LabRole và LabInstanceProfile mapping.

Access key, secret key và session token không được ghi vào tệp.

## 9. Kế hoạch bốn tuần

| Tuần | Công việc | Definition of Done |
| --- | --- | --- |
| 1 | dịch vụ, kiến trúc, RQ, VPC/IAM/S3/tags, IaC | stack foundation và verification pass |
| 2 | 3 Cassandra nodes, driver, RF=3, event writer, DynamoDB table, baseline | ghi/đọc được hai hệ thống, có raw baseline |
| 3 | integration, SSM, CloudWatch agent/dashboard, automation, security | deploy/stop/verify lặp lại được, log/metric đầy đủ |
| 4 | kill one node, CL matrix, benchmark, cost, cleanup, report/video | ≥3 lượt/kịch bản, evidence + phân tích + demo ≤10 phút |

## 10. Hướng Phase 2, Phase 3 và nghiên cứu mở rộng

- **Phase 2:** multi-datacenter/two Regions. Cần thiết kế RF theo DC, `LOCAL_QUORUM`, latency liên vùng và chi phí data transfer. DynamoDB đối chứng bằng Global Tables. Chỉ thực hiện nếu được GVHD duyệt vì chi phí/quota tăng.
- **Phase 3:** repair, compaction, tombstone, capacity planning, disk watermark, rolling operation và tối ưu CloudWatch.
- **Nghiên cứu mở rộng:** kiểm chứng CAP/PACELC qua partition/failure có kiểm soát, hoặc so sánh Apache Cassandra với ScyllaDB bằng cùng schema/workload nhưng bộ kết quả riêng.

## 11. Rủi ro và giảm thiểu

| Rủi ro | Tác động | Giảm thiểu |
| --- | --- | --- |
| Learner Lab token hết hạn | deploy/benchmark gián đoạn | kiểm tra STS đầu phiên; không chạy dài hơn thời gian Lab |
| t3 burst credit | latency biến động | ghi CPU credit metric, warm-up và lặp 3 lần |
| public IP bị hiểu là public DB | rủi ro bảo mật | không inbound public, chỉ SG-to-SG, quản trị qua SSM |
| partition hotspot | sai lệch benchmark | nhiều tenant/stream, phân bố khóa xác định |
| EBS còn sau stop | tiếp tục chi phí | inventory cuối phiên; terminate khi không cần state |
| kết luận consistency sai | báo cáo thiếu chính xác | tách Cassandra CL khỏi DynamoDB read consistency |

## 12. Tài liệu tham khảo

1. Apache Cassandra, [Dynamo architecture: replication and tunable consistency](https://cassandra.apache.org/doc/stable/cassandra/architecture/dynamo).
2. Apache Cassandra, [Data Definition / NetworkTopologyStrategy](https://cassandra.apache.org/doc/latest/cassandra/developing/cql/ddl.html).
3. Apache Cassandra, [cassandra-stress](https://cassandra.apache.org/doc/stable/cassandra/tooling/cassandra-stress.html).
4. AWS, [IAM roles for Amazon EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html).
5. AWS, [Create and encrypt Amazon EBS volumes](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-volume.html).
6. AWS, [Add Internet access to a VPC subnet](https://docs.aws.amazon.com/vpc/latest/userguide/working-with-igw.html).
7. AWS, [DynamoDB read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html).
8. AWS, [DynamoDB on-demand capacity](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/on-demand-capacity-mode.html).
9. AWS, [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html).
10. AWS, [CloudWatch unified agent for EC2](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/QuickStartEC2Instance.html).
