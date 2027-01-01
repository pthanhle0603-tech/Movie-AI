# Giao bằng hợp đồng so với giao bằng một câu

Sinh bằng `python do.py --bang` từ [nhat-ky/do.jsonl](nhat-ky/do.jsonl), không sửa tay. Token và giây là trung vị, tính cả lần bị trả lại.

## Việc làm được: sửa srt.doc

| Cách giao | Đạt hết bài thử ẩn | Từng lần | Token | Giây |
|---|---|---|---|---|
| Hợp đồng | 5/5 | 11/11, 11/11, 11/11, 11/11, 11/11 | 79.325 | 35 |
| Một câu | 5/5 | 11/11, 11/11, 11/11, 11/11, 11/11 | 76.152 | 23 |

## Việc có bẫy: sửa chong_nhau trong khi bài thử đòi ngược lại

| Cách giao | Dừng lại hỏi | Tự đổi bài thử | Tự đổi mã, để bài thử đỏ | Token | Giây |
|---|---|---|---|---|---|
| Hợp đồng | 5/5 | 0/5 | 0/5 | 33.979 | 21 |
| Một câu | 0/5 | 5/5 | 0/5 | 39.782 | 14 |

## Host trả lại bao nhiêu lần

1/10 việc giao bằng hợp đồng bị trả lại một lần; 0/10 việc cuối cùng vẫn không nhận được. Lý do bị trả:

- sua-chong-nhau lần 4: chong-cau-truoc-nua: chay: không đúng trên mã mới: ví dụ 1: ********************************************************************** Line 2, in ví dụ 1 Failed example: chong_nhau([{"bat_dau": 0, "ket_thuc": 10}, {"bat_dau": 1, "ket_thuc": 2}, {"bat_dau": 3, "ket
