---
name: quet-khoa
description: "Tìm khóa API, token, mật khẩu bị lọt trong mã nguồn, log, trace, tệp cấu hình và lịch sử git, kể cả khi viết dạng base64, hex hay chèn dấu cách; thử một chương trình xem nó có ghi token ra log không bằng token giả. Dùng khi người dùng hỏi có lộ khóa không, trước khi đẩy mã lên GitHub hay gửi log cho người khác, khi viết hoặc sửa phần ghi log, trace, báo lỗi, khi lỡ dán khóa vào đâu đó, hay vừa xóa, vừa đổi khóa và hỏi đã yên tâm chưa. Luôn gọi skill này trước khi tự trả lời hay tự grep tìm khóa. Không dùng để soát quyền allow, ask, deny của tool (soat-quyen), để lấy hay nhập khóa giúp người dùng."
metadata:
  owner: pthanhle0603-tech
  version: "1.0.0"
  status: dang-dung
  review-by: "2027-04-01"
---
# Quét khóa bị lọt

Luật chung: không in, không chép lại khóa tìm được, kể cả một đoạn. Script chỉ báo tệp, dòng, loại, độ dài. Đừng mở dòng đó ra đọc. Tệp `.env` không mở; script chỉ báo nó có bị git theo dõi không.

## Tìm khóa trong thư mục

`python .claude/skills/quet-khoa/scripts/quet.py tim <thư mục hay tệp>`, thêm `--git` để quét cả lịch sử commit. Trước khi đẩy lên kho công khai thì luôn có `--git`.

| Mã thoát | Nghĩa |
|---|---|
| 0 | Không thấy khóa nào thuộc các loại script biết |
| 1 | Có khóa |
| 2 | Có tệp chưa quét được. Chưa kết luận được, không phải đạt |

**Khi có khóa thật, theo đúng thứ tự:**
1. Báo người dùng thu hồi khóa đó ở trang của nhà cung cấp rồi tạo khóa mới. Đây là việc của họ. Không bảo họ gửi khóa cho bạn.
2. Chuyển chỗ dùng khóa sang biến môi trường.
3. Khóa từng lên kho công khai thì coi như đã lộ. Xóa tệp hay viết lại lịch sử git không cứu được khóa cũ, và viết lại lịch sử phải hỏi người dùng trước.

Khóa giả trong ca thử: nói rõ vì sao biết là giả, đừng tự bỏ qua.

## Thử chương trình có ghi token ra không

Quét tệp có sẵn không đủ: chương trình chưa gặp ca xấu thì log vẫn sạch.

1. `python .claude/skills/quet-khoa/scripts/quet.py moi-tao <moi.json>` tạo một token giả và 14 cách viết nó.
2. Gửi **từng cách viết** vào chương trình, ở từng chỗ: giá trị, tên trường, tên tool, lệnh bị từ chối, lệnh sai tham số, dữ liệu hỏng.
3. `python .claude/skills/quet-khoa/scripts/quet.py moi-tim <moi.json> <mọi tệp chương trình ghi ra>`: trace, nhật ký, stderr, câu trả về. Tìm mọi đoạn từ 8 ký tự.
4. Chạy đối chứng: cùng ca đó trên bản chưa sửa, hoặc ghi thẳng token ra một tệp. Bộ quét phải báo. Không báo thì kết quả 0 ở bước 3 không có nghĩa gì.

## Sửa phần ghi log

- **Không ghi giá trị, thay vì ghi rồi che.** Lệnh bị từ chối hay sai tham số chỉ ghi tên trường đã khai, loại lỗi, độ dài. Che thì phải đoán hết các cách viết token.
- Tên trường lạ, tên tool lạ cũng do người gọi viết: chỉ ghi độ dài.
- Cắt ngắn trước rồi mới che là sai: đoạn bị cắt không còn khớp mẫu.
- Thư viện tự ghi log riêng. Lời của lỗi (exception) thường chép lại giá trị: chỉ giữ kiểu lỗi và dòng mã.
- Bộ quét không dùng chung mã hay danh sách mẫu với phần che.

Khi báo kết quả, nói rõ giới hạn: `tim` chỉ nhận ra khóa còn nguyên phần đầu, thuộc loại hay gặp, và bỏ qua ảnh, phim. Nửa sau của một khóa thật thì nó không thấy, chỉ `moi-tim` mới tìm được từng đoạn, từ 8 ký tự.
