# Tuần 3: Tích hợp Đầu-Cuối, Cứng hóa Bảo mật, Giám sát CloudWatch Unified Agent và Tự động hóa Tự phục hồi qua AWS SSM (Group: Databases)

**Huỳnh Hồng Thủy (`24110345`)**, **Phạm Uyên Thư (`24110348`)** — Học phần Điện toán đám mây (Cloud Computing Đợt 2, HK1 2026–2027). GVHD: **ThS. Huỳnh Xuân Phụng**.

[Báo cáo thực nghiệm Tuần 3](docs/FINAL_REPORT.md) · [Báo cáo Tổng hợp](../BAO_CAO.md) · [Tổng quan dự án](../README.md) · [Kiến trúc & Mạng 3 AZ](../docs/architecture.md) · [Mô hình dữ liệu & CAP](../docs/data-modeling-and-cap.md) · [Danh mục minh chứng](../docs/EVIDENCE_INDEX.md)

## Mục tiêu và phần đã thực hiện trong Tuần 3

Tuần 3 hoàn thiện bốn trụ cột vận hành Production trên **AWS Academy Learner Lab** (`Account 263713650682`, vùng `us-east-1`): **(1) Tích hợp đầu-cuối & đối soát toàn vẹn `SHA-256`** giữa cụm **Apache Cassandra `4.1.7` (`3 × t3.large`, `RF = 3`)** và **Amazon DynamoDB** (`PAY_PER_REQUEST`), **(2) Cứng hóa bảo mật đa lớp** (`IMDSv2 required`, mã hóa KMS cho `98 GiB` EBS `gp3`, `SSE + PITR` trên DynamoDB, quản trị Zero-SSH qua AWS SSM, `15/15 PASS`), **(3) Giám sát đa tầng Amazon CloudWatch** (`amazon-cloudwatch-agent` chu kỳ `10s`, Detailed Monitoring `1 phút`, Dashboard 5 khung, 4 CloudWatch Alarms, Log MetricFilter và 4 luồng CloudWatch Logs), và **(4) Tự động hóa tiêm lỗi & tự phục hồi (*Self-Healing*)** bằng `nodetool repair -pr` qua [orchestrate_week3.ps1](scripts/orchestrate_week3.ps1).

Toàn bộ dữ liệu đo đạc, chuỗi chỉ số CloudWatch, đồ thị kết xuất trực tiếp từ máy chủ AWS CloudWatch (`GetMetricWidgetImage`) và manifest `SHA-256` đã được đồng bộ về `s3://cassandra-dynamodb-lab-263713650682-us-east-1-evidence/week3/`, sau đó stack `cassandra-dynamodb-week3` được **teardown hoàn toàn** (`DELETE_COMPLETE`: `0` EC2, `0` DynamoDB, `0` Alarm/Dashboard tồn dư).

## Phân công và thời gian thực hiện

| Sinh viên | Phần chuyên môn chính | Phần phối hợp chung | Giờ Tuần 3 |
| --- | --- | --- | ---: |
| **Huỳnh Hồng Thủy (`24110345`)** | CloudFormation [week3-monitoring-security.yaml](infrastructure/week3-monitoring-security.yaml) (IMDSv2, EBS KMS, DynamoDB SSE+PITR, CW Unified Agent, Dashboard, 4 Alarms, MetricFilter), kịch bản tự động [orchestrate_week3.ps1](scripts/orchestrate_week3.ps1) và teardown cuối phiên | Kiểm chứng chuyển trạng thái CloudWatch Alarms (`OK → ALARM`), đồng bộ S3 và đối soát FinOps | **9,5** |
| **Phạm Uyên Thư (`24110348`)** | Xây dựng [week3_integrated_pipeline.py](scripts/week3_integrated_pipeline.py), [collect_week3_telemetry.py](scripts/collect_week3_telemetry.py) và [generate_week3_artifacts.py](scripts/generate_week3_artifacts.py), xuất 6 bảng CSV & 6 biểu đồ PNG, viết unit tests [test_week3_monitoring_security.py](tests/test_week3_monitoring_security.py) và báo cáo phân tích | Đối soát toàn vẹn `SHA-256` qua 3 chặng `Healthy → Degraded → Healed` và giải trình cơ chế vận hành | **9,5** |

Tổng **19,0 giờ** trong Tuần 3 đã được hai thành viên thống nhất xác nhận (lũy kế Tuần 1–3 đạt **55,5 giờ**). Xem chi tiết tại [Nhật ký Tuần 3](docs/WORKLOG.md) · [CSV giờ công](worklog.csv) · [Phân công Tuần 3](docs/PHAN_CONG.md).

## Kết quả triển khai, bảo mật và giám sát thực tế trên AWS (`20/12/2026`)

| Nhóm hạng mục | Định danh thực tế trên AWS (`us-east-1`) | Trạng thái / Chỉ số đo đạc trực tiếp |
| --- | --- | --- |
| **CloudFormation Stack** | `cassandra-dynamodb-week3` | `CREATE_COMPLETE` (11 tài nguyên), cuối phiên đã thu hồi `DELETE_COMPLETE` |
| **Cụm Cassandra (`3 × t3.large`)** | `i-0a3605dc89aaf5ce2` (`10.20.10.72`, `1a`), `i-0075b6093c4024cec` (`10.20.20.80`, `1b`), `i-0829d3743d1390b5e` (`10.20.30.5`, `1c`) | `IMDSv2=required`, `3 × 30 GiB gp3 Encrypted`, `1-min Monitoring`, CW Agent `active`, cả 3 đạt `UN` |
| **Driver & DynamoDB** | `i-0cd0c5cb1030f1999` (`10.20.10.165`, `8 GiB gp3 Encrypted`) · `cassandra-dynamodb-lab-events` | DynamoDB bật `SSE=ENABLED` + **`PITR=ENABLED`**; `PutItem` engine avg `3,043 ms`, `Query` engine avg `1,435 ms` |
| **Kiểm toán Bảo mật Live** | `SEC-01` → `SEC-15` ([week3_security_compliance_audit.csv](docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_security_compliance_audit.csv)) | **`15/15 PASS`** (`0` SSH KeyPair, `0` rule `0.0.0.0/0`, `0` cổng `22`, `4/4` SSM Online, `0` IAM mới) |
| **Chu trình `Healthy → Fault → Healed`** | `300` ops (`3/3`) → dừng Node 3 `200` ops (`2/3`) → bật lại + `nodetool repair -pr` `100` ops (`3/3`) | `QUORUM` giữ **`100% → 100% → 100%`**; `ALL` biến thiên **`100% → 0% (Unavailable) → 100%`** (`100%` khớp `SHA-256`) |
| **`cassandra-stress` (`CL=QUORUM`)** | `n=10.000` partitions, `16` threads, chạy cùng CloudWatch Agent `10s` | **WRITE `2.464 op/s`** (`mean 4,9 ms`, `p95 8,2 ms`, `0` lỗi) · **READ `2.567 op/s`** (`mean 5,3 ms`, `p95 11,9 ms`, `0` lỗi) |
| **CloudWatch Telemetry & Alarms** | `47` chuỗi metric (`AWS/EC2`, `CWAgent`, `AWS/DynamoDB`, `SLI`), 1 Dashboard, 4 Alarms, 4 Log Streams | RAM Cassandra ổn định `57,4–59,3%` (Driver `9,8%`), CPU đỉnh `32,9–46,2%`; **2 Alarms kích hoạt `ALARM` đúng thiết kế** (`sli-unavailable-errors` & `low-cpu-credit`) |

![Ma trận kiểm toán 15 chốt bảo mật trực tiếp trên AWS](results/charts/03_security_hardening_matrix.png)

![Chu trình tính sẵn sàng và độ trễ p95 qua 3 giai đoạn Healthy - Fault - Self-Healed](results/charts/01_e2e_lifecycle_latency_and_healing.png)

![Kết quả cassandra-stress 10.000 ops dưới giám sát của CloudWatch Agent](results/charts/04_stress_under_cloudwatch_agent.png)

![Tổng hợp số liệu CloudWatch CPU, CPU Credits và RAM Unified Agent](results/charts/02_cloudwatch_resource_telemetry.png)

![Đồ thị gốc từ AWS CloudWatch API: EC2 CPU Utilization và CPU Credit Balance](results/charts/05_aws_cw_live_cpu_and_credits.png)

![Đồ thị gốc từ AWS CloudWatch API: CloudWatch Agent RAM % và lỗi UnavailableErrorCount](results/charts/06_aws_cw_live_agent_memory_and_sli.png)

![Kho minh chứng S3 week3/ chứa 14 đối tượng ngày 20/12/2026](results/screenshots/01_s3_week3_objects.jpg)

![Bốn luồng CloudWatch Logs trực tiếp từ cụm Cassandra và Driver](results/screenshots/02_cloudwatch_log_streams.jpg)

![CloudFormation DELETE_COMPLETE và 4 máy EC2 Terminated sau teardown](results/screenshots/04_ec2_week3_terminated.jpg)

![AWS Billing Console Month-to-date cost $0.16 ngày 20/12/2026](results/screenshots/05_aws_billing_mtd_0_16.jpg)

## Phân tích cơ chế kỹ thuật và ý nghĩa vận hành rút ra từ số đo Tuần 3

1. **Vì sao `CL=ALL` thất bại tức thì (`~3,03–3,65 ms/op`) khi mất Node 3 và chỉ phục hồi về `100%` sau tự động hóa SSM + `nodetool repair -pr`?**
   - Với `NetworkTopologyStrategy(dc1=3)`, mỗi khóa phân vùng bắt buộc ánh xạ tới 3 bản sao ở 3 AZ. Khi Node 3 (`us-east-1c`) dừng dịch vụ và Gossip đánh dấu `DN`, Coordinator phát hiện `alive_replicas (2) < required (3)` nên **chặn ngay tại RAM (*fail-fast `UnavailableException`*)** mà không gửi gói tin mạng hay chờ timeout (`0,730s` cho `200` lượt ghi). Bản ghi *Hinted Handoff* trên Coordinator không được tính là `ack` cho `CL=ALL`. Khi kịch bản SSM tự động khởi động lại Node 3 và chạy `nodetool repair -pr eventlog` (đồng bộ cây băm Merkle Tree trên dải token chính), cả 3 bản sao hội tụ trở lại, giúp `CL=ALL` khôi phục **100% (`100/100` khớp `SHA-256`)**.
   - *Ý nghĩa chọn Consistency Level cho Workload:* Dùng **`CL=QUORUM`** cho dữ liệu nghiệp vụ cần nhất quán mạnh ($W+R=4>3$) kèm khả năng sống sót qua sự cố đứt 1 AZ; dùng **`CL=ONE`** cho luồng telemetry/log ưu tiên thông lượng và chịu lỗi tới `2/3` nodes; tuyệt đối tránh `CL=ALL` trên đường ghi trực tuyến 24/7; chọn **DynamoDB** khi tải biến thiên thất thường (*spiky*) và cần độ trễ đuôi đọc nhất quán mạnh ổn định dưới `10 ms` (`StrongRead` `p99 = 6,860 ms`).
2. **Vì sao cảnh báo hạ tầng (`CPU < 47% → OK`) không phát hiện được sự cố `CL=ALL`, trong khi cảnh báo SLI (`sli-unavailable-errors → ALARM`) và `low-cpu-credit → ALARM` lại kích hoạt?**
   - Khi 1 node ngừng phản hồi, 2 node còn lại từ chối nhanh các lệnh `CL=ALL` nên CPU không hề tăng vọt (`max 40,28% < 75%`); nếu chỉ đặt cảnh báo CPU/RAM thì đội vận hành sẽ bỏ sót hoàn toàn sự cố sập dịch vụ của nhóm truy vấn `ALL`. Việc đẩy custom SLI (`UnavailableErrorCount = 400`) lên CloudWatch giúp Alarm chuyển sang **`ALARM`** ngay trong chu kỳ `60s`.
   - Đồng thời, `cassandra-low-cpu-credit` chuyển sang **`ALARM`** vì máy burstable `t3.large` mới tạo tích lũy credit từ gần `0` với tốc độ `0,6 credit/phút` nhưng tiêu thụ `0,79–1,02 credits/phút` trong pha bootstrap + `20.000` ops `cassandra-stress` (số dư `3,8–7,8 < 20`). Điều này chứng minh nếu chạy tải ghi/compaction cường độ cao 24/7 trên `t3.large`, hệ thống sẽ chạm ngưỡng bóp CPU baseline `30%` hoặc tốn phí *Unlimited surplus credits* — cần quy hoạch sang dòng `m6i.large` cho Production dài hạn.
3. **Vì sao RAM trên 3 node Cassandra giữ phẳng ở `57,4–59,3%` (còn Driver chỉ `9,8%`) và không gây nghẽn GC?**
   - Cấu hình `MAX_HEAP_SIZE=4G` khóa vùng nhớ JVM ở đúng `50%` tổng RAM `8 GiB` của `t3.large` (cộng ~`0,8 GiB` off-heap/OS ≈ `60%`), giữ trống `~3,2 GiB` (`40%`) cho Linux Page Cache lưu SSTable nóng, giúp `cassandra-stress` đạt `0` lần dừng GC lớn và đọc `2.567 op/s`.

## Sáu bảng CSV, dữ liệu raw và sáu biểu đồ của Tuần 3

| Tệp CSV nguồn | Quy mô | Nội dung đối chiếu |
| --- | --- | --- |
| [week3_e2e_integration_summary.csv](docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_e2e_integration_summary.csv) | 19 dòng | Độ trễ, thông lượng và đối soát `SHA-256` qua 3 chặng `Healthy → Degraded → Healed` của Cassandra và DynamoDB |
| [week3_security_compliance_audit.csv](docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_security_compliance_audit.csv) | 15 dòng | Kiểm toán trực tiếp 15 chốt bảo mật (`IMDSv2`, `EBS KMS`, `DynamoDB SSE+PITR`, `Zero-SSH SSM`, `S3 HTTPS-only`, `Tags`) — `15/15 PASS` |
| [week3_cloudwatch_metrics.csv](docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_cloudwatch_metrics.csv) | 47 dòng | Chuỗi chỉ số CloudWatch thực tế từ `AWS/EC2`, `CassandraDynamoDBLab/Week3` (CW Agent), `AWS/DynamoDB` và `SLI` |
| [week3_alarms_and_logs_audit.csv](docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_alarms_and_logs_audit.csv) | 10 dòng | Trạng thái & lịch sử chuyển đổi của 4 CloudWatch Alarms, Dashboard 5 khung và 4 luồng CloudWatch Logs |
| [week3_cassandra_stress_quorum.csv](docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_cassandra_stress_quorum.csv) | 2 dòng | Kết quả `cassandra-stress` `n=10.000` ở `CL=QUORUM` (`WRITE 2.464 op/s`, `READ 2.567 op/s`, `0` lỗi) |
| [week3_cost_and_finops_summary.csv](docs/Bao_cao_tuan_3_CSV_24110345_24110348/week3_cost_and_finops_summary.csv) | 5 dòng | Kết quả AWS Cost Explorer API và phân rã chi phí phiên Tuần 3 (`~0,136 USD`), chống rò rỉ phí Alarm/Dashboard |

## Chạy triển khai, tự động hóa SSM, kiểm thử và thu hồi tài nguyên

```powershell
# 1. Kiểm toán ngoại tuyến toàn bộ CSV SHA-256 catalog, unit tests Tuần 3 và CloudFormation lint
python tuan_1/scripts/repository_audit.py --check
python -m unittest discover -s tuan_3/tests -v
cfn-lint --template tuan_3/infrastructure/week3-monitoring-security.yaml --regions us-east-1

# 2. Tái tạo 6 bảng CSV báo cáo và 6 biểu đồ PNG từ dữ liệu S3 đã lưu cục bộ
python tuan_3/scripts/generate_week3_artifacts.py

# 3. Triển khai stack bảo mật & giám sát Tuần 3 và chạy trọn kịch bản tự phục hồi + teardown tự động
aws cloudformation deploy `
  --region us-east-1 `
  --stack-name cassandra-dynamodb-week3 `
  --template-file tuan_3/infrastructure/week3-monitoring-security.yaml `
  --parameter-overrides `
    SubnetIdA=subnet-075a398a651817ae8 `
    SubnetIdB=subnet-0742aa160cd819ebc `
    SubnetIdC=subnet-0078f0e6acb111a18 `
    CassandraSecurityGroupId=sg-016c740b1b99c1cf3 `
    ApplicationSecurityGroupId=sg-04925539a7da21b24
powershell -NoProfile -ExecutionPolicy Bypass -File .\tuan_3\scripts\orchestrate_week3.ps1 -Region us-east-1
```

## Definition of Done (Tiêu chí hoàn thành Tuần 3)

- [x] Tích hợp đầu-cuối ứng dụng ghi/đọc song song Cassandra (`RF=3`) & DynamoDB kèm đối soát `100%` mã băm `SHA-256` qua cả 3 chặng `Healthy → Fault → Self-Healed`.
- [x] Cứng hóa bảo mật toàn diện (`15/15 PASS`): bắt buộc `IMDSv2` (`hop=1`), mã hóa KMS cho `98 GiB` EBS `gp3`, bật `SSE + PITR` cho DynamoDB, quản trị Zero-SSH qua AWS SSM, `0` IAM mới.
- [x] Triển khai đầy đủ `amazon-cloudwatch-agent` (`10s`), EC2 Detailed Monitoring (`1 phút`), CloudWatch Dashboard 5 khung, 4 CloudWatch Alarms (kiểm chứng thực tế chuyển trạng thái `OK → ALARM`), Log MetricFilter và 4 luồng CloudWatch Logs.
- [x] Báo cáo [FINAL_REPORT.md](docs/FINAL_REPORT.md) phân tích sâu cơ chế kỹ thuật bên dưới từng con số và hướng dẫn chọn Consistency Level/hạ tầng theo workload, đặt toàn bộ artifact trong `tuan_3/` và tách commit riêng cho giai đoạn viết báo cáo.
- [x] Đã teardown sạch `cassandra-dynamodb-week3` (`DELETE_COMPLETE`: `0` EC2, `0` DynamoDB, `0` Alarm/Dashboard treo phí) và đồng bộ đầy đủ bằng chứng + manifest `SHA-256` lên S3.
- [x] Hai sinh viên Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`) ghi nhận `19,0 giờ` công Tuần 3; unit tests (`4/4`) và `cfn-lint` đạt exit code `0`.

## Liên kết minh chứng để sao chép

- **Báo cáo thực nghiệm & phân tích Tuần 3 (`FINAL_REPORT.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/FINAL_REPORT.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/FINAL_REPORT.md).
- **Trang tổng quan Tuần 3 (`tuan_3/README.md`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/README.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/README.md).
- **Template CloudFormation Bảo mật & Giám sát (`week3-monitoring-security.yaml`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/infrastructure/week3-monitoring-security.yaml](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/infrastructure/week3-monitoring-security.yaml).
- **Sáu bảng CSV kết quả Tuần 3:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/docs/Bao_cao_tuan_3_CSV_24110345_24110348](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/docs/Bao_cao_tuan_3_CSV_24110345_24110348).
- **Sáu biểu đồ PNG & đồ thị gốc từ AWS CloudWatch API:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/charts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/charts).
- **Năm ảnh chụp AWS Console Tuần 3 (S3 `week3/`, CloudWatch Log Streams, CFN `DELETE_COMPLETE`, EC2 `Terminated`, Billing `$0.16`):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/screenshots](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/results/screenshots).
- **Bộ script tích hợp, kiểm toán bảo mật/CloudWatch & tự động hóa SSM:** [https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/scripts](https://github.com/UTESnake/AWS_FinalTerm_UTE/tree/main/tuan_3/scripts).
- **Nhật ký và phân công Tuần 3 (19,0 giờ):** [https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/WORKLOG.md](https://github.com/UTESnake/AWS_FinalTerm_UTE/blob/main/tuan_3/docs/WORKLOG.md).
