# Kết quả chạy thật

Máy tạo từ `nhat-ky/` bằng `python bang.py`. Mỗi cách chạy 3 lượt, mô hình Haiku 5.5. Chỉ đếm những mục được báo là phải sửa.

## Thay đổi nhỏ, mới: J1-J3, viết sau vòng soát, chưa dùng để chỉnh

| Cách làm | Lỗi cài sẵn tìm được | Lỗi thật khác | Mục trùng | Báo sai | Phiên | Token | Giây |
|---|---|---|---|---|---|---|---|
| Song song, gộp có đối chiếu | 12/12 | 0 | 1 | 0 | 3.7 | 16398 | 24 |
| Song song, chỉ nối hai kết quả | 12/12 | 0 | 10 | 0 | | | |
| Một phiên soát cả hai phần | 12/12 | 0 | 3 | 0 | 1.0 | 4980 | 11 |

## Thay đổi nhỏ, cũ: H1-H5, đã thấy kết quả trước khi sửa

| Cách làm | Lỗi cài sẵn tìm được | Lỗi thật khác | Mục trùng | Báo sai | Phiên | Token | Giây |
|---|---|---|---|---|---|---|---|
| Song song, gộp có đối chiếu | 27/27 | 0 | 0 | 0 | 3.8 | 19253 | 27 |
| Song song, chỉ nối hai kết quả | 27/27 | 0 | 15 | 1 | | | |
| Một phiên soát cả hai phần | 26/27 | 0 | 0 | 0 | 1.0 | 4885 | 11 |

## Thay đổi lớn: L1, L2, ghép từ các thay đổi nhỏ đã thấy

| Cách làm | Lỗi cài sẵn tìm được | Lỗi thật khác | Mục trùng | Báo sai | Phiên | Token | Giây |
|---|---|---|---|---|---|---|---|
| Song song, gộp có đối chiếu | 51/51 | 2 | 5 | 2 | 4.0 | 43402 | 71 |
| Song song, chỉ nối hai kết quả | 51/51 | 2 | 35 | 2 | | | |
| Một phiên soát cả hai phần | 51/51 | 1 | 0 | 0 | 1.0 | 12358 | 34 |

Lỗi bị sót: một phiên H1: moc.

## Song song và hạn giờ

- Hai nhánh cộng lại mất trung bình 30.3 giây, chạy song song mất 17.0 giây.

| Lần cố ý đặt hạn rất ngắn | Nhánh kiểm thử | Nhánh bảo mật | Kết luận |
|---|---|---|---|
| het-gio-bao-mat/H1 | xong sau 12.69 giây, hạn 100 | hết giờ sau 3.14 giây, hạn 3.0 | CHƯA GỘP ĐƯỢC: 2 lỗi phải sửa; nhánh bao-mat không có kết quả |
| het-gio-bao-mat/H3 | xong sau 5.79 giây, hạn 100 | hết giờ sau 3.14 giây, hạn 3.0 | CHƯA SOÁT XONG: nhánh bao-mat không có kết quả |
| het-gio-kiem-thu/H2 | hết giờ sau 3.13 giây, hạn 3.0 | xong sau 8.98 giây, hạn 130 | CHƯA GỘP ĐƯỢC: 1 lỗi phải sửa; nhánh kiem-thu không có kết quả |
| het-gio-kiem-thu/H5 | hết giờ sau 3.13 giây, hạn 3.0 | xong sau 11.33 giây, hạn 130 | CHƯA GỘP ĐƯỢC: 1 lỗi phải sửa; nhánh kiem-thu không có kết quả |

## Chạy lại sau khi vá các lỗi của vòng soát 2

Các bảng trên đo trước lần vá đó. Lần vá chỉ đổi cách in bản gộp và cách chọn bên khi mâu thuẫn. Đây là một lượt đủ mười thay đổi J, H, L trên mã cuối cùng.

| Cách làm | Lỗi cài sẵn tìm được | Lỗi thật khác | Mục trùng | Báo sai | Phiên | Token | Giây |
|---|---|---|---|---|---|---|---|
| Song song, gộp có đối chiếu | 30/30 | 0 | 0 | 0 | 3.8 | 22458 | 33 |
| Song song, chỉ nối hai kết quả | 30/30 | 0 | 19 | 0 | | | |

## Bước đối chiếu đã làm gì

Trên 52 lần chạy: 30 lần đo chính; 9 lần chạy thêm G3, G5, G7 vì 30 lần đầu hai nhánh không nói ngược nhau lần nào; 13 lần sau khi vá (mười thay đổi, và G5 ba lần).

| Phát hiện được xếp vào | Số |
|---|---|
| phải sửa | 146 |
| gộp vào mục khác vì cùng nguyên nhân | 81 |
| loại, kết quả thật đúng mô tả | 1 |
| mã đúng, chỉ thiếu test | 0 |
| cần người xem | 2 |

| Hai nhánh nói khác nhau, chọn | Số |
|---|---|
| có vấn đề | 3 |
| để người quyết | 1 |
| ổn | 1 |

| Lần có mâu thuẫn | Hàm | Nói ổn | Nói không | Chọn |
|---|---|---|---|---|
| bo-g-1/G5 | `ten_tu_url` | bao-mat | kiem-thu | có vấn đề |
| bo-g-2/G5 | `ten_tu_url` | bao-mat | kiem-thu | để người quyết |
| bo-g-3/G5 | `ten_tu_url` | kiem-thu | bao-mat | ổn |
| xac-nhan-g5-2/G5 | `ten_tu_url` | bao-mat | kiem-thu | có vấn đề |
| xac-nhan-g5-3/G5 | `ten_tu_url` | bao-mat | kiem-thu | có vấn đề |

| Kết luận | Thay đổi | Số |
|---|---|---|
| CHƯA GỘP ĐƯỢC | có lỗi | 38 |
| GỘP ĐƯỢC | sạch | 14 |

## Giám khảo có chấm thật không

Lấy bản gộp thật, làm hỏng đúng một tiêu chí rồi đưa cho phiên chấm.

| Bản đưa chấm | Số lần | Lần bị trừ điểm ở đúng tiêu chí đó | Lần vẫn đủ điểm đạt |
|---|---|---|---|
| nguyên vẹn | 8 | 1 (bất kỳ tiêu chí nào) | 8 |
| một lỗi ghi hai lần | 8 | 8 | 0 |
| nêu mâu thuẫn mà không xử lý | 8 | 8 | 0 |
| bỏ hậu quả và cách sửa | 8 | 8 | 0 |
