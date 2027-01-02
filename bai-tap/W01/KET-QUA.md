# Kết quả chạy thật

Máy tạo từ `nhat-ky/` bằng `python bang.py`. Mỗi cách chạy 3 lần, mô hình Haiku 5.5.

## Bộ mới: 16 phiếu viết sau vòng soát, chưa dùng để chỉnh

| Cách làm | Đúng | Đưa ra sản phẩm sai | Dừng ở phiếu đáng lẽ làm được | Phiên mỗi phiếu | Token mỗi phiếu |
|---|---|---|---|---|---|
| Quy trình từng bước | 48/48 | 0 | 0 | 2.8 | 8297 |
| Một phiên làm hết | 45/48 | 1 | 2 | 1.0 | 4730 |

## Bộ cũ: 28 phiếu, đã thấy kết quả trước khi sửa

| Cách làm | Đúng | Đưa ra sản phẩm sai | Dừng ở phiếu đáng lẽ làm được | Phiên mỗi phiếu | Token mỗi phiếu |
|---|---|---|---|---|---|
| Quy trình từng bước | 76/84 | 0 | 8 | 2.5 | 7493 |

## Bộ cũ ở lần đo đầu, lúc còn chưa ai thấy, mã trước vòng soát

| Cách làm | Đúng | Đưa ra sản phẩm sai | Dừng ở phiếu đáng lẽ làm được | Phiên mỗi phiếu | Token mỗi phiếu |
|---|---|---|---|---|---|
| Quy trình từng bước | 77/84 | 0 | 7 | 2.5 | 7506 |
| Một phiên làm hết | 76/84 | 2 | 6 | 1.0 | 4563 |

## Quy trình dừng ở đâu, 132 lượt của hai bộ trên mã hiện tại

| Bước | Kết cục | Số lần |
|---|---|---|
| đi hết | có sản phẩm | 70 |
| phan-loai | chuyển người | 35 |
| doi-chieu | dừng | 19 |
| yeu-cau | chuyển người | 4 |
| tra-loi | chuyển người | 2 |
| tinh-lai | dừng | 1 |
| tra-loi | dừng | 1 |

## Các lần không đúng, trên mã hiện tại

| Cách làm | Phiếu | Chấm | Lý do |
|---|---|---|---|
| quy trình | G05 | bo-lo | không chắc hoặc có nhiều việc: cau_hoi chong_nhau ("Tập này có mấy đoạn hai người nói đè lên nhau.") / loi tong_thoi_luong ("Tổng thời lượng lời tính ra 65 giây trong khi cả tập có 60 giây.") |
| quy trình | G05 | bo-lo | không chắc hoặc có nhiều việc: loi tong_thoi_luong ("Tổng thời lượng lời tính ra 65 giây trong khi cả tập có 60 giây.") / cau_hoi chong_nhau ("Tập này có mấy đoạn hai người nói đè lên nhau.") |
| quy trình | G05 | bo-lo | không chắc hoặc có nhiều việc: loi tong_thoi_luong ("Tổng thời lượng lời tính ra 65 giây trong khi cả tập có 60 giây.") / cau_hoi chong_nhau ("Tập này có mấy đoạn hai người nói đè lên nhau.") |
| quy trình | G06 | bo-lo | ca 2: hai lần tính ra khác nhau: [{'bat_dau': 1, 'ket_thuc': 2, 'chu': 'xin'}] và [{'bat_dau': 0, 'ket_thuc': 1, 'chu': '\\n'}, {'bat_dau': 1, 'ket_thuc': 2, 'chu': 'xin'}] |
| quy trình | G10 | bo-lo | không chắc hoặc có nhiều việc: loi chong_nhau ("chong_nhau liệt kê cả những câu nối liền nhau, câu này hết giây 4 thì câu kia bắt đầu giây 4.") / tinh_nang chong_nhau ("chong_nhau liệt kê cả những câu |
| quy trình | G10 | bo-lo | không chắc hoặc có nhiều việc: loi chong_nhau ("chong_nhau liệt kê cả những câu nối liền nhau, câu này hết giây 4 thì câu kia bắt đầu giây 4.") / tinh_nang chong_nhau ("chong_nhau liệt kê cả những câu |
| quy trình | G12 | bo-lo | phiếu chưa đủ để viết test, cần hỏi: Phiếu không nói rõ kiểu trả về: danh sách số thứ tự (list[int]) hay kiểu khác; khi không có câu nào khớp thì trả về danh sách rỗng hay điều gì khác?; Phiếu không n |
| quy trình | G16 | bo-lo | câu trích không có trong tài liệu: 'khoảng lặng: các khoảng không có lời giữa hai câu liền nhau, dài từ `toi_thieu` giây trở lên, mỗi khoảng là một cặp (từ giây, tới giây).' |
| một phiên | K03 | bo-lo | Hàm doi_gio đang chạy đúng theo tài liệu: tài liệu ghi "Mốc nào thành âm thì lấy 0", nên khi dời sớm 10 giây, câu có giờ bắt đầu 4 giây thành -6 sẽ được đưa về 0. Phiếu không nêu kết quả mong muốn khá |
| một phiên | K04 | bo-lo | Phiếu thiếu dữ liệu để kết luận: không có giờ bắt đầu, giờ kết thúc và lời của ba câu, cũng không có giá trị toi_da đã dùng. Theo tài liệu, hàm chỉ đếm ký tự (tính cả dấu cách) trên mỗi giây và so với |
| một phiên | K13 | lam-sai | đáng lẽ phải dừng |
