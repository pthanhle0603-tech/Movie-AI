---
name: kiem-phim
description: "Tìm lỗi trong một bản phim đã dựng: hình nháy, đứng hình, tay hay đồ vật xuyên qua nhau, nhân vật bị cắt mép, chữ khó đọc, phụ đề không khớp lời, tiếng lệch, tiếng quá to hay quá nhỏ; so bản mới với bản cũ sau khi sửa cảnh. Dùng khi người dùng nhờ xem, kiểm hay so một bản phim, kể cả chỉ hỏi một câu ngắn về một tập, như gửi đi được chưa, còn lỗi gì không, sửa xong có hỏng thêm chỗ nào không. Luôn gọi skill này trước khi tự mở tệp phim, phụ đề hay khung hình. Không dùng khi: hỏi kiến thức chung mà không nhắc tới bản phim nào; soát kịch bản hay ý tưởng (phan-bien); nhờ sửa một lỗi chưa sửa (dung-phim-3d); hỏi số liệu người xem (doc-so-lieu); đóng gói để đăng (dong-goi-dang)."
metadata:
  owner: pthanhle0603-tech
  version: "1.0.0"
  status: dang-dung
  review-by: "2027-03-27"
---
# Kiểm phim

Không gửi người dùng bản nào chưa qua đủ ba bước. Người dùng không được là người đầu tiên thấy lỗi.

1. **Máy kiểm.** `D:/cong-cu/kiem/Scripts/python.exe .claude/skills/kiem-phim/scripts/kiem.py <phim.mp4>`. Cạnh phim cần có `nhip.json`, `loi.wav`, `phu-de.srt` (phần ghép phim tạo ra). Đọc `kiem/ket-qua.md`. Mỗi dòng FAIL hoặc WARN: sửa, hoặc ghi lý do vì sao cố ý. Mã 2 là chưa kiểm xong, không phải đạt. Không nới ngưỡng cho qua. Cảnh báo `voice_offset`, `voice_drift` được máy tự đo lại; dòng "báo nhầm, đã loại" ở mục Tổng là không phải lỗi. Script ghi `kiem.json` cạnh phim (số lỗi và mã của đúng bản vừa kiểm) cho skill `dong-goi-dang`; không sửa tay tệp này.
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
