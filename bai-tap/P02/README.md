# P02: Ví dụ mẫu có làm output ổn định hơn không?

Prompt phân loại báo lỗi của phim 3D ngắn (biến thể của bài mẫu phân loại bug report). Đầu vào là một câu báo lỗi, đầu ra là JSON gồm loại lỗi, mức độ và đoạn trích làm bằng chứng.

**Kết luận: khi prompt đã định nghĩa rõ từng nhãn, thêm ví dụ không giúp gì. Khi bỏ định nghĩa, 5 ví dụ nâng tỷ lệ đúng từ 40% lên 58%, nhưng vẫn kém xa việc viết định nghĩa (93%).** Bản nên dùng là A.

## Xem gì trước

1. [prompt/C-nam-vi-du-da-dang.md](prompt/C-nam-vi-du-da-dang.md): prompt có 5 ví dụ đa dạng, cùng định dạng với output cần nhận.
2. [holdout/holdout.jsonl](holdout/holdout.jsonl): 24 báo lỗi kèm đáp án, không câu nào trùng với ví dụ trong prompt.
3. [so-sanh.md](so-sanh.md): bảng đầy đủ và từng câu sai.

## Bảng so sánh

Model `claude-haiku-5-5`, 24 câu, mỗi bản chạy 3 lượt, mỗi câu một lần gọi riêng.

| Bản | Định nghĩa nhãn | Ví dụ | Đúng hoàn toàn | Cho cùng đáp án cả 3 lượt | Đúng cả 3 lượt |
|---|---|---|---|---|---|
| A | có | 0 | **67/72 (93%)** | 22/24 | 21/24 |
| B | có | 3, đều dễ | 63/72 (88%) | 20/24 | 19/24 |
| C | có | 5, đa dạng | 64/72 (89%) | 19/24 | 19/24 |
| D | không | 0 | 29/72 (40%) | 15/24 | 6/24 |
| E | không | 5, giống C | 42/72 (58%) | 12/24 | 10/24 |

Cả 360 output đều đúng định dạng.

## Đọc bảng này thế nào

- **A, B, C gần như ngang nhau.** Chênh lệch chỉ 3 đến 4 lượt trên 72, chưa đủ để nói ví dụ làm kết quả kém đi. Chỉ nói được là không thấy ví dụ giúp.
- **E hơn D 13 lượt.** Ví dụ thay được một phần định nghĩa. D hay sai mức độ vì không biết `nang`, `vua`, `nhe` phân biệt bằng gì.
- **E đúng nhiều hơn nhưng không ổn định hơn D.** D lặp lại nhiều câu trả lời sai, nên nhìn riêng độ ổn định thì dễ hiểu lầm.

## Cách làm để so sánh công bằng

- Đáp án và ba bản A, B, C được commit trước lần chạy đầu tiên (commit `19bd305`), sau đó không sửa.
- D và E thêm sau khi thấy A, B, C ngang nhau, để thử giả thuyết ví dụ chỉ có ích khi thiếu định nghĩa.
- Chỉ gọi lại khi lệnh bị lỗi, không gọi lại vì trả lời sai.
- Nguyên văn mọi câu trả lời nằm trong [ket-qua/](ket-qua/).

## Còn hạn chế

- Holdout nhỏ: 24 câu, gồm 8 câu dựa trên chuyện thật của hai tập phim (đã viết lại thành lời báo lỗi) và 16 câu viết để thử. Trường `nguon` ghi rõ từng câu.
- Nhiều câu nói sẵn mức độ, như "phải dừng hình mới thấy", nên dễ hơn báo lỗi thật. Đây có thể là lý do bản A đã gần kịch trần.
- Đáp án câu H14 (miệng cử động trễ hơn lời) còn tranh cãi được: đáp án là `chuyen_dong`, mô hình hay chọn `tieng`. Định nghĩa nhãn chưa nói tới trường hợp này.
- Mới thử một model.

## Chạy lại

```
python cham.py          # chấm lại các output đang có, chỉ cần Python 3
python chay.py A 1      # gọi mô hình cho bản A, lượt 1; cần Claude Code đã đăng nhập
```

Prompt, mã, holdout và đáp án được làm với sự trợ giúp của Claude Code.
