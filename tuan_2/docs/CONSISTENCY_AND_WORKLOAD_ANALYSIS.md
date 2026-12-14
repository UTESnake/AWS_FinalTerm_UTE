# Phân tích chuyên sâu Kết quả Thực nghiệm Tuần 2: Cơ chế Thất bại của `CL=ALL`, Động lực học Quorum và Hướng dẫn Chọn Consistency Level theo Workload

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*Group: Databases*)  
**Sinh viên thực hiện:** Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) · **GVHD:** ThS. Huỳnh Xuân Phụng  
**Nguồn số liệu thực nghiệm:** Cụm `3 × t3.large` (`RF=3`, `us-east-1a/b/c`) + `1 × t3.medium` Driver + bảng DynamoDB `cassandra-dynamodb-lab-events` ([week2_benchmark_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_benchmark_summary.csv)).

---

## 1. Giải thích cơ chế kỹ thuật: Vì sao `CL = ALL` thất bại 100% (`Unavailable`) khi mất 1 node?

Trong thực nghiệm dừng EC2 Node 3 (`i-0b2377c1e7be24970`, `10.20.30.32` tại `us-east-1c`), toàn bộ `200/200` lượt ghi và `200/200` lượt đọc ở `CL = ALL` đều thất bại với ngoại lệ `Unavailable`, tổng thời gian thực thi chỉ mất **`0,773 giây` (ghi)** và **`0,757 giây` (đọc)** — tức trung bình chỉ **`~3,8 ms/yêu cầu`**. Con số `~3,8 ms` này phản ánh chính xác cơ chế xử lý nội bộ của Apache Cassandra:

1. **Bước định vị Replica trên vòng băm (`TokenMetadata` + `NetworkTopologyStrategy`):**
   - Keyspace `eventlog` khai báo `'class': 'NetworkTopologyStrategy', 'dc1': 3` trên 3 rack (`us-east-1a`, `us-east-1b`, `us-east-1c`). Với mọi khóa phân vùng `((tenant_id, stream_id, event_date))`, thuật toán đặt bản sao luôn chọn đủ **3 node thuộc 3 AZ khác nhau** làm tập đích (*natural endpoints*).
2. **Bước tiền kiểm tra tính sẵn sàng (*Fail-Fast Availability Check*) tại Coordinator:**
   - Khi máy Driver gửi lệnh tới một Coordinator còn sống (`10.20.10.224` hoặc `10.20.20.140`), Coordinator kiểm tra trạng thái sống của 3 replica thông qua bộ phát hiện lỗi **Phi Accrual Failure Detector** của giao thức Gossip.
   - Do Node 3 đã chuyển sang trạng thái `DN` (`Down/Normal`), số bản sao đang sống chỉ còn $\text{alive} = 2$, trong khi `CL = ALL` yêu cầu $\text{required} = \text{RF} = 3$.
   - Vì $\text{alive} (2) < \text{required} (3)$, Coordinator **từ chối ngay lập tức (*fail-fast*)** bằng mã lỗi CQL `0x1000` (`UnavailableException: Cannot achieve consistency level ALL, required 3, alive 2`) mà **không gửi gói tin mạng tới các node khác và không chờ hết `write_request_timeout_in_ms` (2.000 ms)**. Nếu Node 3 mới vừa tắt và Gossip chưa kịp đánh dấu `DN`, các request đầu tiên sẽ bị `WriteTimeoutException`/`ReadTimeoutException`; còn khi Gossip đã hội tụ `DN`, mọi request `CL = ALL` đều bị chặn ngay tại RAM của Coordinator trong vài mili-giây.
3. **Vì sao Hinted Handoff không cứu được `CL = ALL`?**
   - Trong Cassandra, khi một replica tạm nghỉ, Coordinator có thể lưu tạm *hint* xuống đĩa cục bộ để phát lại sau khi node đó sống dậy (*Hinted Handoff*). Tuy nhiên, theo thiết kế đảm bảo cam kết nhất quán, **một bản ghi hint không được tính là một replica acknowledgement (`ack`) hợp lệ** cho Consistency Level của request hiện tại. Do đó `CL = ALL` bắt buộc cả 3 bản sao thực sự xác nhận ghi vào CommitLog/Memtable, nên mất 1 node đồng nghĩa độ sẵn sàng rơi xuống **0%**.
4. **Hệ quả xác suất đối với độ sẵn sàng toàn cụm:**
   - Nếu mỗi máy chủ EC2 độc lập có độ sẵn sàng $p$ (ví dụ $p = 99,9\%$), thì với `CL = ALL` trên `RF = 3`, cụm chỉ hoạt động khi cả 3 máy cùng sống: $A_{\text{ALL}} = p^3 \approx 99,7\%$ — **kém an toàn hơn cả việc chạy 1 máy chủ đơn lẻ** ($99,9\%$), vì bất kỳ sự kiện bảo trì, khởi động lại hay lỗi phần cứng nào ở 1 trong 3 AZ đều làm sập toàn bộ truy vấn `CL = ALL`.

---

## 2. Giải thích động lực học của `CL = QUORUM`, `CL = ONE` và đối sánh với DynamoDB

### 2.1 Vì sao `CL = QUORUM` giữ được cả Nhất quán mạnh lẫn 100% Sẵn sàng khi mất 1 AZ?
- Với $N = \text{RF} = 3$, ngưỡng đa số là $Q = \lfloor 3/2 \rfloor + 1 = 2$.
- Khi mất Node 3 (`us-east-1c`), hai replica tại `us-east-1a` và `us-east-1b` vẫn khỏe mạnh ($\text{alive} = 2 \ge Q$), giúp `200/200` lượt ghi và `200/200` lượt đọc ở `CL = QUORUM` đạt **100% thành công**.
- Đồng thời, theo nguyên lý chuồng bồ câu (*Pigeonhole Principle*), tập ghi $W = 2$ và tập đọc $R = 2$ luôn thỏa mãn **$W + R = 4 > N (3)$**: hai tập con kích thước 2 lấy từ tập 3 phần tử bắt buộc giao nhau tại ít nhất 1 node chứa timestamp mới nhất, nhờ đó loại bỏ hoàn toàn hiện tượng đọc dữ liệu cũ (*stale read*).
- **Giải thích biến thiên độ trễ giữa `3/3` và `2/3` nodes:** Ở đợt đo cụm khỏe (`3/3` nodes), `CL = QUORUM` có `mean = 8,249 ms` (ghi) và `9,610 ms` (đọc); sang đợt đo `2/3` nodes, độ trễ giảm xuống `4,614 ms` (ghi) và `4,597 ms` (đọc). Nguyên nhân không phải do cụm ít node chạy tốt hơn về dài hạn, mà do: (i) JVM JIT compiler và OS Page Cache trên Node 1 & Node 2 đã được làm nóng hoàn toàn sau `10.000` thao tác `cassandra-stress`, và (ii) Coordinator không còn định tuyến qua nhánh mạng sang AZ thứ 3 (`us-east-1c`). Tuy nhiên, rủi ro tiềm ẩn khi chạy ở trạng thái `2/3` là cụm đã **hết biên dự phòng lỗi** (nếu mất thêm 1 node nữa, `QUORUM` sẽ lập tức chuyển sang `Unavailable`), đồng thời Coordinator phải gánh thêm I/O lưu trữ *hints* cho Node 3 và cần chạy `nodetool repair` nếu Node 3 ngừng quá cửa sổ `max_hint_window_in_ms` (mặc định 3 giờ).

### 2.2 Bản chất đánh đổi giữa Cassandra và Amazon DynamoDB từ số đo thực tế
- **Độ trễ trung bình vs Độ trễ đuôi (`p99`):** Trên cụm khỏe `3/3` nodes, Cassandra `CL = ONE` có độ trễ ghi trung bình nhanh nhất (`5,876 ms`, nhanh hơn `PutItem` của DynamoDB ở `6,862 ms`) vì Coordinator chỉ cần chờ 1 replica cục bộ xác nhận trước khi trả lời client. Nhưng khi xét độ ổn định đuôi ở chiều đọc nhất quán mạnh, **DynamoDB `STRONG_READ` đạt `mean = 4,749 ms`, `p95 = 5,630 ms`, `p99 = 6,658 ms`**, vượt trội so với Cassandra `CL = QUORUM` (`mean = 9,610 ms`, `p99 = 20,141 ms`). Sự chênh lệch `p99` này đến từ chu kỳ thu gom rác JVM (GC), chi phí điều phối *digest read* liên AZ trên `t3.large` dùng chip mạng/CPU chia sẻ (*burstable*), so với tầng lưu trữ SSD NVMe đa thuê bao viết bằng ngôn ngữ hệ thống và giao thức Paxos nội bộ được AWS tối ưu sẵn của DynamoDB.
- **Khác biệt về quyền kiểm soát Consistency:** DynamoDB luôn ép buộc ghi đa số bền vững nội bộ ở mọi lệnh `PutItem` (người dùng không thể hạ mức ghi xuống tương đương `W = 1` để đổi lấy độ trễ cực thấp như Cassandra `CL = ONE`), nhưng bù lại AWS tự động thay thế storage node hỏng ngầm bên dưới mà ứng dụng không bao giờ phải can thiệp vận hành.

---

## 3. Ý nghĩa thực tiễn: Hướng dẫn chọn Consistency Level & Hệ cơ sở dữ liệu theo Workload

Bảng dưới đây tổng hợp quy tắc thiết kế kiến trúc rút ra trực tiếp từ dữ liệu thực nghiệm Tuần 2 (dữ liệu nguồn: [week2_workload_consistency_guide.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_workload_consistency_guide.csv)):

| Nhóm Workload thực tế | Cấu hình khuyến nghị | Minh chứng số đo Tuần 2 | Khả năng chịu lỗi | Lý do lựa chọn & Đánh đổi kỹ thuật |
| --- | --- | --- | --- | --- |
| **1. Telemetry, IoT Sensor, Clickstream, Raw Debug Logs** (tải ghi rất cao, ưu tiên AP) | **Cassandra `W=ONE, R=ONE`** (`RF=3`) | Write `mean 5,876 ms` (`166,61 ops/s`); `100%` avail khi mất 1 node | Chịu mất tới **2/3 nodes** (2 AZ) vẫn ghi/đọc được | Tối ưu hóa độ trễ ghi và tính sẵn sàng cực đại; chấp nhận cửa sổ nhất quán cuối cùng vài mili-giây ($W+R = 2 \le 3$) khi 1 bản sao cập nhật trễ |
| **2. Nhật ký sự kiện nghiệp vụ (Audit/Order Event-Log), Session Store, User Activity** (cần đọc-sau-ghi chính xác + uptime 24/7) | **Cassandra `W=QUORUM, R=QUORUM`** (hoặc `LOCAL_QUORUM` khi Multi-DC) | `cassandra-stress` `1.891` write / `2.363` read `op/s` (`p95 ~11–12 ms`); `100%` avail khi mất 1 node | Chịu mất **1/3 node** (1 AZ) hoặc bảo trì rolling restart không gián đoạn | Điểm cân bằng chuẩn Production: đảm bảo nhất quán mạnh ($W+R = 4 > 3$), đổi lại độ trễ đơn luồng tăng `+40,4%` so với `CL=ONE` |
| **3. Tác vụ đọc cực nhiều, ghi ít & yêu cầu nhất quán tức thì trên từng bản đọc** (*Read-heavy Configuration / Reference Table*) | **Cassandra `W=ALL, R=ONE`** *(chỉ khi chấp nhận khóa ghi lúc có sự cố node)* | Write `ALL` `7,750 ms` nhưng **`0%` avail khi mất 1 node**; Read `ONE` `7,095 ms` | Đọc chịu mất **2/3 nodes**, nhưng **Ghi sập hoàn toàn (`0%`)** nếu mất dù chỉ 1 node | Vẫn thỏa $W+R = 3+1 = 4 > 3$ với tốc độ đọc nhanh của `R=ONE`, nhưng **không khuyến nghị dùng `W=ALL` cho luồng ghi trực tuyến 24/7** vì rủi ro `UnavailableException` |
| **4. Ứng dụng Serverless / Microservices tải biến thiên (*Spiky*), đội ngũ vận hành nhỏ, yêu cầu SLA `p99 < 10 ms`** | **Amazon DynamoDB (`PAY_PER_REQUEST`, `STRONG_READ` / `EVENTUAL_READ`)** | `PutItem` `6,862 ms`; `STRONG_READ` `mean 4,749 ms`, **`p99 = 6,658 ms`** (`209,99 ops/s`) | AWS tự quản lý nhân bản 3 AZ và tự phục hồi node ngầm | Loại bỏ hoàn toàn chi phí vận hành cụm EC2 (`nodetool repair`, compaction, JVM tuning); trả tiền đúng theo request (`$0.0005` cho đợt test), độ ổn định `p99` vượt trội |
| **5. Hệ thống Big Data ghi liên tục quy mô lớn (*Sustained High-Write Time-Series*) & cần kiểm soát sâu tầng lưu trữ** | **Apache Cassandra trên EC2 (`RF=3`, `TWCS`, `CL=LOCAL_QUORUM`)** | Đa luồng `16` threads đạt `1.891` write `op/s`, `0` lỗi trên `3 × t3.large` | Chủ động kiểm soát topo rack/AZ và chiến lược nén `TWCS` theo ngày | Khi lưu lượng ghi đều đặn ở mức hàng nghìn–chục nghìn `ops/s` 24/7, chi phí EC2 cố định dự báo được và khả năng nén/xóa phân vùng theo cửa sổ thời gian (`TWCS`) linh hoạt hơn On-Demand WRU |
