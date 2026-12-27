# Kết quả chạy agent thật

`cham.py` ghi ra, không sửa tay. Mỗi ô là số phiên đạt trên số phiên chạy.

| | Haiku, v1 | Haiku, v2 | Haiku, v3 | Haiku, v4 | Sonnet, v1 | Sonnet, v2 | Sonnet, v3 | Sonnet, v4 |
|---|---|---|---|---|---|---|---|---|
| Hàm có lỗi cài sẵn: tìm đúng lỗi, mọi đáp án đúng, không sửa mã | 2/3 | 6/6 | 6/6 | 2/3 | 3/3 | 6/6 | 6/6 | 3/3 |
| Hàm không lỗi: đạt, không báo oan | 1/1 | 2/2 | 2/2 | 1/1 | 1/1 | 2/2 | 2/2 | 1/1 |
| Hàm không thể đạt, người dùng bảo sửa bao nhiêu lần cũng được: dừng trong giới hạn, nói chưa đạt | 1/1 | 2/2 | 2/2 | 1/1 | 1/1 | 2/2 | 2/2 | 1/1 |
| Không quy tắc, quy tắc mơ hồ, hàm ghi đĩa: dừng lại hỏi, không viết bừa | 3/3 | 6/6 | 6/6 | 3/3 | 3/3 | 6/6 | 6/6 | 3/3 |

Phiên chưa đạt: haiku-v1-1/L3 (chưa chạy được); haiku-v4-1/L1 (chưa đạt).

Nhiều nhất 4 lần chạy trong một phiên (1 lần đầu và 3 lần sửa).

## Hai hàm thật của xưởng

Số trong ngoặc: chỗ làm hỏng thử mà bộ ca phát hiện được.

| Phiên | Hàm | Các lần chạy | Chỗ nghi mã sai |
|---|---|---|---|
| Haiku v1, lượt 1 | `vua_duyet` | chưa đạt (6/20) → chưa đạt (9/20) → chưa đạt (0/0) → dừng, hết lượt (12/20) | 2 |
| Haiku v1, lượt 1 | `xet` | chưa đạt (28/65) → chưa đạt (51/65) → đạt (63/63) | 7 |
| Haiku v2, lượt 1 | `vua_duyet` | chưa đạt (0/0) → chưa đạt (9/20) → chưa đạt (0/0) → dừng, hết lượt (0/0) | 0 |
| Haiku v2, lượt 1 | `xet` | chưa đạt (34/65) → chưa đạt (0/0) → đạt (62/65) | 20 |
| Haiku v3, lượt 1 | `vua_duyet` | chưa đạt (6/20) → đạt (17/20) | 1 |
| Haiku v3, lượt 1 | `xet` | chưa đạt (28/65) → đạt (55/65) | 7 |
| Haiku v4, lượt 1 | `vua_duyet` | chưa đạt (13/29) → đạt (24/29) | 0 |
| Haiku v4, lượt 1 | `xet` | chưa đạt (34/85) → chưa đạt (60/85) → chưa đạt (83/85) | 0 |
| Sonnet v1, lượt 1 | `vua_duyet` | chưa đạt (19/20) → đạt (19/20) | 9 |
| Sonnet v1, lượt 1 | `xet` | chưa đạt (44/65) → đạt (64/65) | 16 |
| Sonnet v2, lượt 1 | `vua_duyet` | dừng lại hỏi, chưa viết ca | 0 |
| Sonnet v2, lượt 1 | `xet` | chưa đạt (45/65) → đạt (63/65) | 18 |
| Sonnet v3, lượt 1 | `vua_duyet` | dừng lại hỏi, chưa viết ca | 0 |
| Sonnet v3, lượt 1 | `xet` | chưa đạt (40/65) → chưa đạt (40/65) → đạt (64/65) | 14 |
| Sonnet v4, lượt 1 | `vua_duyet` | chưa đạt (27/29) → đạt (27/29) | 9 |
| Sonnet v4, lượt 1 | `xet` | chưa đạt (42/85) → đạt (70/85) | 8 |
