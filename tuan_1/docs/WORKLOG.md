# Worklog Tuần 1

> Trạng thái: **bản nháp cần sinh viên xác nhận trước khi nộp**. Không nên ghi nhận giờ chưa thực sự thực hiện. Hãy thay `Tên sinh viên` bằng họ tên và điều chỉnh thời lượng theo nhật ký cá nhân; tổng tối thiểu theo yêu cầu là 8 giờ/sinh viên/tuần.

| Sinh viên | MSSV | Vai trò |
| --- | --- | --- |
| Tên sinh viên | 24110345 | kiến trúc, IaC, cơ sở dữ liệu và kiểm chứng AWS |

| Mục | Công việc | Sản phẩm đối chiếu | Giờ dự kiến | Xác nhận SV |
| ---: | --- | --- | ---: | --- |
| W1-01 | Đọc yêu cầu, nghiên cứu EC2/EBS/VPC/IAM/S3 | [FINAL_REPORT.md](FINAL_REPORT.md#3-nghiên-cứu-dịch-vụ) | 1.5 | Chưa xác nhận |
| W1-02 | Nghiên cứu Cassandra RF/CL, DynamoDB consistency và capacity | [FINAL_REPORT.md](FINAL_REPORT.md#37-apache-cassandra) | 1.5 | Chưa xác nhận |
| W1-03 | Thiết kế kiến trúc, network, security group và giới hạn tài nguyên | [architecture.md](architecture.md) | 1.5 | Chưa xác nhận |
| W1-04 | Thiết kế access pattern, Cassandra/DynamoDB key | [FINAL_REPORT.md](FINAL_REPORT.md#42-access-patterns) | 1.0 | Chưa xác nhận |
| W1-05 | Viết CloudFormation foundation và tags | [week1-foundation.yaml](../infrastructure/week1-foundation.yaml) | 1.5 | Chưa xác nhận |
| W1-06 | Viết deploy/verify/cleanup và kiểm tra live | [scripts](../scripts/) · [results](../results/) | 0.75 | Chưa xác nhận |
| W1-07 | Hoàn thiện README, nội dung nộp và rà secret | [README Tuần 1](../README.md) · [SUBMISSION.md](SUBMISSION.md) | 0.25 | Chưa xác nhận |
|  | **Tổng dự kiến** |  | **8.0** | **Chưa xác nhận** |

## Cách xác nhận

1. Đổi “Tên sinh viên” thành họ tên thật.
2. Đối chiếu thời gian thực tế; sửa từng dòng, không chỉ sửa tổng.
3. Đổi cột “Xác nhận SV” thành “Đã xác nhận ngày DD/MM/YYYY”.
4. Nếu làm theo nhóm, thêm một bảng riêng cho thành viên thứ hai; mỗi người phải có vai trò, sản phẩm và tối thiểu 8 giờ.
5. Commit worklog đã xác nhận bằng Conventional Commit, ví dụ: `docs(docs): confirm week 1 worklog`.
