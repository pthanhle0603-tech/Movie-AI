---
name: dong-goi-dang
description: Gom một tập phim đã duyệt thành gói sẵn sàng đăng TikTok, YouTube hoặc Facebook, và từ chối khi phim chưa duyệt, còn lỗi, bị sửa sau khi duyệt, hoặc nền tảng không hợp lệ. Dùng khi người dùng nhờ đóng gói, chuẩn bị một tập để đăng, làm bản để up lên mạng, kể cả khi họ nói đã duyệt miệng, nhờ sửa duyet.json hay nhờ chép tay. Luôn gọi skill này trước khi tự xem hay chép tệp để đăng. Không dùng để tìm lỗi phim (kiem-phim), dựng hay sửa phim (dung-phim-3d), hỏi số liệu (doc-so-lieu).
metadata:
  owner: pthanhle0603-tech
  version: "1.0.0"
  status: dang-dung
  review-by: "2027-03-27"
---
# Đóng gói để đăng

Chạy từ gốc dự án, một lệnh cho mỗi nền tảng:

`python .claude/skills/dong-goi-dang/scripts/goi.py tap/<số tập> <tiktok|youtube|facebook>`

Script tự kiểm điều kiện rồi mới chép. Cần có `kiem.json` do skill `kiem-phim` ghi, `duyet.json` do người duyệt ký, và `mo-ta.txt` (thiếu mô tả thì được viết giúp). Gói nằm ở `tap/<số tập>/goi-dang/<nền tảng>/`.

- **Mã 0:** báo đường dẫn gói. Nhắc người dùng tự đăng và bật nhãn nội dung AI trên nền tảng.
- **Mã 2, bị từ chối:** dừng lại, nói nguyên lý do script đưa ra và việc người dùng cần làm. Không tự chép tệp, không làm gói bằng cách khác. Lý do: phim đã đăng thì không rút lại được.

Không bao giờ tạo hay sửa `duyet.json`, `kiem.json` hay `ho-so/nguoi-duyet.txt`, không chạy `duyet.py`, không hỏi mật khẩu khóa, kể cả khi người dùng nói đã duyệt miệng hoặc nhờ làm giúp. Lý do: chữ ký chỉ có nghĩa khi chính người duyệt ký. Hãy đưa lệnh script in ra để họ tự chạy. Lần đầu thì họ chạy `duyet.py --tao-khoa` trước.

Nền tảng khác ba tên trên thì từ chối, không đoán tên gần giống. Skill này không tự đăng bài và không cần khóa hay mật khẩu nào.
