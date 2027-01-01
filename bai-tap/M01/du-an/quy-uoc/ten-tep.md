# Đặt tên tệp giao cho bên phát hành

Bên phát hành nhận hàng trăm tệp mỗi tuần và xếp chúng bằng máy, nên tên tệp phải theo đúng một khuôn. Tệp sai khuôn bị trả lại mà không ai đọc nội dung.

Khuôn: `tap-SSS_ten-phim_NN.duoi`

- `SSS` là số tập, luôn ba chữ số: 003, 012, 120.
- `ten-phim` viết thường, bỏ dấu tiếng Việt, chữ đ thành d. Mọi ký tự không phải chữ cái hay chữ số đổi thành một gạch nối. Không có hai gạch nối liền nhau, không có gạch nối ở đầu hay cuối.
- Phần `ten-phim` dài nhất 40 ký tự. Dài hơn thì bỏ dần từng từ ở cuối cho tới khi vừa. Không cắt đôi một từ, trừ khi cả tên chỉ là một từ.
- `NN` là mã ngôn ngữ hai chữ: vi, en, ja. Ngăn với tên phim bằng gạch dưới, không phải gạch nối.
- `duoi` là srt hoặc vtt, viết thường.

Ví dụ đúng: `tap-003_con-toi-ve_vi.srt`. Ví dụ sai: `tap-3_con-toi-ve_vi.srt` thiếu số 0, `tap-003-con-toi-ve-vi.srt` dùng gạch nối thay gạch dưới.

Ngày giao không ghi vào tên tệp. Bên phát hành tự đóng dấu ngày lúc nhận. Bản sửa lại giữ nguyên tên cũ, họ tự giữ các bản trước.
