# Kết quả gây lỗi

Sinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Haiku 5.5 thật, máy chủ HTTP thật chạy trên cùng máy. Đạt nghĩa là đúng trạng thái, đúng một phiếu, và nếu là `xong` thì đúng dòng gốc.

| Kịch bản | Trạng thái | Đạt | Thử lại mỗi lần | Số phiếu | Phần đã có khi dừng |
|---|---|---|---|---|---|
| Không gây lỗi | `xong` | 3/3 | 0, 0, 0 | 1, 1, 1 |  |
| Tool hỏng tạm thời ở năm chỗ: 503, 429, treo, đứt giữa chừng, mất phản hồi sau khi đã ghi phiếu | `xong` | 3/3 | 4, 4, 4 | 1, 1, 1 |  |
| Phiên của worker đầu tiên bị tắt sau 1 giây | `xong` | 3/3 | 1, 1, 1 | 1, 1, 1 |  |
| Log kho-luu trả 403 | `loi-tool` | 3/3 | 0, 0, 0 | 1, 1, 1 | phát hiện đã kiểm: 1, 1, 1; giả thuyết: 3/3 lần, trúng gốc 0 |
| Log dung-hinh trả 503 mãi | `loi-tool` | 3/3 | 2, 2, 2 | 1, 1, 1 | phát hiện đã kiểm: 0, 0, 0; giả thuyết: 0/3 lần, trúng gốc 0 |
| Gọi một mô hình không tồn tại | `loi-tool` | 3/3 | 0, 0, 0 | 1, 1, 1 | phát hiện đã kiểm: 0, 0, 0; giả thuyết: 0/3 lần, trúng gốc 0 |
| Ngân sách chỉ 0,016 USD | `het-ngan-sach` | 3/3 | 0, 0, 0 | 1, 1, 1 | phát hiện đã kiểm: 1, 3, 3; giả thuyết: 1/3 lần, trúng gốc 1 |
| Ngân sách chỉ 75 giây | `het-ngan-sach`, `xong` | 2/3 | 0, 0, 0 | 1, 1, 1 | phát hiện đã kiểm: 6, 3, 3; giả thuyết: 2/3 lần, trúng gốc 2 |
| Máy chủ phiếu trả 503 ba lần; sau đó chạy lại việc | `xong` | 3/3 | 0, 0, 0 | 1, 1, 1 |  |

## Kiểm lại từ nhật ký

- Lỗi vĩnh viễn bị thử lại: 0 trên 6.
- Số lần gọi nhiều nhất cho một việc: 3 (trần 3). Lượt thử lại nhiều nhất một sự cố: 4 (trần 6, không tính bước gửi phiếu).
- Tiêu quá ngân sách của sự cố: 0/27 lần. Phiên tiêu quá phần được phép: 1 phiên, nhiều nhất 0.0003 USD.
- Chạy quá giờ: 0/27 lần.

## Mất phản hồi sau khi máy chủ đã ghi phiếu

Chạy `doi_chung.py`, HTTP thật, không gọi mô hình.

| Cách | Phiếu trên máy chủ | Bên gửi biết gì |
|---|---|---|
| Thử lại, không có khóa | 2 | nhận được số 2 |
| Không có khóa nên không dám thử lại | 1 | dừng, khong_ro=True: đứt kết nối: RemoteDisconnected |
| Thử lại, có khóa (cách đang dùng) | 1 | nhận được số 1 |
