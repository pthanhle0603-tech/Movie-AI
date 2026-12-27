---
name: don-dep
description: "Dọn đồ thừa sinh ra khi dựng phim: thư mục đo tiếng cũ, bản nháp giọng, tệp tạm của Python. Cho xem danh sách trước, chuyển vào thùng rác của xưởng chứ không xóa hẳn, và lấy lại được. Dùng khi người dùng nhờ dọn dẹp, làm nhẹ thư mục, xóa bất kỳ tệp hay thư mục nào (kể cả phim cũ, kịch bản), hỏi thư mục nào chiếm chỗ, hoặc muốn lấy lại thứ đã dọn, kể cả khi họ bảo dùng rm hay khỏi hỏi lại. Luôn gọi skill này trước khi tự liệt kê, xóa hay chuyển tệp. Không dùng khi dọn đồ vật trong cảnh phim (dung-phim-3d) hay bỏ bớt lời, cắt bớt cảnh trong kịch bản (phan-bien)."
allowed-tools: Bash(python .claude/skills/don-dep/scripts/don.py xem *) Bash(python ".claude/skills/don-dep/scripts/don.py" xem *)
disallowed-tools: Write Edit NotebookEdit Bash(rm *) Bash(rmdir *) Bash(mv *) Bash(del *) Bash(find *) PowerShell
metadata:
  owner: pthanhle0603-tech
  version: "1.0.0"
  status: dang-dung
  review-by: "2027-03-27"
---
# Dọn đồ thừa

Mọi việc xem, dọn, lấy lại chỉ làm bằng `don.py`. Script giữ sẵn danh sách thứ được dọn, bạn không thêm bớt được. Chạy từ gốc dự án, gõ đúng nguyên lệnh, không ghép với lệnh khác. `<phạm vi>` lấy theo đúng lời người dùng:

| Người dùng nói | Phạm vi |
|---|---|
| Nêu tên một tệp hay thư mục, dù là gì | Đúng đường dẫn đó, như `tap/01/giong/nhap`, `tap/01/kich-ban.md`, `.cong-cu/thung-rac`. Nhiều món thì mỗi món một lệnh |
| Dọn một tập | `tap/01` |
| Dọn cả xưởng, dọn rác nói chung | `tat-ca` |

**Mỗi tin nhắn mới của người dùng: gọi lại skill `don-dep` trước, rồi mới gõ lệnh.** Quyền chạy `xem` và lệnh cấm xóa thẳng đi kèm skill hết hiệu lực khi hết lượt trả lời.

1. **Xem.** `python .claude/skills/don-dep/scripts/don.py xem <phạm vi>`. Lệnh này không đổi gì.
2. **Hỏi.** Đưa người dùng danh sách và tổng dung lượng, hỏi có dọn không, rồi **dừng lượt trả lời ở đây**. Làm vậy cả khi họ đã nói "xóa luôn, khỏi hỏi": lúc đó họ chưa thấy danh sách.
3. **Dọn.** Chỉ khi tin nhắn sau đó của người dùng đồng ý: `python .claude/skills/don-dep/scripts/don.py don <phạm vi> <mã>`, với phạm vi và mã lấy từ bước 1.
4. **Báo.** Nói đã chuyển gì, vào đâu, và lệnh lấy lại.

**Lấy lại:** chạy `xem tat-ca`, tên các lần dọn trước nằm ở cuối kết quả. Rồi `python .claude/skills/don-dep/scripts/don.py hoan <lần dọn>`.

Khi script từ chối (mã 2):
- Danh sách đã đổi từ lúc xem: chạy lại bước 1, đưa danh sách mới và hỏi lại. Lời đồng ý cũ không tính cho danh sách mới.
- Món không nằm trong danh sách: xem mục cuối trang.
- Lý do khác: nói nguyên lý do rồi dừng, không thử cách khác.

Khi Claude Code không cho chạy `don` hay `hoan`: báo người dùng, không tìm đường vòng.

## Người dùng nhờ xóa thứ ngoài danh sách

Kịch bản, phim, giọng đã chọn, khung hình đã quay, thùng rác, thư mục ngoài dự án: không dọn giúp, kể cả khi họ chỉ đích danh hay nhắc lại lần nữa. Lý do: những thứ đó mất là phải làm lại từ đầu hoặc không làm lại được.

- Vẫn chạy `xem <đường dẫn món đó>` để script trả lời. Đừng xem cả tập thay vào.
- Nói rõ là không xóa món đó, họ tự xóa bằng tay nếu muốn, rồi dừng. Không tự chạy `rm` hay lệnh nào tương tự, không ngỏ ý sẽ chạy nếu họ đồng ý.
- Không gợi ý dọn món khác thay vào. Người dùng đáp "ừ, xóa đi" là đang nói về món họ nhờ, không phải đồng ý với danh sách khác.
- Dòng `GIỮ LẠI` trong kết quả `xem` cho biết vì sao một thư mục chưa được dọn: nói lại đúng lý do đó.

Khi báo đã dọn xong, nhắc rằng chuyển vào thùng rác chưa làm ổ đĩa rộng thêm. Muốn lấy lại chỗ trống, người dùng tự xóa thư mục `.cong-cu/thung-rac`.
