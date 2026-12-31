# Changelog: dong-goi-dang

## 3.0.1 (2026-12-31)

- Hủy được cả khi chữ ký còn nằm ở máy khác: vẫn ghi giờ hủy, chữ ký ký trước giờ đó mà chép về sau thì bị từ chối.
- Trên Windows, hỏi thẳng hệ điều hành chỗ đặt `ssh-keygen`, không tin biến môi trường `SystemRoot`.
- Đánh giá: [bản soát độc lập](https://github.com/pthanhle0603-tech/Movie-AI/blob/main/bai-tap/S03/RA-SOAT-MA.md).

## 3.0.0 (2026-12-31)

- Thêm `huy.py`: hủy duyệt khi duyệt nhầm. Chữ ký cũ hết hiệu lực, gói được dời đi chứ không xóa.
- Chữ ký gắn thêm kết quả kiểm và giờ duyệt. Chữ ký của bản 2.0.0 phải ký lại.
- `duyet.py` hiện giờ phim được sửa lần cuối, và không cho ký khi phim chưa kiểm hoặc còn lỗi.
- Nhận emoji mới trên Python cũ, bắt thêm ký tự ẩn hiếm. Khóa không đọc được thì báo đúng lý do.
- Đánh giá: [bản soát độc lập](https://github.com/pthanhle0603-tech/Movie-AI/blob/main/bai-tap/S03/RA-SOAT-MA.md).

## 2.0.0 (2026-12-31)

Sửa theo các phiên soát mã độc lập.

- Đổi định dạng chữ ký: gắn thêm mô tả. Chữ ký của bản 1.0.0 phải ký lại.
- `--tao-khoa` không còn ghi đè người duyệt đã có.
- Chặn liên kết và junction trỏ ra ngoài, `ssh-keygen` giả đặt trong dự án, phim bị đổi giữa lúc kiểm và lúc chép.
- `ho-so/nguoi-duyet.txt` phải có đúng một khóa.
- Mô tả trống, có ký tự ẩn hoặc không phải UTF-8 thì từ chối. Chạy được trên Python 3.9.
- Nhắc về gói làm từ trước mà không khớp bản đang duyệt. SKILL.md bắt dừng ở mọi mã lỗi.
- Đánh giá: [bản soát độc lập](https://github.com/pthanhle0603-tech/Movie-AI/blob/main/bai-tap/S03/RA-SOAT-MA.md).

## 1.0.0 (2026-12-27)

Bản đầu tiên có đánh số. Các lần sửa trước đó xem trong lịch sử git.

- Đóng gói phim đã duyệt, kiểm chữ ký người duyệt, từ chối phim còn lỗi.
- Đánh giá: [kết quả S03](https://github.com/pthanhle0603-tech/Movie-AI/blob/main/bai-tap/S03/README.md).
