# So sánh các bản prompt

`cham.py` ghi ra, không sửa tay. 24 báo lỗi trong holdout, mỗi bản chạy nhiều lượt.

| Bản | Đúng hoàn toàn | Từng lượt | Đúng loại | Đúng mức | Đúng định dạng | Ổn định | Đúng cả mọi lượt |
|---|---|---|---|---|---|---|---|
| A: không ví dụ | 67/72 (93%) | 23, 22, 22 | 67/72 (93%) | 71/72 (99%) | 72/72 (100%) | 22/24 | 21/24 |
| B: 3 ví dụ dễ | 63/72 (88%) | 21, 21, 21 | 66/72 (92%) | 69/72 (96%) | 72/72 (100%) | 20/24 | 19/24 |
| C: 5 ví dụ đa dạng | 64/72 (89%) | 21, 20, 23 | 67/72 (93%) | 68/72 (94%) | 72/72 (100%) | 19/24 | 19/24 |
| D: bỏ định nghĩa, không ví dụ | 29/72 (40%) | 8, 11, 10 | 53/72 (74%) | 46/72 (64%) | 72/72 (100%) | 15/24 | 6/24 |
| E: bỏ định nghĩa, 5 ví dụ của C | 42/72 (58%) | 13, 16, 13 | 58/72 (81%) | 51/72 (71%) | 72/72 (100%) | 12/24 | 10/24 |

- **Đúng hoàn toàn:** đúng loại, đúng mức và bằng chứng chép nguyên văn.
- **Ổn định:** số báo lỗi mà mọi lượt cho cùng loại và mức, kể cả khi cùng sai.

## Câu phân loại sai

| Bản | Câu | Đáp án | Mô hình trả lời |
|---|---|---|---|
| A | H06 | chu/nang | hinh/nhe (1 lần) |
| A | H11 | chuyen_dong/nhe | hinh/nhe (1 lần) |
| A | H14 | chuyen_dong/nhe | tieng/nhe (3 lần) |
| B | H07 | hinh/vua | hinh/nhe (2 lần) |
| B | H09 | chuyen_dong/vua | chuyen_dong/nhe (1 lần) |
| B | H11 | chuyen_dong/nhe | hinh/nhe (1 lần) |
| B | H14 | chuyen_dong/nhe | tieng/nhe (3 lần) |
| B | H16 | chu/nhe | hinh/nhe (2 lần) |
| C | H01 | hinh/vua | hinh/nang (1 lần) |
| C | H11 | chuyen_dong/nhe | hinh/nhe (1 lần) |
| C | H12 | tieng/vua | tieng/nhe (2 lần) |
| C | H14 | chuyen_dong/nhe | tieng/nhe (1 lần), chu/nhe (1 lần) |
| C | H15 | chu/vua | tieng/nhe (1 lần), tieng/vua (1 lần) |
| D | H01 | hinh/vua | chuyen_dong/vua (3 lần) |
| D | H02 | noi_canh/vua | hinh/vua (2 lần) |
| D | H03 | hinh/nhe | hinh/vua (1 lần), chuyen_dong/nhe (1 lần) |
| D | H04 | tieng/vua | tieng/nhe (3 lần) |
| D | H05 | hinh/nang | hinh/vua (2 lần) |
| D | H06 | chu/nang | chu/vua (3 lần) |
| D | H07 | hinh/vua | hinh/nhe (3 lần) |
| D | H08 | gop_y/khong | gop_y/nhe (1 lần) |
| D | H10 | chuyen_dong/nang | hinh/nang (3 lần) |
| D | H11 | chuyen_dong/nhe | hinh/nhe (2 lần), hinh/vua (1 lần) |
| D | H14 | chuyen_dong/nhe | tieng/nhe (2 lần) |
| D | H15 | chu/vua | chu/nhe (2 lần) |
| D | H17 | noi_canh/vua | hinh/vua (1 lần) |
| D | H19 | chu/nang | hinh/vua (1 lần) |
| D | H20 | tieng/vua | tieng/nhe (3 lần) |
| D | H21 | chua_ro/khong | chua_ro/nhe (3 lần) |
| D | H22 | chua_ro/khong | chua_ro/vua (3 lần) |
| D | H23 | gop_y/khong | chua_ro/khong (3 lần) |
| E | H01 | hinh/vua | chuyen_dong/vua (2 lần) |
| E | H02 | noi_canh/vua | noi_canh/nhe (1 lần) |
| E | H03 | hinh/nhe | chuyen_dong/vua (2 lần) |
| E | H04 | tieng/vua | tieng/nhe (2 lần) |
| E | H05 | hinh/nang | hinh/vua (2 lần) |
| E | H07 | hinh/vua | hinh/nhe (2 lần), noi_canh/nhe (1 lần) |
| E | H08 | gop_y/khong | hinh/khong (1 lần), noi_canh/nhe (1 lần) |
| E | H10 | chuyen_dong/nang | hinh/nang (2 lần) |
| E | H11 | chuyen_dong/nhe | hinh/vua (1 lần), hinh/nhe (2 lần) |
| E | H14 | chuyen_dong/nhe | tieng/nhe (1 lần), chuyen_dong/vua (1 lần) |
| E | H15 | chu/vua | chu/nhe (3 lần) |
| E | H17 | noi_canh/vua | noi_canh/nhe (2 lần) |
| E | H20 | tieng/vua | tieng/nhe (3 lần) |
| E | H23 | gop_y/khong | hinh/khong (1 lần) |

## Trả lời hỏng định dạng

Không có.
