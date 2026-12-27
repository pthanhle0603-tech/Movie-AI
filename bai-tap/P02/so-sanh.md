# So sánh các bản prompt

`cham.py` ghi ra, không sửa tay. 24 báo lỗi trong holdout, mỗi bản chạy nhiều lượt.

| Bản | Đúng hoàn toàn | Từng lượt | Đúng loại | Đúng mức | Đúng định dạng | Ổn định |
|---|---|---|---|---|---|---|
| A: không ví dụ | 67/72 (93%) | 23, 22, 22 | 67/72 (93%) | 71/72 (99%) | 72/72 (100%) | 22/24 |
| B: 3 ví dụ dễ | 63/72 (88%) | 21, 21, 21 | 66/72 (92%) | 69/72 (96%) | 72/72 (100%) | 20/24 |
| C: 5 ví dụ đa dạng | 64/72 (89%) | 21, 20, 23 | 67/72 (93%) | 68/72 (94%) | 72/72 (100%) | 19/24 |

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

## Trả lời hỏng định dạng

Không có.
