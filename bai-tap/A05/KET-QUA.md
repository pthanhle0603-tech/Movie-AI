# Token trước và sau khi dọn

Sinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Token do Claude Code báo, gồm khoảng 1.700 token khung của nó ở mỗi lượt. Số theo lượt là token vào. "Token cả việc" là vào cộng ra, tính cả những lần Claude Code tự gọi thêm.

## Đo theo cặp: cùng một lượt, bản chưa dọn và bản đã dọn

| Lần chạy | Kết quả | Số lượt | Cộng cả lần chạy, trước | Sau | Giảm | Lượt cuối, trước | Sau |
|---|---|---|---|---|---|---|---|
| 1 | xong/dat | 30 | 432.628 | 279.704 | 35% | 24.434 | 9.728 |
| 2 | xong/dat | 27 | 360.492 | 257.024 | 29% | 20.935 | 9.830 |

Vài lượt của lần 1, đủ cả ở [cap.md](nhat-ky/cap.md):

| Lượt | Trước | Sau |
|---|---|---|
| 1 | 5.727 | 3.665 |
| 5 | 8.522 | 7.069 |
| 10 | 11.038 | 11.004 |
| 15 | 12.642 | 9.755 |
| 20 | 18.142 | 10.764 |
| 25 | 20.417 | 9.900 |
| 30 | 24.434 | 9.728 |

## Cho làm trọn việc

Ba cách đo cùng một đợt, mỗi cách mười lần. "Giữa" là trung vị. Lượt nặng nhất là số lớn nhất trong mọi lần chạy. Các đợt trước, trên bản mã cũ hơn, ở `nhat-ky/lan-1` và `nhat-ky/lan-2`.

| Cách | Đạt hết bài thử ẩn | Tự dừng đúng lúc | Số lượt (giữa) | Token mỗi lượt (giữa) | Lượt nặng nhất | Token cả việc (giữa) | Thấp nhất đến cao nhất | Giây (giữa) |
|---|---|---|---|---|---|---|---|---|
| khong-don | 10/10 | 10/10 | 25 | 13.478 | 24.285 | 447.390 | 374.212 đến 569.441 | 157 |
| don | 10/10 | 10/10 | 30 | 9.556 | 12.320 | 346.972 | 289.095 đến 501.843 | 202 |
| don-bo-so | 10/10 | 10/10 | 32 | 8.609 | 13.101 | 329.108 | 276.696 đến 499.149 | 214 |
