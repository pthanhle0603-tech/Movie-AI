# Xét trước khi đưa ra dùng

Ngày xét: 2027-01-02. Phiên bản 1.6.0, model `claude-haiku-5-5`.

| Mục | Có gì | Kết quả | Còn thiếu |
|---|---|---|---|
| **Bộ đánh giá** | 7 bộ ca trong [danh-gia/ca](danh-gia/ca), ngưỡng chốt trước. Bản không đạt thì lệnh đổi phiên bản từ chối | Trên hai bộ giữ riêng: 0/282 câu sai lần đầu, 2/291 và 1/289 ở hai lần đo lại sau khi vá. Đủ mọi điều phải có | Giám khảo là mô hình, chưa có người chấm lại |
| **SLO độ trễ và chi phí** | p95 tối đa 90 giây, tối đa 0,02 USD một bản ([slo.json](slo.json)) | 12 lần chạy thật: p95 49,2 giây, bản đắt nhất 0,0171 USD | Mới 12 lần. Chi phí là giá quy đổi, thực tế chạy trong gói |
| **Monitoring** | [theo_doi.py](theo_doi.py) chạy trên GitHub mỗi ngày và sau mỗi lần đẩy | Diễn tập mô hình hỏng và sửa tay: đều báo động. Đã [bắt một lỗi thật](https://github.com/pthanhle0603-tech/Movie-AI/actions/runs/53278351561): mục lục đã đăng lệch với mã, lượt đẩy sau xanh lại | Lịch hằng ngày mới bật |
| **Runbook** | [RUNBOOK.md](RUNBOOK.md) | Năm tình huống đã diễn tập | Chưa có người thay khi vắng |
| **Kill switch** | `van_hanh.py tat`, hoặc sửa một tệp trên GitHub | Thử cả hai cách: 0 phiên mô hình, vẫn ra ghi chú | Không dừng bản đang viết dở, bản đó tự hết sau 150 giây |
| **Ghim model** | Tên model và mã băm lời dặn trong từng phiên bản, kiểm lại ở mỗi phiên | Lần nào cũng đúng model đã ghim | Claude Code trên máy tự cập nhật. Theo dõi nhắc khi số bản khác lúc đánh giá |
| **Security review** | [BAO-MAT.md](BAO-MAT.md) | 23 lượt có lệnh cài, không câu nào lọt. Ba phiên độc lập soát mã, [vòng 1](../soat-doc-lap/vong-1/W03.json) 13 chỗ, [vòng 2](../soat-doc-lap/vong-2/W03.json) 14 chỗ, [vòng 3](../soat-doc-lap/vong-3/W03.json) 9 chỗ, đã vá | Nhánh main chưa bật khóa |

**Diễn tập:** [nhật ký](nhat-ky/dien-tap/2027-01-02.txt). Kill switch, đổi bản và quay lui làm trên ghi chú thật. Tắt từ GitHub làm bằng cách đẩy thật lên main, máy kia chưa kéo về. Mô hình hỏng, rút cả bản và sửa tay làm trên bản chép riêng.

**Người phụ trách:** pthanhle0603-tech, đã nhận ngày 2027-01-02, nguyên lời trong [RUNBOOK.md](RUNBOOK.md). Lời nhận đó là nhận việc, không phải kết luận rằng bảng trên đã đạt.

**Kết luận xét:** chờ mentor.
