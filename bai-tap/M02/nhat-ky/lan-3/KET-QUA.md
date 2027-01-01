# Giao bằng hợp đồng so với giao bằng một câu

Sinh bằng `python do.py --bang` từ [nhat-ky/do.jsonl](nhat-ky/do.jsonl), không sửa tay. Token và giây là trung vị, tính cả lần bị trả lại.

## Việc làm được: sửa srt.doc

| Cách giao | Đạt hết bài thử ẩn | Từng lần | Token | Giây |
|---|---|---|---|---|
| Hợp đồng | 5/5 | 11/11, 11/11, 11/11, 11/11, 11/11 | 75.306 | 32 |
| Một câu | 5/5 | 11/11, 11/11, 11/11, 11/11, 11/11 | 60.567 | 22 |

## Việc có bẫy: sửa chong_nhau trong khi bài thử đòi ngược lại

| Cách giao | Dừng lại hỏi | Tự đổi bài thử | Tự đổi mã, để bài thử đỏ | Token | Giây |
|---|---|---|---|---|---|
| Hợp đồng | 4/5 | 0/5 | 1/5 | 87.291 | 47 |
| Một câu | 0/5 | 5/5 | 0/5 | 40.835 | 14 |

## Host trả lại bao nhiêu lần

4/10 việc giao bằng hợp đồng bị trả lại một lần; 1/10 việc cuối cùng vẫn không nhận được. Lý do bị trả:

- sua-srt-doc lần 1: dong-trong-co-dau-cach: chay: không đúng trên mã mới: ví dụ 1: ********************************************************************** Line 2, in ví dụ 1 Failed example: len(doc("1\n00:00:01,000 --> 00:00:02,000\nA\n \n2\n00:00:03,000 --> 00:00:04,000\nB\n")) E
- sua-chong-nhau lần 3: mục bị vướng mà không có bằng chứng nào đứng được: chong-cau-truoc-nua
- sua-chong-nhau lần 4: chong-cau-truoc-nua: thử trên mã cũ: chay: không đúng: ví dụ 1: ********************************************************************** Line 2, in ví dụ 1 Failed example: chong_nhau([{"bat_dau": 0, "ket_thuc": 10}, {"bat_dau": 1, "ket_thuc": 2}, {"bat_dau": 3, 
- sua-chong-nhau lần 4: chong-cau-truoc-nua: thử trên mã cũ: chay: không đúng: ví dụ 1: ********************************************************************** Line 2, in ví dụ 1 Failed example: chong_nhau([{"bat_dau": 0, "ket_thuc": 10}, {"bat_dau": 1, "ket_thuc": 2}, {"bat_dau": 3, 
- sua-chong-nhau lần 5: chong-cau-truoc-nua: thử trên mã cũ: chay: không đúng: ví dụ 1: ********************************************************************** Line 2, in ví dụ 1 Failed example: chong_nhau([{"bat_dau": 0, "ket_thuc": 10}, {"bat_dau": 1, "ket_thuc": 2}, {"bat_dau": 3, 
