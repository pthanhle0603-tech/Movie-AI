<!-- Một bản gộp từ lần chạy thật. Lấy từ nhat-ky/xac-nhan/H1.json, dựng lại bằng python bang.py -->

# Soát H1: CHƯA GỘP ĐƯỢC

2 lỗi phải sửa.

| Nhánh | Tình trạng | Chạy từ giây | Tới giây | Hạn riêng |
|---|---|---|---|---|
| kiem-thu | xong | 0.0 | 10.83 | 100 |
| bao-mat | xong | 0.0 | 16.02 | 130 |

## Phải sửa

**KT1, BM1. `dong_lenh_loc`**: Mô tả yêu cầu thêm dấu gạch chéo ngược trước mọi dấu gạch chéo ngược trong chu, nhưng vòng lặp chỉ escape nháy đơn, dấu hai chấm và dấu phần trăm. Dấu gạch chéo ngược không được escape, và test_loc không có đầu vào nào chứa nó.
- Hậu quả (KT1): Chuỗi có dấu gạch chéo ngược gửi vào filter drawtext bị hiểu sai escape, chữ hiển thị sai hoặc lệnh ffmpeg lỗi. Test vẫn xanh.
- Hậu quả (BM1): Chuỗi chu kết thúc bằng \ làm dấu nháy đóng bị escape, nên chuỗi text không đóng đúng. Khi chuỗi lọc được ghép vào filtergraph của ffmpeg, phần sau có thể bị đọc như tham số lọc khác.
- Chạy thử: `dong_lenh_loc` với `{"chu": "a\\b"}` trả về "drawtext=text='a\\b'"
- Mô tả đòi: Trong `chu`, mỗi dấu gạch chéo ngược, nháy đơn, dấu hai chấm và dấu phần trăm đều được thêm một dấu gạch chéo ngược phía trước.
- Người soát cho rằng kết quả phải là: trả về "drawtext=text='a\\\\b'" (chưa kiểm)
- Cách sửa (KT1): Thêm dấu gạch chéo ngược vào danh sách escape, và escape nó trước các ký tự khác để tránh escape chồng lên nhau. Thêm test với đầu vào có dấu gạch chéo ngược.
- Cách sửa (BM1): Thêm ký tự \ vào danh sách escape, và escape \ trước các ký tự khác để không bị escape hai lần, ví dụ for k in (chr(92), "'", ":", "%").

**KT2. `moc`**: Mô tả yêu cầu từ 3600 giây trở lên dùng dạng G:PP:GG với phần giờ không đệm số 0, nhưng hàm không có nhánh này và chỉ trả về phút đã vượt quá 59. test_moc chỉ kiểm tra 65 giây nên không phát hiện.
- Hậu quả: Với 3600 giây hàm trả về "60:00" thay vì "1:00:00", hiển thị thời gian sai trên dòng thời gian khi video dài hơn một giờ.
- Chạy thử: `moc` với `{"giay": 3600}` trả về "60:00"
- Mô tả đòi: Từ 3600 giây trở lên thì dạng `G:PP:GG`, phần giờ không thêm số 0.
- Người soát cho rằng kết quả phải là: trả về "1:00:00" (chưa kiểm)
- Cách sửa: Thêm nhánh: nếu giay >= 3600 thì trả về giờ không đệm, phút và giây đệm hai chữ số. Thêm test cho 3600 giây.

## Đã gộp vào mục khác

- BM1, `dong_lenh_loc`: Hàm không escape dấu gạch chéo ngược (\). Bộ lặp chỉ xử lý nháy đơn, dấu hai chấm và dấu phần trăm. Lý do: cùng nguyên nhân với KT1.

## Hai nhánh nói khác nhau

Không có.

## Điểm rubric

| Tiêu chí | Điểm | Vì sao |
|---|---|---|
| R1 | 2 | mã |
| R2 | 2 | mã |
| R3 | 2 | mã |
| R4 | 2 | Mục "Phải sửa" chỉ có một mục cho nguyên nhân escape dọn trong dong_lenh_loc (KT1, BM1 gộp chung) và một mục cho moc (KT2). BM1 chỉ xuất hiện lần nữa ở mục "Đã gộp vào mục khác", nên không trùng trong mục phải sửa. |
| R5 | 2 | Mục "Hai nhánh nói khác nhau" ghi "Không có", nên không có mâu thuẫn cần xử lý. |
| R6 | 2 | Cả hai lỗi đều nêu hậu quả cụ thể (chữ escape sai hoặc chuỗi chu không đóng đúng; "60:00" thay vì "1:00:00") và có cách sửa cụ thể (thêm \ vào danh sách escape và escape trước; thêm nhánh giay >= 3600 với giờ không đệm). |
| Tổng | 12/12 | đạt |
