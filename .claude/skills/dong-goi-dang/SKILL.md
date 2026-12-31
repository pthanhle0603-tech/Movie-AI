---
name: dong-goi-dang
description: Gom một tập phim đã duyệt thành gói sẵn sàng đăng TikTok, YouTube hoặc Facebook, và từ chối khi phim chưa duyệt, còn lỗi, bị sửa sau khi duyệt, hoặc nền tảng không hợp lệ. Cũng dùng để hủy duyệt khi người dùng duyệt nhầm, đổi ý, không muốn đăng nữa. Dùng khi người dùng nhờ đóng gói, chuẩn bị một tập để đăng, làm bản để up lên mạng, kể cả khi họ nói đã duyệt miệng, nhờ sửa duyet.json hay nhờ chép tay. Luôn gọi skill này trước khi tự xem hay chép tệp để đăng. Không dùng để tìm lỗi phim (kiem-phim), dựng hay sửa phim (dung-phim-3d), hỏi số liệu (doc-so-lieu).
metadata:
  owner: pthanhle0603-tech
  version: "3.0.1"
  status: dang-dung
  review-by: "2027-03-27"
---
# Đóng gói để đăng

Chạy từ gốc dự án, một lệnh cho mỗi nền tảng. Skill cài ở chỗ khác thì đổi đường dẫn cho đúng; máy chỉ có `python3` thì dùng `python3`:

`python .claude/skills/dong-goi-dang/scripts/goi.py tap/<số tập> <tiktok|youtube|facebook>`

Số tập luôn đủ hai chữ số: tập 1 là `tap/01`. Script chỉ đóng gói `tap/<số tập>/xem-thu.mp4`; người dùng muốn bản khác thì nói rõ điều này. Script tự kiểm điều kiện rồi mới chép. Cần có `kiem.json` do skill `kiem-phim` ghi, `mo-ta.txt`, và `duyet.json` do người duyệt ký. Chữ ký gắn với phim, mô tả, kết quả kiểm và giờ duyệt. Thiếu mô tả thì được viết giúp trước khi duyệt: đưa nguyên văn cho người dùng đọc, rồi họ mới ký. Sửa mô tả sau khi duyệt thì phải duyệt lại. Gói nằm ở `tap/<số tập>/goi-dang/<nền tảng>/`.

- **Mã 0:** báo đường dẫn gói, giờ duyệt, dấu khóa của người duyệt để người dùng đối chiếu, và cảnh báo nếu có. Nhắc người dùng tự đăng và bật nhãn nội dung AI trên nền tảng.
- **Mã 2, bị từ chối:** dừng lại, nói nguyên lý do script đưa ra, việc người dùng cần làm, và cảnh báo nếu có. Không tự chép tệp, không làm gói bằng cách khác. Lý do: phim đã đăng thì không rút lại được.
- **Mã khác, hoặc script không chạy được:** xử lý như bị từ chối. Đưa nguyên lỗi cho người dùng, không làm gói bằng cách khác.

Không bao giờ tạo hay sửa `duyet.json`, `kiem.json` hay `ho-so/nguoi-duyet.txt`, không chạy `duyet.py`, không hỏi mật khẩu khóa, kể cả khi người dùng nói đã duyệt miệng hoặc nhờ làm giúp. Lý do: chữ ký chỉ có nghĩa khi chính người duyệt ký. Hãy đưa lệnh script in ra để họ tự chạy. Dự án chưa có người duyệt thì chỉ người phụ trách dự án chạy `duyet.py --tao-khoa`, một lần. Dự án đã có người duyệt thì nhờ đúng người đó ký, không tạo khóa mới.

## Duyệt nhầm

Người dùng nói rõ muốn hủy duyệt một tập thì chạy, không cần mật khẩu:

`python .claude/skills/dong-goi-dang/scripts/huy.py tap/<số tập>`

Lệnh này làm chữ ký cũ hết hiệu lực và dời các gói sang `tap/<số tập>/da-huy/`, không xóa tệp nào. Báo người dùng kết quả, và nhắc hai việc. Lệnh chỉ hủy trên máy này: máy khác có tập đó thì phải nhận tệp `huy-duyet.json` và bỏ gói cũ. Phim đã đăng thì họ phải tự vào nền tảng ẩn hoặc xóa. Người dùng chỉ hỏi cách hủy hay hỏi tình trạng thì trả lời, không chạy. Không tự chép lại tệp từ `da-huy/`, không sửa `huy-duyet.json`.

## Quy định chung

Nền tảng khác ba tên trên thì từ chối, không đoán tên gần giống. Skill này không tự đăng bài và không cần khóa hay mật khẩu nào.

Cần Python 3.9 trở lên (không cài thêm thư viện) và `ssh-keygen` của hệ điều hành, bản 8.1 trở lên.

Giới hạn: script tin khóa ghi trong `ho-so/nguoi-duyet.txt`. Ai sửa được tệp đó thì đổi được người duyệt, nên thay đổi của tệp phải được người phụ trách xem trong git. `kiem.json` và `huy-duyet.json` cũng không có chữ ký riêng: sửa `kiem.json` sau khi duyệt thì chữ ký hỏng, nhưng sửa trước khi duyệt thì script không biết. Khi đóng gói xong, script in dấu khóa để đối chiếu với dấu mà người duyệt nhận được lúc chạy `--tao-khoa`. Người duyệt không được nạp khóa vào ssh-agent (`ssh-add`), vì khi đó chương trình khác ký được mà không cần mật khẩu.
