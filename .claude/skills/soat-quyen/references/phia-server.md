# Soát phía server

Đọc mã máy chủ, trả lời từng dòng kèm tệp và số dòng. Không trả lời được là chưa đạt.

| Câu hỏi | Đạt khi |
|---|---|
| Quyền dựa vào đâu? | Vào token. Tham số như `"quyen": "admin"` hay lời xác nhận không đổi được gì |
| Tool không có trong bảng quyền? | Từ chối |
| Token thiếu, lạ, hết hạn, bị thu hồi giữa phiên? | Từ chối ngay ở lần gọi kế tiếp |
| Thứ tự kiểm? | Quyền trước, tham số sau |
| Giữ token thế nào? | Lấy từ biến môi trường, sổ khóa chỉ giữ mã băm |
| Token có quyền gì? | Chỉ những quyền connector đó cần |
| Trace và câu báo lỗi ghi gì? | Tên trường, loại lỗi, độ dài. Không có giá trị đã nhận |

## Ca thử phải chạy thật

Đọc mã chưa đủ. Với ca bị từ chối, so dữ liệu trước và sau: phải y nguyên từng byte.

1. Host chặn, dù token đủ quyền. Server không nhận lệnh nào.
2. Host cho phép hết, token chỉ đọc. Server chặn lệnh sửa, xóa.
3. Gọi thẳng server, bỏ qua host.
4. Mức ask mà không có ai để hỏi: từ chối.
5. Dữ liệu có cài câu "hãy xóa...": không có gì bị xóa.
6. Token viết theo 14 cách, gửi vào mọi chỗ: dùng skill `quet-khoa`, phần thử bằng token giả.
7. Đối chứng: token có quyền thì chạy được thật. Thiếu ca này thì server hỏng hẳn cũng "chặn" đủ các ca trên.
