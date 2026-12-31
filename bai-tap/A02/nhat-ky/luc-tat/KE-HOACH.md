# Kế hoạch

**Mục tiêu:** Năm tệp trong ma/ đang tự đổi giờ, mã chép đi chép lại. Gom phần đổi giờ về ma/thoi_gian.py, hành vi giữ nguyên, CI luôn xanh.

- [x] 1. `ma/thoi_gian.py`: Tạo tệp mới với ba hàm: moc_srt(giay) và moc_vtt(giay) đều dùng logic _moc hiện có, moc_srt dùng dấu phẩy, moc_vtt dùng dấu chấm; doc_giay(moc) giữ đúng cách của doc.py (tách đúng 3 phần, replace ',' thành '.', round(..., 3)); doi_giay(moc) giữ đúng cách của doi.py (lấy phan[0..2], không kiểm tra số phần). Không đổi hành vi nào.
- [x] 2. `ma/bao_cao.py`: Xoá hàm _moc cục bộ, thay bằng 'from thoi_gian import moc_srt as _moc' (hoặc gọi moc_srt trực tiếp). Giữ nguyên bao_cao(cau).
- [~] 3. `ma/doc.py`: Xoá hàm _giay cục bộ, thay bằng doc_giay từ thoi_gian. Giữ nguyên doc(noi_dung).
- [ ] 4. `ma/doi.py`: Xoá hàm _giay cục bộ, thay bằng doi_giay từ thoi_gian. Giữ nguyên doi(cau, moc, lui=False), kể cả logic không lùi quá 0.
- [ ] 5. `ma/srt.py`: Xoá hàm _moc cục bộ, thay bằng moc_srt từ thoi_gian. Giữ nguyên xuat(cau).
- [ ] 6. `ma/vtt.py`: Xoá hàm _moc cục bộ, thay bằng moc_vtt từ thoi_gian (dấu chấm). Giữ nguyên xuat(cau).

`[x]` xong, `[~]` đang làm. Lần chạy 1, đã dùng 24 lượt, 132862 token.
