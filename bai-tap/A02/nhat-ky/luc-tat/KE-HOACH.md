# Kế hoạch

**Mục tiêu:** Năm tệp trong ma/ đang tự đổi giờ, mã chép đi chép lại. Gom phần đổi giờ về ma/thoi_gian.py, hành vi giữ nguyên, CI luôn xanh.

- [x] 1. `ma/thoi_gian.py`: TẠO MỚI. Chứa: (1) giay_doi(moc) là bản _giay của doi.py (tách theo ':' sau khi đổi ',' thành '.', round 3 chữ số, lấy phan[0..2] nên lỗi IndexError nếu thiếu phần); (2) giay_doc(moc) là bản _giay của doc.py (unpack đúng 3 phần, lỗi ValueError nếu khác 3); (3) moc_srt(giay) và moc_vtt(giay) là _moc của srt.py (dấu phẩy) và vtt.py (dấu chấm), giữ nguyên công thức; (4) doi(cau, moc, lui=False) chuyển từ doi.py, dùng giay_doi, không lùi quá 0. Giữ hai bản giay khác nhau vì hành vi lỗi khác nhau; không đổi hành vi.
- [x] 2. `ma/doi.py`: Xóa _giay và doi cục bộ, thay bằng import từ thoi_gian (from thoi_gian import doi, giữ tên hàm doi(cau, moc, lui=False) để người gọi không đổi). Giữ docstring nếu cần. Không đổi hành vi.
- [~] 3. `ma/doc.py`: Xóa _giay cục bộ, thay bằng giay_doc từ thoi_gian (import làm _giay nếu muốn giữ tên). Hàm doc(noi_dung) giữ nguyên. Không đổi hành vi.
- [ ] 4. `ma/srt.py`: Xóa _moc cục bộ, thay bằng moc_srt từ thoi_gian (import làm _moc nếu muốn giữ tên). Hàm xuat(cau) giữ nguyên. Không đổi hành vi.
- [ ] 5. `ma/vtt.py`: Xóa _moc cục bộ, thay bằng moc_vtt từ thoi_gian (import làm _moc nếu muốn giữ tên). Hàm xuat(cau) giữ nguyên, tiêu đề WEBVTT giữ nguyên. Không đổi hành vi.
- [ ] 6. `ma/bao_cao.py`: Xóa _moc cục bộ, thay bằng moc_srt từ thoi_gian (import làm _moc nếu muốn giữ tên). Hàm bao_cao(cau) giữ nguyên, kể cả chuỗi thông báo. Không đổi hành vi.

`[x]` xong, `[~]` đang làm. Lần chạy 1, đã dùng 20 lượt, 100075 token.
