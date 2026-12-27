---
name: kiem-phim
description: Kiểm một bản dựng trước khi gửi người dùng xem. Bắt hình nháy, đứng hình, chữ khó đọc, tiếng lệch, phụ đề sai, độ to sai; soi khung cỡ lớn để tìm lỗi dựng 3D; so bản sửa với bản cũ. Dùng sau mỗi lần ghép phim, sau mỗi lần sửa theo góp ý, hoặc khi người dùng hỏi phim có lỗi gì không, nhờ so bản mới với bản cũ. Không dùng cho kịch bản: việc đó là của phan-bien.
---
# Kiểm phim

Không gửi người dùng bản nào chưa qua đủ ba bước. Người dùng không được là người đầu tiên thấy lỗi.

1. **Máy kiểm.** `D:/cong-cu/kiem/Scripts/python.exe .claude/skills/kiem-phim/scripts/kiem.py <phim.mp4>`. Cạnh phim cần có `nhip.json`, `loi.wav`, `phu-de.srt` (phần ghép phim tạo ra). Đọc `kiem/ket-qua.md`. Mỗi dòng FAIL hoặc WARN: sửa, hoặc ghi lý do vì sao cố ý. Mã 2 là chưa kiểm xong, không phải đạt. Không nới ngưỡng cho qua. Gặp `voice_offset` hay `voice_drift` thì đo lại bằng `D:/cong-cu/kiem/Scripts/python.exe .claude/skills/kiem-phim/scripts/do_lech.py <phim.mp4> <giây đầu>:<giây cuối>` (ví dụ `28.5:29.9`, đúng câu bị báo) trước khi kết luận, vì nhạc to làm máy báo nhầm.
2. **Soi mắt.** Mở hết các tấm `kiem/soi/tam-*.jpg`. Mỗi tấm ghép 4 khung, tức 2 giây phim, nên phim 31 giây có 16 tấm là đủ. Tìm theo thứ tự:
   - tay, đồ vật xuyên qua mặt hay thân; vật lơ lửng; chân không chạm đất
   - mặt nhân vật chính bị che, bị cắt mép, quay sai hướng
   - nhân vật khác hình mẫu trong `ho-so/hinh/`
   - chữ đè lên mắt hoặc lên vật đang là điểm nhấn
   - cảnh tối đến mức không đọc được trên điện thoại
   Chỗ có chuyển động nhanh thì xem từng khung quanh đó.
3. **Xem 3 giây đầu khi tắt tiếng.** Mở `kiem/hinh/hook_sheet.jpg`. Chỉ nhìn các ô đó mà không nói được chuyện gì đang xảy ra thì chưa đạt.

**Sửa theo góp ý:** giữ bản cũ, chạy thêm `--ban-truoc <phim cũ> --cho-sua 12:15` (giây được phép đổi). Chỗ khác thay đổi ngoài ý muốn là lỗi.

**Khi báo người dùng:** nói lỗi nào đã sửa, lỗi nào còn, và rằng tiếng chỉ được đo chứ chưa được nghe. Bộ này không chấm được phim hay hay dở.

Cảnh có cửa, giấy hay tay chuyển động nhanh thì xem dày 3-4 khung một hình, vì lỗi xuyên hình chỉ lộ trong vài khung.

Chi tiết phần đồng bộ: `references/dong-bo.md`. Nguồn (MIT): `qa_video.py`, `check_timeline.py` từ win4r/video-director; `dong-bo/` từ lsall357357/video-sync-qa.
