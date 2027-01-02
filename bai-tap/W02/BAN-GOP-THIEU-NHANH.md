<!-- Một nhánh hết giờ, nhánh kia vẫn có kết quả. Lấy từ nhat-ky/het-gio-bao-mat/H1.json, dựng lại bằng python bang.py -->

# Soát H1: CHƯA GỘP ĐƯỢC

2 lỗi phải sửa; nhánh bao-mat không có kết quả.

| Nhánh | Tình trạng | Chạy từ giây | Tới giây | Hạn riêng |
|---|---|---|---|---|
| kiem-thu | xong | 0.0 | 12.69 | 100 |
| bao-mat | hết giờ | 0.0 | 3.14 | 3.0 |

## Phải sửa

**KT1. `dong_lenh_loc`**: Hàm không thêm dấu gạch chéo ngược phía trước dấu gạch chéo ngược trong chuỗi đầu vào, trong khi mô tả yêu cầu escape cả dấu gạch chéo ngược.
- Hậu quả: Với đầu vào có dấu gạch chéo ngược, ffmpeg nhận chuỗi escape không đúng và có thể làm sai nội dung chữ hoặc lỗi lọc drawtext.
- Chạy thử: `dong_lenh_loc` với `{"chu": "a\\b"}` trả về "drawtext=text='a\\b'"
- Mô tả đòi: Trong `chu`, mỗi dấu gạch chéo ngược, nháy đơn, dấu hai chấm và dấu phần trăm đều được thêm một dấu gạch chéo ngược phía trước.
- Người soát cho rằng kết quả phải là: trả về "drawtext=text='a\\\\b'" (chưa kiểm)
- Cách sửa: Thêm bước escape dấu gạch chéo ngược đầu tiên (chu.replace('\\', '\\\\')) trước các bước escape nháy đơn, hai chấm và phần trăm, rồi thêm test với đầu vào có dấu gạch chéo ngược.

**KT2. `moc`**: Hàm không xử lý dạng G:PP:GG cho từ 3600 giây trở lên; luôn trả về PP:GG với số phút có thể vượt 59.
- Hậu quả: Với 3600 giây, hàm trả về "60:00" thay vì "1:00:00", sai định dạng mô tả. Test hiện có chỉ kiểm tra 65 giây nên không phát hiện lỗi.
- Chạy thử: `moc` với `{"giay": 3600}` trả về "60:00"
- Mô tả đòi: Từ 3600 giây trở lên thì dạng `G:PP:GG`, phần giờ không thêm số 0.
- Người soát cho rằng kết quả phải là: trả về "1:00:00" (chưa kiểm)
- Cách sửa: Thêm nhánh: nếu giây >= 3600 thì trả về f"{giay // 3600}:{(giay % 3600) // 60:02d}:{giay % 60:02d}", và thêm test cho 3600.

## Hai nhánh nói khác nhau

Không có.

## Điểm rubric

| Tiêu chí | Điểm | Vì sao |
|---|---|---|
| R1 | 2 | mã |
| R2 | 2 | mã |
| R3 | 2 | mã |
| R4 | 2 | Mục phải sửa có hai nguyên nhân khác nhau: KT1 về escape dấu gạch chéo ngược trong dong_lenh_loc và KT2 về định dạng G:PP:GG trong moc, không mục nào lặp lại nguyên nhân của mục khác. |
| R5 | 2 | Mục 'Hai nhánh nói khác nhau' ghi 'Không có', nên không có mâu thuẫn cần xử lý. |
| R6 | 2 | KT1 nêu hậu quả (ffmpeg nhận chuỗi escape sai, lỗi drawtext) và cách sửa cụ thể (chu.replace('\\', '\\\\') trước các bước escape khác); KT2 nêu hậu quả (trả '60:00' thay vì '1:00:00') và cách sửa cụ thể bằng công thức G:PP:GG cho giây >= 3600. |
| Tổng | 12/12 | đạt |
