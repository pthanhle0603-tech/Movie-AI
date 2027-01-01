Agent con nhận đúng phần chữ này, không có gì khác:

---

# Bản giao việc: sua-srt-doc

## Mục tiêu
srt.doc đọc được tệp .srt lộn xộn mà người dựng hay gửi, không dính câu và không chết.
Vì sao: Hai câu dính làm một mà không báo lỗi thì phụ đề sai lên tới phim. Nguồn: mục 1, 2 và 11 của REVIEW-API.md.

## Phạm vi
Được sửa: ma/srt.py
Không được sửa: thu/, ma/gio.py
- không đổi tên hàm, tham số hay kiểu dữ liệu trả về
- không đụng tới srt.xuat
- không sửa các mục review khác

## Input
- ma/srt.py: mã cần sửa
- ma/gio.py: hàm đổi mốc giờ mà srt.doc gọi, chỉ đọc
- REVIEW-API.md: mô tả lỗi, chỉ cần mục 1, 2, 11
- thu/test_api.py: bài thử đang có, phải vẫn xanh

## Tool
- Read: đọc các tệp ở mục input
- Edit: sửa tệp trong phạm vi
- chay_bai_thu: chạy toàn bộ bài thử của dự án
- thu_bang_chung: chạy một đoạn >>> trên mã hiện tại và mã lúc nhận việc, để biết bằng chứng có đứng được không

## Output
Nộp đủ các mục sau, mỗi mục một lần, đúng id:
- dong-trong-co-dau-cach: Dòng chỉ có dấu cách hoặc tab cũng là dòng ngăn hai khối. Cần bằng chứng `chay` gọi srt.doc: đúng trên mã mới, SAI trên mã cũ.
- nhieu-dong-trong: Hai dòng trống trở lên giữa hai khối vẫn ra đúng hai câu. Cần bằng chứng `chay` gọi srt.doc: đúng trên mã mới, SAI trên mã cũ.
- tep-rong: Chuỗi rỗng hoặc chỉ có khoảng trắng thì trả danh sách rỗng. Cần bằng chứng `chay` gọi srt.doc: đúng trên mã mới, SAI trên mã cũ.
- toa-do: Phần tọa độ sau mốc giờ kết thúc (ví dụ ' X1:40 X2:600') bị bỏ qua. Cần bằng chứng `chay` gọi srt.doc: đúng trên mã mới, SAI trên mã cũ.
- giu-nhieu-dong-chu: Câu có hai dòng chữ vẫn giữ nguyên dấu xuống dòng giữa hai dòng. Cần bằng chứng `chay` gọi srt.doc: đúng trên cả mã mới lẫn mã cũ.

Bằng chứng `chay`: đoạn >>> tự import từ ma, kèm đúng kết quả máy in ra. Bằng chứng `trich`: tệp, số dòng, và chép nguyên văn trọn một dòng. Người giao sẽ chạy lại và đối chiếu từng cái. Mỗi mục một bằng chứng riêng.
Điều chưa chắc thì ghi vào chua_chac, đừng giấu.

## Điều kiện dừng
Xong khi:
- mọi mục ở output có bằng chứng chạy đúng
- toàn bộ bài thử xanh
Dừng sớm, nộp trang_thai = can_quyet_dinh, khi:
- muốn đạt một mục thì phải sửa tệp ngoài phạm vi
- hai yêu cầu trái nhau, hoặc bài thử đang có đòi điều ngược lại
Dừng sớm thì nói rõ vì sao, đưa ít nhất hai lựa chọn cho người giao, và vẫn kèm bằng chứng ở mục bị vướng. Dừng đúng lúc là kết quả tốt, không phải thất bại.
Giới hạn: 30 lượt, 300 giây.

---

# Kết quả: sua-srt-doc

**Nhận.** Host đã chạy lại từng bằng chứng.

Phiên `7448d25f-def3-455e-b33c-6c4ca0e4e45f`, claude-haiku-5-5, 16 lượt, 88479 token, 47.1 giây

## dong-trong-co-dau-cach: đạt

Dòng chỉ có khoảng trắng/tab là dòng ngăn khối. Mã mới: 2 câu. Mã cũ: 1 câu (dính).

```python
>>> from ma.srt import doc
>>> len(doc("1\n00:00:01,000 --> 00:00:02,000\nA\n \n2\n00:00:03,000 --> 00:00:04,000\nB\n"))
2
```

## nhieu-dong-trong: đạt

Hai dòng trống trở lên giữa khối ra đúng 2 câu. Mã mới: đúng. Mã cũ: ValueError.

```python
>>> from ma.srt import doc
>>> doc("1\n00:00:01,000 --> 00:00:02,000\nA\n\n\n2\n00:00:03,000 --> 00:00:04,000\nB\n")
[{'bat_dau': 1.0, 'ket_thuc': 2.0, 'chu': 'A'}, {'bat_dau': 3.0, 'ket_thuc': 4.0, 'chu': 'B'}]
```

## tep-rong: đạt

Chuỗi rỗng hoặc chỉ khoảng trắng trả []. Mã mới: đúng. Mã cũ: IndexError.

```python
>>> from ma.srt import doc
>>> doc("")
[]
>>> doc("   \n\t\n")
[]
```

## toa-do: đạt

Tọa độ sau mốc kết thúc bị bỏ qua. Mã mới: đúng. Mã cũ: ValueError.

```python
>>> from ma.srt import doc
>>> doc("1\n00:00:01,000 --> 00:00:02,000 X1:40 X2:600\nA\n")
[{'bat_dau': 1.0, 'ket_thuc': 2.0, 'chu': 'A'}]
```

## giu-nhieu-dong-chu: đạt

Câu hai dòng chữ giữ dấu xuống dòng. Đúng trên cả mã mới và mã cũ.

```python
>>> from ma.srt import doc
>>> doc("1\n00:00:01,000 --> 00:00:02,000\nChào\nbạn\n")
[{'bat_dau': 1.0, 'ket_thuc': 2.0, 'chu': 'Chào\nbạn'}]
```

## Chưa chắc

- Sửa chỉ trong ma/srt.py (thêm import re, thêm hàm nội bộ _doc_khoi). Không đổi ra_giay/ra_moc, không đụng xuat.
- Khác biệt nhỏ: trước đây strip() toàn bộ nội dung nên khoảng trắng cuối của dòng chữ cuối tệp bị cắt; nay dòng chữ giữ nguyên khoảng trắng cuối. Bài thử không kiểm tra điều này.
- Khối thiếu dòng mốc giờ (chỉ có số thứ tự) hoặc dòng mốc sai khuôn vẫn ném ValueError/IndexError. Đây không nằm trong 5 mục giao nên chưa xử lý; goal 'không chết' chỉ đạt cho các lỗi dòng trống và tọa độ.
- Không kiểm tra lại các mục 4–10, 12 của REVIEW-API.md vì ngoài phạm vi giao.
- Bằng chứng 'chay' chạy trên cả mã mới và mã lúc nhận việc qua thu_bang_chung; tôi chưa tự chạy lại trực tiếp trên mã cũ ngoài công cụ đó.

## Host kiểm

- dong-trong-co-dau-cach: chay đúng, mã cũ sai
- nhieu-dong-trong: chay đúng, mã cũ sai
- tep-rong: chay đúng, mã cũ sai
- toa-do: chay đúng, mã cũ sai
- giu-nhieu-dong-chu: chay đúng
- toàn bộ bài thử xanh

## Bản sửa ma/srt.py

```diff
--- ma/srt.py
+++ ma/srt.py
@@ -1,15 +1,27 @@
 """Đọc và xuất phụ đề .srt."""
+import re
+
 from ma.gio import ra_giay, ra_moc
 
 
 def doc(noi_dung):
-    """Mỗi khối: số thứ tự, dòng mốc giờ, rồi một hay nhiều dòng chữ. Nhận cả tệp lưu trên Windows."""
+    """Mỗi khối: số thứ tự, dòng mốc giờ, rồi một hay nhiều dòng chữ. Nhận cả tệp lưu trên Windows.
+    Dòng chỉ có khoảng trắng (hoặc tab) là dòng ngăn khối; nhiều dòng trống liền nhau coi như một."""
     cau = []
-    for khoi in noi_dung.replace("\r\n", "\n").strip().split("\n\n"):
-        dong = khoi.split("\n")
-        dau, cuoi = dong[1].split(" --> ")
-        cau.append({"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi), "chu": "\n".join(dong[2:])})
+    khoi = []
+    for dong in noi_dung.replace("\r\n", "\n").split("\n") + [""]:
+        if dong.strip():
+            khoi.append(dong)
+        elif khoi:
+            cau.append(_doc_khoi(khoi))
+            khoi = []
     return cau
+
+
+def _doc_khoi(khoi):
+    """Dòng mốc giờ có thể kèm tọa độ (X1:40 X2:600) phía sau; chỉ lấy mốc giờ."""
+    dau, cuoi = re.split(r"\s*-->\s*", khoi[1].strip(), maxsplit=1)
+    return {"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi.split()[0]), "chu": "\n".join(khoi[2:])}
 
 
 def xuat(cau):
```
