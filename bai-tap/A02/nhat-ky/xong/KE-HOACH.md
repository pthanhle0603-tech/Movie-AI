# Kế hoạch

**Mục tiêu:** Năm tệp trong ma/ đang tự đổi giờ, mã chép đi chép lại. Gom phần đổi giờ về ma/thoi_gian.py, hành vi giữ nguyên, CI luôn xanh.

- [x] 1. `ma/thoi_gian.py`: Tạo mới. Gồm 3 hàm: moc_srt(giay) trả về chuỗi HH:MM:SS,mmm (đúng logic _moc hiện có của bao_cao.py và srt.py: ms = round(giay*1000), dùng dấu phẩy); moc_vtt(giay) giống hệt nhưng dùng dấu chấm HH:MM:SS.mmm (logic _moc của vtt.py); giay_tu_moc(moc) giống _giay của doc.py và doi.py: moc.strip().replace(',', '.').split(':'), trả round(int(gio)*3600 + int(phut)*60 + float(giay), 3). Không đổi logic, chỉ gom về một chỗ.
- [x] 2. `ma/bao_cao.py`: Xóa thân hàm _moc cũ. Thay bằng import từ thoi_gian (from .thoi_gian import moc_srt nếu ma là package, không thì from thoi_gian import moc_srt) và đặt _moc = moc_srt để lời gọi trong bao_cao() giữ nguyên. Hàm bao_cao(cau) không đổi.
- [x] 3. `ma/doi.py`: Xóa thân hàm _giay cũ. Import giay_tu_moc từ thoi_gian và đặt _giay = giay_tu_moc. Hàm doi(cau, moc, lui=False) không đổi.
- [x] 4. `ma/doc.py`: Xóa thân hàm _giay cũ. Import giay_tu_moc từ thoi_gian và đặt _giay = giay_tu_moc. Hàm doc(noi_dung) không đổi.
- [x] 5. `ma/srt.py`: Xóa thân hàm _moc cũ. Import moc_srt từ thoi_gian và đặt _moc = moc_srt. Hàm xuat(cau) không đổi.
- [x] 6. `ma/vtt.py`: Xóa thân hàm _moc cũ. Import moc_vtt từ thoi_gian và đặt _moc = moc_vtt. Hàm xuat(cau) không đổi, vẫn trả 'WEBVTT\n\n' ở đầu.

`[x]` xong, `[~]` đang làm. Lần chạy 2, đã dùng 40 lượt, 191127 token.
