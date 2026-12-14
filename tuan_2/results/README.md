# Kết quả đo đạc và minh chứng thực tế Tuần 2

Thư mục `tuan_2/results/` lưu trữ toàn bộ dữ liệu gốc thu về từ cụm thực nghiệm trên AWS (`us-east-1`, Account `263713650682`) ngày `13/12/2026`:

- [healthy/](healthy/) — Dữ liệu raw từng thao tác (`2.700` dòng) khi đủ `3/3` node Cassandra `UN` đối sánh với DynamoDB, kèm 2 tệp log `cassandra-stress` (`CL=QUORUM`, `5.000` partitions, `16` threads).
- [degraded/](degraded/) — Dữ liệu raw từng thao tác (`1.200` dòng) khi dừng EC2 Node 3 (`i-0b2377c1e7be24970` → `DN`), kiểm chứng `ONE`, `QUORUM` (`100%`) và `ALL` (`0% Unavailable`).
- [charts/](charts/) — Bốn biểu đồ PNG độ phân giải cao được sinh từ dữ liệu thực tế bằng [generate_week2_artifacts.py](../scripts/generate_week2_artifacts.py).
- [screenshots/](screenshots/) — Tám ảnh chụp màn hình AWS Console & Learner Lab chứng minh dữ liệu S3 `week2/`, trạng thái teardown (`DELETE_COMPLETE`, `4` EC2 `Terminated`, DynamoDB `0` bảng), Billing Console (`$0.02`) và chi phí chốt cuối trên Learner Lab sau khi `End Lab` (`Used $0.2 of $50`).
- [aws_cost_explorer.json](aws_cost_explorer.json) — Kết quả truy vấn trực tiếp AWS Cost Explorer API trước khi xóa stack.
