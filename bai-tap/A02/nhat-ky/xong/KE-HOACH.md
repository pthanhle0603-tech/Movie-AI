# Kế hoạch

**Mục tiêu:** Năm tệp trong ma/ đang tự đổi giờ, mã chép đi chép lại. Gom phần đổi giờ về ma/thoi_gian.py, hành vi giữ nguyên, CI luôn xanh.

- [x] 1. `ma/thoi_gian.py`: Tạo mới. Hàm moc_sang_giay(moc) -> float: lấy đúng logic _giay của doc.py (strip, thay ',' bằng '.', tách ':' ra 3 phần gio, phut, giay bằng unpack chặt, trả round(int(gio)*3600 + int(phut)*60 + float(giay), 3)). Hàm moc_sang_giay_linh_hoat(moc) -> float: đúng logic _giay của doi.py (strip, thay ',' bằng '.', tách ':' rồi lấy phan[0], phan[1], phan[2] bằng chỉ số, không unpack chặt, để giữ hành vi chấp nhận nhiều phần hơn 3). Hàm giay_sang_moc(giay, phay=True) -> str: đúng logic _moc của srt.py/bao_cao.py (ms = round(giay*1000), trả HH:MM:SS,mmm); khi phay=False thì dùng dấu '.' thay ',' như vtt.py. Không đổi hành vi, chưa sửa tệp nào khác.
- [x] 2. `ma/doc.py`: Sửa đúng tệp này: xóa hàm _giay cục bộ, import moc_sang_giay từ ma.thoi_gian (hoặc from .thoi_gian import moc_sang_giay tùy cách package chạy) và đổi lời gọi _giay(...) trong doc(noi_dung) thành moc_sang_giay(...). Giữ nguyên hàm doc(noi_dung) và kết quả trả về.
- [x] 3. `ma/doi.py`: Sửa đúng tệp này: xóa hàm _giay cục bộ, import moc_sang_giay_linh_hoat từ thoi_gian và đổi _giay(moc) trong doi(cau, moc, lui=False) thành moc_sang_giay_linh_hoat(moc). Giữ nguyên công thức lech, round(...,3), và max(..., 0) để không lùi quá 0.
- [x] 4. `ma/srt.py`: Sửa đúng tệp này: xóa hàm _moc cục bộ, import giay_sang_moc từ thoi_gian và đổi trong xuat(cau) các _moc(c['bat_dau']) và _moc(c['ket_thuc']) thành giay_sang_moc(...) với phay=True (mặc định). Giữ nguyên định dạng đầu ra và dấu xuống dòng.
- [x] 5. `ma/vtt.py`: Sửa đúng tệp này: xóa hàm _moc cục bộ, import giay_sang_moc từ thoi_gian và đổi trong xuat(cau) các lời gọi _moc(...) thành giay_sang_moc(..., phay=False) để giữ dấu chấm. Giữ nguyên tiêu đề 'WEBVTT\n\n' và cách nối dòng.
- [x] 6. `ma/bao_cao.py`: Sửa đúng tệp này: xóa hàm _moc cục bộ, import giay_sang_moc từ thoi_gian và đổi trong bao_cao(cau) hai chỗ dùng _moc(...) (giờ kết thúc lớn nhất và bat_dau của câu khó đọc nhất) thành giay_sang_moc(...) với phay=True. Giữ nguyên nội dung thông báo tiếng Việt.

`[x]` xong, `[~]` đang làm. Lần chạy 2, đã dùng 47 lượt, 268492 token.
