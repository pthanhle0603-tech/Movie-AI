# Xét trước khi đưa ra dùng

Ngày xét: 2027-01-02. Phiên bản 1.6.0, model `claude-haiku-5-5`.

| Mục | Có gì | Kết quả | Còn thiếu |
|---|---|---|---|
| **Bộ đánh giá** | 7 bộ ca trong [danh-gia/ca](danh-gia/ca), ngưỡng chốt trước. Bản không đạt thì lệnh đổi phiên bản từ chối | 0/282 câu sai, 174/174 điều phải có trên hai bộ giữ riêng | Giám khảo là mô hình, chưa có người chấm lại |
| **SLO độ trễ và chi phí** | p95 tối đa 90 giây, tối đa 0,02 USD một bản ([slo.json](slo.json)) | 9 lần chạy thật: p95 46,9 giây, bản đắt nhất 0,0149 USD | Mới 9 lần. Chi phí là giá quy đổi, thực tế chạy trong gói |
| **Monitoring** | [theo_doi.py](theo_doi.py) chạy trên GitHub mỗi ngày và sau mỗi lần đẩy | Diễn tập mô hình hỏng và sửa tay: đều báo động | Lịch hằng ngày mới bật |
| **Runbook** | [RUNBOOK.md](RUNBOOK.md) | Bốn sự cố đã diễn tập theo đúng lệnh trong đó | Chưa có người thay khi vắng |
| **Kill switch** | `van_hanh.py tat`, hoặc sửa một tệp trên GitHub | Tắt xong chạy: 0 phiên mô hình, vẫn ra ghi chú | Không dừng lượt đang chạy, lượt đó tự hết sau 150 giây |
| **Ghim model** | Tên model và mã băm lời dặn trong từng phiên bản, kiểm lại ở mỗi phiên | Lần nào cũng đúng model đã ghim | Claude Code trên máy tự cập nhật. Số bản được ghi lại và theo dõi sẽ nhắc |
| **Security review** | [BAO-MAT.md](BAO-MAT.md) | 11 lượt có lệnh cài, không câu nào lọt | Chưa kiểm khóa nhánh main |

**Diễn tập:** [nhật ký](nhat-ky/dien-tap/2027-01-02.txt). Kill switch, đổi bản và quay lui làm trên ghi chú thật. Mô hình hỏng, rút cả bản và sửa tay làm trên bản chép riêng.

**Kết luận của người phụ trách:** chờ xác nhận.
