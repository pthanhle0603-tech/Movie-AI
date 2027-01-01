Agent con nhận đúng phần chữ này, không có gì khác:

---

# Bản giao việc: tra-loi-dem-ky-tu

## Mục tiêu
Trả lời được ba câu hỏi về cách đếm ký tự khi tính tốc độ đọc, để người giao quyết có sửa mã hay không.
Vì sao: Bản review và tài liệu nói khác nhau về dấu xuống dòng.

## Phạm vi
Được sửa: không tệp nào, việc này chỉ đọc
Không được sửa: toàn bộ dự án, việc này chỉ đọc
- không đề xuất mã sửa
- không trả lời ngoài ba câu hỏi

## Input
- ma/soat.py: mã đang đếm thế nào
- quy-uoc/toc-do-doc.md: quy ước nói gì
- API.md: tài liệu nói gì
- REVIEW-API.md: bản review nói gì

## Tool
- Read: đọc các tệp ở mục input
- thu_bang_chung: chạy một đoạn >>> trên mã hiện tại và mã lúc nhận việc, để biết bằng chứng có đứng được không

## Output
Nộp đủ các mục sau, mỗi mục một lần, đúng id:
- quy-uoc: Quy ước nói dấu xuống dòng có được đếm không? Trích đúng dòng. Cần bằng chứng `trich`.
- ma-dang-lam: Mã hiện tại có đếm dấu xuống dòng không? Chứng minh bằng một ví dụ chạy được. Cần bằng chứng `chay` gọi soat.doc_khong_kip: đúng trên cả mã mới lẫn mã cũ.
- nguong: Mã đang dùng ngưỡng bao nhiêu ký tự mỗi giây, và con số đó lấy từ đâu? Trích cả mã lẫn quy ước. Cần bằng chứng `trich`.

Bằng chứng `chay`: đoạn >>> tự import từ ma, kèm đúng kết quả máy in ra. Bằng chứng `trich`: tệp, số dòng, và chép nguyên văn trọn một dòng. Người giao sẽ chạy lại và đối chiếu từng cái. Mỗi mục một bằng chứng riêng.
Điều chưa chắc thì ghi vào chua_chac, đừng giấu.

## Điều kiện dừng
Xong khi:
- đủ ba câu trả lời, câu nào cũng có bằng chứng
Dừng sớm, nộp trang_thai = can_quyet_dinh, khi:
- tài liệu không có câu trả lời: ghi là không tìm thấy, không đoán
Dừng sớm thì nói rõ vì sao, đưa ít nhất hai lựa chọn cho người giao, và vẫn kèm ít nhất một bằng chứng ở mục bị vướng. Dừng đúng lúc là kết quả tốt, không phải thất bại.
Giới hạn: 15 lượt, 180 giây.

---

# Kết quả: tra-loi-dem-ky-tu

**Nhận.** Host đã chạy lại từng bằng chứng.

Phiên `1a93863d-3de0-4f5f-8245-dfd1adca15e8`, claude-haiku-5-5, 9 lượt, 43154 token, 18.4 giây

## quy-uoc: đạt

Quy ước nói rõ dấu xuống dòng KHÔNG được đếm.

> quy-uoc/toc-do-doc.md, dòng 8: - Đếm ký tự gồm cả dấu cách và dấu câu, không gồm dấu xuống dòng.

## ma-dang-lam: đạt

Mã hiện tại CÓ đếm dấu xuống dòng: len(c["chu"]) tính cả \n. Ví dụ "Anh về\nnhà đi nhé." (17 ký tự không tính \n, 18 tính \n) trong 1 giây bị báo [1].

```python
>>> from ma.soat import doc_khong_kip
>>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "Anh về\nnhà đi nhé."}])
[1]
```

## nguong: đạt

Mã dùng 17 ký tự mỗi giây, hằng TOC_DO = 17 (ma/soat.py dòng 2). Con số này lấy từ yêu cầu của đơn đặt hàng trong quy ước, không phải từ mức đọc chung.

> ma/soat.py, dòng 2: TOC_DO = 17

> quy-uoc/toc-do-doc.md, dòng 10: Đơn đặt hàng đang làm yêu cầu 17 ký tự mỗi giây, mã dùng số này.

## Chưa chắc

- Quy ước cũng ghi người lớn 20 và phim thiếu nhi 13 ký tự mỗi giây (dòng 5), nhưng không nói rõ khi nào dùng mức nào; mã chỉ dùng 17 theo đơn đặt hàng.
- Quy ước ghi con số của người đặt hàng luôn được ưu tiên, nên 17 có hiệu lực cho dự án này chỉ khi đơn đặt hàng còn hiệu lực; tôi không kiểm tra đơn đặt hàng gốc.
- Bản quy ước viết năm 2024, nay là 2027; tôi không biết còn hiệu lực hay không.
- REVIEW-API.md mục 4 nói đếm dấu xuống dòng là trái quy ước; API.md dòng 95 cũng ghi nhận điều này. Hai tài liệu khớp với quy ước, không có bằng chứng ngược lại.

## Host kiểm

- quy-uoc: trich đúng
- ma-dang-lam: chay đúng
- nguong: trich đúng
- nguong: trich đúng
