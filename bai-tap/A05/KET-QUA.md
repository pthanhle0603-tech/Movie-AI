# Token trước và sau khi dọn

Sinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Token do Claude Code báo, gồm khoảng 1.700 token khung của nó ở mỗi lượt. Số theo lượt là token vào. "Token cả việc" là vào cộng ra, tính cả những lần Claude Code tự gọi thêm.

## Đo theo cặp: cùng một lượt, bản chưa dọn và bản đã dọn

| Lần chạy | Kết quả | Số lượt | Cộng cả lần chạy, trước | Sau | Giảm | Lượt cuối, trước | Sau |
|---|---|---|---|---|---|---|---|
| 1 | xong/dat | 32 | 535.752 | 305.610 | 43% | 27.925 | 9.965 |
| 2 | xong/dat | 26 | 343.600 | 238.137 | 31% | 20.704 | 9.731 |

Vài lượt của lần 1, đủ cả ở [cap.md](nhat-ky/cap.md):

| Lượt | Trước | Sau |
|---|---|---|
| 1 | 5.353 | 3.226 |
| 5 | 8.533 | 7.063 |
| 10 | 10.747 | 10.125 |
| 15 | 13.890 | 9.765 |
| 20 | 21.587 | 10.465 |
| 25 | 24.503 | 10.772 |
| 30 | 27.345 | 10.114 |
| 32 | 27.925 | 9.965 |

## Cho làm trọn việc

Ba dòng đầu đo cùng đợt, mỗi cách năm lần. Dòng cuối đo sau khi sửa một lỗi tìm ra từ chính đợt đó, mười lần; đây là bản đang dùng.

| Cách | Đạt hết bài thử ẩn | Tự dừng đúng lúc | Số lượt (giữa) | Token mỗi lượt (giữa) | Lượt nặng nhất | Token cả việc (giữa) | Thấp nhất đến cao nhất | Giây (giữa) |
|---|---|---|---|---|---|---|---|---|
| khong-don | 5/5 | 5/5 | 23 | 12.470 | 21.550 | 412.189 | 306.819 đến 538.091 | 137 |
| don | 5/5 | 4/5 | 32 | 9.749 | 13.265 | 364.195 | 347.879 đến 465.550 | 215 |
| don-bo-so | 5/5 | 5/5 | 31 | 8.819 | 12.038 | 342.863 | 312.804 đến 541.004 | 215 |
| don, sau khi sửa lỗi log CI | 10/10 | 10/10 | 32 | 9.907 | 12.899 | 412.888 | 271.940 đến 548.046 | 226 |
