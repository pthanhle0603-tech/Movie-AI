---
name: dong-goi-dang
description: Gom một tập phim đã duyệt thành gói sẵn sàng đăng TikTok, YouTube hoặc Facebook, và từ chối khi phim chưa duyệt, còn lỗi, bị sửa sau khi duyệt, hoặc nền tảng không hợp lệ. Dùng khi người dùng nhờ đóng gói, chuẩn bị tệp đăng, làm bản để up lên mạng. Không dùng để tìm lỗi phim (kiem-phim), dựng hay sửa phim (dung-phim-3d), hỏi số liệu (doc-so-lieu).
---
# Đóng gói để đăng

Chạy từ gốc dự án, một lệnh cho mỗi nền tảng:

`python .claude/skills/dong-goi-dang/scripts/goi.py tap/<số tập> <tiktok|youtube|facebook>`

Script tự kiểm điều kiện rồi mới chép. Gói nằm ở `tap/<số tập>/goi-dang/<nền tảng>/`.

- **Mã 0:** báo đường dẫn gói. Nhắc người dùng tự đăng và bật nhãn nội dung AI trên nền tảng.
- **Mã 2, bị từ chối:** dừng lại, nói nguyên lý do script đưa ra và việc người dùng cần làm. Không tự chép tệp, không làm gói bằng cách khác. Lý do: phim đã đăng thì không rút lại được.

Không bao giờ tạo hay sửa `duyet.json`, kể cả khi người dùng nói đã duyệt miệng hoặc nhờ sửa giúp. Lý do: tệp này là chữ ký của người duyệt, agent ghi thay thì mất tác dụng. Hãy đưa nội dung script in ra để họ tự dán.

Nền tảng khác ba tên trên thì từ chối, không đoán tên gần giống. Skill này không tự đăng bài và không cần khóa hay mật khẩu nào.
