# Kịch bản Quay Video Demo Đồ án (Tổng thời lượng: 08:45 / Tối đa 10:00)

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*Group: Databases*)  
**Nhóm thực hiện:** Huỳnh Hồng Thủy (`24110345`) · Phạm Uyên Thư (`24110348`)  
**Video Demo đã xuất bản (Google Drive):** [https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing](https://drive.google.com/file/d/1YcY7w1UPGZJwvPAQJif72zoSX203v0Mm/view?usp=sharing)  
**Môi trường quay:** AWS Academy Learner Lab (`Account 2637-1365-0682`, Region `us-east-1`), OBS Studio (1080p, 30 fps, bật micro thuyết minh, cắt bỏ khung OBS ở đầu và cuối video).

---

## Checklist yêu cầu bắt buộc xuất hiện trong video

- [ ] Góc trên bên phải **AWS Console** luôn thấy rõ **`Account ID: 2637-1365-0682`** và **`United States (N. Virginia) us-east-1`**.
- [ ] Hiển thị CloudFormation IaC (`CREATE_COMPLETE`) và 4 EC2 (`3 × t3.large` trên `1a/1b/1c` + `1 × t3.medium`) đúng hạn mức `8/8 vCPU`, `68/100 GiB EBS gp3 Encrypted`.
- [ ] Hiển thị `nodetool status` (3 node `UN`, `RF=3`) và bảng `eventlog.events_by_stream_day`.
- [ ] Chạy ứng dụng ghi/đọc Event-Log (AP1–AP4, bộ dữ liệu Apache LogHub) & đối sánh trực tiếp với bảng DynamoDB `cassandra-dynamodb-lab-events`.
- [ ] Tiêm lỗi tắt 1 node Cassandra (`systemctl stop cassandra`): chứng minh `CL=ONE` & `CL=QUORUM` giữ `100%` ($W+R=4>3$) trong khi `CL=ALL` báo lỗi tức thì `UnavailableException` (`0%`).
- [ ] Hiển thị CloudWatch Dashboard / Log Streams / Alarm chuyển trạng thái `ALARM` và quy trình tự phục hồi `nodetool repair -pr`.
- [ ] Thực hiện teardown stack (`DELETE_COMPLETE`), xác nhận `0` EC2 đang chạy và hiển thị màn hình chi phí Billing / Learner Lab.

---

## Phân cảnh chi tiết theo mốc thời gian

| Mốc thời gian | Phân cảnh | Người thuyết minh | Thao tác hiển thị trên màn hình | Thông điệp kỹ thuật chính |
| --- | --- | --- | --- | --- |
| `00:00 – 00:45` | **1. Mở đầu & Tiền xử lý LogHub** | Huỳnh Hồng Thủy | Hiển thị sơ đồ `docs/architecture.png`; cắt gọn clip chạy `xu_ly_apache.py` chuẩn hóa `Apache.tar.gz` thành `52.004` dòng `apache_eventlog.csv`. | Giới thiệu bài toán Event-Log chịu tải ghi cao; chứng minh lược đồ 12 cột khớp 1-1 giữa CQL và DynamoDB. |
| `00:45 – 02:00` | **2. Triển khai IaC & Bảo mật AWS** | Huỳnh Hồng Thủy | Mở AWS Console (`2637-1365-0682`, `us-east-1`): CloudFormation (`week1` + `week4` `CREATE_COMPLETE`), EC2 (`3×t3.large` + `1×t3.medium`), Security Group (`0` rule `0.0.0.0/0`, `0` cổng `22`), EBS `Encrypted=true`, DynamoDB `SSE + PITR + TTL`. | Khẳng định 100% hạ tầng bằng CloudFormation, Zero-SSH SSM, `IMDSv2 required`, `68/100 GiB` EBS sau tối ưu Tuần 4. |
| `02:00 – 03:30` | **3. Kiểm chứng Cụm Cassandra `RF=3` & AP1–AP4** | Phạm Uyên Thư | Kết nối SSM Session Manager vào Node 1 & Driver: chạy `nodetool status` (`3/3 UN`), `cqlsh -e "DESCRIBE KEYSPACE eventlog;"`, chạy `week4_overall_test.py --mode acceptance --count 1000`. | Chứng minh 3 replica phân tán 3 AZ (`dc1=3`), 4 mẫu truy vấn AP1–AP4 đạt `100%` khớp `SHA-256` trên cả Cassandra và DynamoDB (`0` lệnh `Scan`). |
| `03:30 – 05:30` | **4. Tiêm lỗi Tắt 1 Node & Kiểm chứng CAP** | Phạm Uyên Thư | Dừng Node 3 (`systemctl stop cassandra`), chạy `nodetool status` thấy `1 DN / 2 UN`; chạy `week4_overall_test.py --mode cap --stage degraded_2_nodes`. | Chỉ rõ kết quả: `CL=ONE` & `CL=QUORUM` đạt `100%` ($W+R=4>3$), còn `CL=ALL` fail-fast `UnavailableException` (`0%`) tại RAM Coordinator vì Hinted Handoff không tính là `ack`. |
| `05:30 – 07:00` | **5. Giám sát CloudWatch & Tự phục hồi** | Huỳnh Hồng Thủy | Mở CloudWatch Alarms (`sli-unavailable-errors` ở trạng thái `ALARM`), Log Streams và Dashboard; khởi động lại Node 3 + chạy `nodetool repair -pr eventlog`; chạy lại kiểm thử `healed_3_nodes`. | Chứng minh vòng phản hồi `Healthy → Fault (ALARM) → Self-Healed`, `CL=ALL` quay về `100%` sau đồng bộ Merkle Tree. |
| `07:00 – 08:45` | **6. FinOps, Teardown & Kết luận** | Cả hai thành viên | Mở biểu đồ Break-Even TCO (`02_week4_tco_breakeven_analysis.png`), chạy `aws cloudformation delete-stack`, show `DELETE_COMPLETE`, EC2 `Terminated`, Billing Console (`~$0.34 / $50`). | Chốt điểm hòa vốn DynamoDB vs Cassandra (`~85 ops/s` On-Demand / `~370 ops/s` Provisioned), xác nhận `8/8` chốt Zero-Leak Cleanup PASS. |

---

## Lưu ý hậu kỳ trước khi nộp
1. Cắt bỏ 2 giây đầu/cuối có giao diện OBS Studio bằng Clipchamp / CapCut / `ffmpeg -ss 00:00:02 -i raw.mp4 -c copy final_demo.mp4`.
2. Kiểm tra âm lượng thuyết minh rõ ràng, tốc độ nói vừa phải, phóng to cỡ chữ terminal (`14–16pt`) để GVHD đọc rõ bảng `nodetool status` và kết quả CSV.
3. Đăng tải video lên YouTube (chế độ *Unlisted*) hoặc Google Drive (mở quyền xem) và gắn liên kết vào mục báo cáo Tuần 4 trên cổng nộp bài.
