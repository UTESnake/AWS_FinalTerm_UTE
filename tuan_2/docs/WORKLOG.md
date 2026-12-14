# Nhật ký công việc Tuần 2

**Đề tài:** Cụm Apache Cassandra 3 node trên Amazon EC2 đối sánh với Amazon DynamoDB (*Group: Databases*)  
**Sinh viên thực hiện:** Huỳnh Hồng Thủy (`24110345`) và Phạm Uyên Thư (`24110348`)  
**Tổng giờ công Tuần 2 đã xác nhận:** **18,0 giờ** (`9,0 giờ` + `9,0 giờ`)

| Mã việc | Nội dung công việc chi tiết | Phụ trách | Giờ công | Sản phẩm đối chiếu |
| --- | --- | --- | ---: | --- |
| `W2-01` | Thiết kế CloudFormation `week2-cluster.yaml` khởi tạo `3 × t3.large` (3 AZ), `1 × t3.medium` Driver và bảng DynamoDB `PAY_PER_REQUEST` | Huỳnh Hồng Thủy (`24110345`) | 3,5 | [week2-cluster.yaml](../infrastructure/week2-cluster.yaml) |
| `W2-02` | Tự động hóa bootstrap Apache Cassandra `4.1.7` (`GossipingPropertyFileSnitch`, `dc1=3`, `RF=3`) và điều phối qua AWS SSM | Huỳnh Hồng Thủy (`24110345`) | 3,0 | [week2_cluster_inventory.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cluster_inventory.csv) |
| `W2-03` | Thực hiện dừng EC2 Node 3 kiểm thử chịu lỗi (`2/3` nodes), đồng bộ S3, teardown stack `DELETE_COMPLETE`, `End Lab` và đối soát chi phí cuối (`Used $0.2 of $50`) | Huỳnh Hồng Thủy (`24110345`) | 2,5 | [week2_cost_summary.csv](Bao_cao_tuan_2_CSV_24110345_24110348/week2_cost_summary.csv) · [8 ảnh minh chứng](../results/screenshots/) |
| `W2-04` | Xây dựng trình benchmark Python `run_benchmark.py` đo độ trễ từng thao tác trên Cassandra (`ONE`/`QUORUM`/`ALL`) và DynamoDB (`ConsistentRead=False/True`) | Phạm Uyên Thư (`24110348`) | 3,5 | [run_benchmark.py](../scripts/run_benchmark.py) |
| `W2-05` | Chạy benchmark tải đồng thời `cassandra-stress` (`CL=QUORUM`, `16` threads, `5.000` partitions) và thu thập raw CSV/log | Phạm Uyên Thư (`24110348`) | 2,5 | [stress_write_quorum.log](../results/healthy/stress_write_quorum.log) · [stress_read_quorum.log](../results/healthy/stress_read_quorum.log) |
| `W2-06` | Viết `generate_week2_artifacts.py` xuất 5 bảng CSV & 4 biểu đồ PNG, viết unit tests `test_week2_cluster.py` và biên soạn báo cáo `FINAL_REPORT.md` | Phạm Uyên Thư (`24110348`) | 3,0 | [generate_week2_artifacts.py](../scripts/generate_week2_artifacts.py) · [FINAL_REPORT.md](FINAL_REPORT.md) · [test_week2_cluster.py](../tests/test_week2_cluster.py) |
