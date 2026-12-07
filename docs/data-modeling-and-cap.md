# Mô hình dữ liệu theo truy vấn và phương pháp thực nghiệm định lý CAP

Đề tài yêu cầu nắm vững ba trụ cột của cơ sở dữ liệu phân tán cột rộng (distributed wide-column databases): **Replication Factor (RF)**, **Consistency Level (CL)** và **Query-Driven Data Modeling**, đồng thời đối sánh định lượng với dịch vụ NoSQL quản lý hoàn toàn **Amazon DynamoDB** trên cùng bài toán ghi nhật ký sự kiện tốc độ cao (*high-write event-log workload*).

## 1. Thiết kế mô hình dữ liệu theo mẫu truy vấn (Query-Driven Data Modeling)

Khác với cơ sở dữ liệu quan hệ (RDBMS) chuẩn hóa theo thực thể rồi kết nối (`JOIN`) lúc đọc, cả Apache Cassandra và Amazon DynamoDB đều đòi hỏi thiết kế bảng xuất phát trực tiếp từ các mẫu truy vấn (Access Patterns) đã biết trước để đạt độ trễ một chữ số mili-giây ở tải ghi cao.

### 1.1 Bốn mẫu truy vấn chuẩn của ứng dụng Event-Log

| Mã | Mẫu truy vấn (Access Pattern) | Tần suất | Yêu cầu kỹ thuật & SLO |
| --- | --- | --- | --- |
| **AP1** | Ghi nối tiếp một sự kiện mới của một luồng (`stream_id`) thuộc một đơn vị (`tenant_id`) | Rất cao (80–90% tải) | Ghi tuần tự không khóa (append-only), idempotent theo định danh sự kiện |
| **AP2** | Truy xuất `N` sự kiện mới nhất của một luồng trong ngày hiện hành | Cao | Đọc tuần tự trong đúng 1 phân vùng, sắp xếp giảm dần theo thời gian, **cấm quét toàn bảng (`Scan` / `ALLOW FILTERING`)** |
| **AP3** | Truy xuất các sự kiện của một luồng trong khoảng thời gian `[t_start, t_end]` của một ngày | Trung bình | Cắt lát (range slice) trực tiếp trên khóa sắp xếp / clustering key |
| **AP4** | Tra cứu chính xác một sự kiện khi biết `(tenant_id, stream_id, event_date, event_time, event_id)` | Thấp | Tra cứu điểm xác định $O(1)$ theo khóa đầy đủ |

### 1.2 Ánh xạ sang Apache Cassandra (Wide-Column Partition + Clustering Key)

Lược đồ đầy đủ được lưu tại [cassandra-schema.cql](../tuan_1/infrastructure/cassandra-schema.cql):

- **Keyspace:** `NetworkTopologyStrategy` với `'dc1': 3` (`RF = 3`). Cassandra nhận biết rack/AZ thông qua `Ec2Snitch`, đảm bảo mỗi bản sao của một partition được đặt trên một Availability Zone khác nhau (`us-east-1a`, `us-east-1b`, `us-east-1c`).
- **Composite Partition Key `((tenant_id, stream_id, event_date))`:** Đưa `event_date` vào khóa phân vùng giúp đóng khung kích thước mỗi partition theo ngày (*time-bucketing*), ngăn ngừa lỗi *unbounded wide partition* khi luồng sự kiện ghi liên tục nhiều tuần, đồng thời phân tán tải ghi đều qua vòng băm Murmur3Partitioner khi có nhiều cặp `(tenant_id, stream_id)`.
- **Clustering Columns `event_time DESC, event_id DESC`:** Sắp xếp vật lý các dòng trong SSTable theo thứ tự mới nhất trước, giúp truy vấn AP2 (`LIMIT N`) đọc ngay đầu phân vùng và `event_id` (`timeuuid`) khử trùng lặp khi hai sự kiện có cùng mili-giây.
- **Chiến lược nén `TimeWindowCompactionStrategy` (TWCS, cửa sổ 1 ngày):** Thiết kế chuyên biệt cho dữ liệu chuỗi thời gian/event-log, nhóm các SSTable theo khung thời gian để giảm khuếch đại ghi (Write Amplification) so với `SizeTieredCompactionStrategy`.

### 1.3 Ánh xạ tương đương sang Amazon DynamoDB (Composite Primary Key)

Cấu hình bảng chuẩn được lưu tại [dynamodb-eventlog-schema.json](../tuan_1/infrastructure/dynamodb-eventlog-schema.json):

| Khóa / Thuộc tính | Định dạng giá trị | Vai trò tương đương với Cassandra |
| --- | --- | --- |
| **Partition Key (`pk`)** | `TENANT#<tenant_id>#STREAM#<stream_id>#DATE#<YYYY-MM-DD>` | Tương đương 1-1 với composite partition key `(tenant_id, stream_id, event_date)`, phân bổ đều qua các storage partition nội bộ của DynamoDB |
| **Sort Key (`sk`)** | `TS#<ISO8601_UTC_MS>#EVENT#<event_uuid>` | Bảo toàn thứ tự từ điển theo thời gian; hỗ trợ `Query` với `ScanIndexForward=false` (AP2) và toán tử `BETWEEN` (AP3) |
| **Thuộc tính dữ liệu** | `event_type`, `source_host`, `severity`, `payload_bytes`, `payload`, `checksum`, `schema_version` | Giữ kích thước bản ghi (ví dụ `1 KB` chuẩn hóa) giống hệt payload ghi vào Cassandra để phép so sánh thông lượng/chi phí công bằng |

## 2. Cơ sở lý thuyết Quorum và so sánh bản chất Consistency

Với hệ số nhân bản $N = \text{RF} = 3$, gọi $W$ là số bản sao phải xác nhận trước khi lệnh ghi trả kết quả thành công và $R$ là số bản sao tham gia phản hồi lệnh đọc:

$$W + R > N \implies W + R > 3$$

Khi bất đẳng thức $W + R > 3$ thỏa mãn, tập bản sao vừa ghi và tập bản sao được đọc chắc chắn giao nhau ít nhất 1 node chứa bản ghi mới nhất (*strong read-after-write overlap*).

![Mô hình Quorum và chịu lỗi RF=3](../tuan_1/results/charts/03_rf3_quorum_fault_tolerance.png)

*Hình 2. Đối chiếu số lượng replica xác nhận ($W, R$) và khả năng chịu lỗi khi tắt node ở `RF = 3`. Nguồn: [consistency_quorum_matrix.csv](../tuan_1/docs/Bao_cao_tuan_1_CSV_24110345_24110348/consistency_quorum_matrix.csv).*

### Lưu ý học thuật quan trọng khi so sánh Cassandra và DynamoDB

- **Không đồng nhất `CL = ALL` của Cassandra với `ConsistentRead = true` của DynamoDB:** Trong DynamoDB, mọi lệnh ghi `PutItem` đã được dịch vụ xác nhận bền vững qua đa số replica lưu trữ nội bộ (Paxos quorum trải trên nhiều AZ) trước khi trả HTTP 200; người dùng không thể hạ mức bền vững ghi xuống `W = 1` như `CL = ONE`, và cũng không thể tắt 1 storage node nội bộ của AWS. Tham số `ConsistentRead = true` chỉ yêu cầu DynamoDB đọc từ leader/quorum hiện hành (tiêu tốn `1,0 RCU` cho mỗi 4 KB) thay vì đọc bất kỳ replica nào (`0,5 RCU` cho mỗi 4 KB khi `ConsistentRead = false`).
- **Lựa chọn Apache Cassandra làm baseline thay vì trộn lẫn ScyllaDB:** Đề bài ghi `Cassandra/ScyllaDB` và yêu cầu sản phẩm cụ thể có `cassandra-stress`, keyspace `RF = 3` và thử nghiệm tắt 1 node theo các Consistency Level. Nhóm chọn **Apache Cassandra** làm hệ quy chiếu cơ sở xuyên suốt Tuần 2–4 để bảo đảm tính nhất quán của biến độc lập; kiến trúc thread-per-core C++ không dùng JVM GC của ScyllaDB được phân tích trong báo cáo như nhánh mở rộng/đối sánh kiến trúc mà không trộn lẫn hai engine trong cùng một bảng số đo cơ sở.

## 3. Câu hỏi nghiên cứu và ma trận thực nghiệm (Tuần 2–4)

1. **RQ1 (Đánh đổi CAP nội tại trên Cassandra RF=3):** Khi giữ cố định tốc độ ghi và kích thước bản ghi `1 KB`, độ trễ phân vị (`p50`, `p95`, `p99`), thông lượng (`ops/s`) và tỷ lệ lỗi thay đổi như thế nào giữa `ONE`, `QUORUM` và `ALL` ở hai trạng thái: cụm khỏe (`3/3` node) và cụm bị dừng 1 node (`2/3` node)?
2. **RQ2 (Tự vận hành IaaS so với Serverless Managed NoSQL):** Với cùng lược đồ event-log và mẫu tải `AP1 + AP2`, cụm Cassandra `3 × t3.large` khác biệt ra sao so với bảng Amazon DynamoDB về độ ổn định độ trễ đuôi (`p99`), chi phí quy đổi theo phiên và khối lượng thao tác vận hành/khôi phục sự cố?
3. **RQ3 (Chi phí của tính nhất quán đọc):** Chế độ đọc `QUORUM` trên Cassandra và `ConsistentRead = true` trên DynamoDB làm tăng độ trễ đọc và lượng tài nguyên tiêu thụ bao nhiêu phần trăm so với đọc `ONE` / `ConsistentRead = false`?

Mỗi ô trong ma trận thử nghiệm (Cassandra `3/3` × 3 CL, Cassandra `2/3` × 3 CL, DynamoDB Eventual vs Strong) sẽ được thực thi tối thiểu **3 lượt lặp độc lập** sau pha làm nóng (warm-up), lưu nguyên bản raw log kèm manifest SHA-256 lên S3 Evidence Bucket đã dựng ở Tuần 1.
