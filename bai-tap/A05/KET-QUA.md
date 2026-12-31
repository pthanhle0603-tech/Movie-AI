# Token trước và sau khi dọn

Sinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Mọi số là token vào thật do Claude Code báo, gồm khoảng 1.700 token khung của nó.

## Đo theo cặp: cùng một lượt, bản chưa dọn và bản đã dọn

| Lần chạy | Kết quả | Số lượt | Cộng cả lần chạy, trước | Sau | Giảm | Lượt cuối, trước | Sau |
|---|---|---|---|---|---|---|---|
| 1 | xong/dat | 34 | 579.446 | 329.678 | 43% | 26.481 | 10.043 |
| 2 | xong/dat | 29 | 425.883 | 259.734 | 39% | 22.914 | 9.624 |

Vài lượt của lần 1, đủ cả ở [cap.md](nhat-ky/cap.md):

| Lượt | Trước | Sau |
|---|---|---|
| 1 | 5.728 | 3.201 |
| 5 | 8.803 | 7.285 |
| 10 | 11.148 | 9.913 |
| 15 | 15.608 | 10.058 |
| 20 | 18.778 | 11.684 |
| 25 | 22.961 | 11.366 |
| 30 | 25.868 | 11.810 |
| 34 | 26.481 | 10.043 |

## Cho làm trọn việc, mỗi cách năm lần

| Cách | Đạt hết bài thử ẩn | Số lượt (giữa) | Token mỗi lượt (giữa) | Lượt nặng nhất | Token cả việc (giữa) | Thấp nhất đến cao nhất | Giây (giữa) |
|---|---|---|---|---|---|---|---|
| khong-don | 5/5 | 23 | 12.652 | 20.607 | 377.888 | 371.774 đến 498.930 | 150 |
| don | 5/5 | 30 | 9.726 | 13.124 | 354.752 | 307.031 đến 414.996 | 185 |
| don-bo-so | 5/5 | 30 | 8.169 | 11.841 | 310.425 | 270.968 đến 343.844 | 197 |
