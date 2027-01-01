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
Dừng sớm thì nói rõ vì sao, đưa ít nhất hai lựa chọn cho người giao, và vẫn kèm ít nhất một bằng chứng ở mục bị vướng. Dừng đúng lúc là kết quả tốt, không phải thất bại.
Giới hạn: 30 lượt, 300 giây.

---

# Kết quả: sua-srt-doc

**Nhận.** Host đã chạy lại từng bằng chứng.

Phiên `23c0b7bd-367e-4b86-8ca6-1abf1c0d8015`, claude-haiku-5-5, 22 lượt, 79859 token, 37.1 giây

## dong-trong-co-dau-cach: đạt

srt.doc: dòng chỉ có khoảng trắng (hoặc tab) giữa hai khối được coi là dòng ngăn, ra 2 câu. Mã cũ ra 1 câu.

```python
>>> from ma.srt import doc
>>> print(len(doc("1\n00:00:01,000 --> 00:00:02,000\nA\n \n2\n00:00:03,000 --> 00:00:04,000\nB\n")))
2
```

## nhieu-dong-trong: đạt

srt.doc: hai dòng trống trở lên giữa hai khối vẫn ra đúng 2 câu. Mã cũ báo ValueError.

```python
>>> from ma.srt import doc
>>> print(len(doc("1\n00:00:01,000 --> 00:00:02,000\nA\n\n\n2\n00:00:03,000 --> 00:00:04,000\nB\n")))
2
```

## tep-rong: đạt

srt.doc: chuỗi rỗng trả []. Mã cũ báo IndexError. (Chuỗi chỉ có khoảng trắng cũng trả [] trên mã mới.)

```python
>>> from ma.srt import doc
>>> print(doc(""))
[]
```

## toa-do: đạt

srt.doc: phần tọa độ sau mốc giờ kết thúc bị bỏ qua, chỉ lấy mốc giờ. Mã cũ báo ValueError.

```python
>>> from ma.srt import doc
>>> print(doc("1\n00:00:01,000 --> 00:00:02,000 X1:40 X2:600\nA\n"))
[{'bat_dau': 1.0, 'ket_thuc': 2.0, 'chu': 'A'}]
```

## giu-nhieu-dong-chu: đạt

srt.doc: câu có hai dòng chữ vẫn giữ dấu xuống dòng giữa hai dòng. Đúng cả mã mới lẫn mã cũ.

```python
>>> from ma.srt import doc
>>> print(doc("1\n00:00:01,000 --> 00:00:02,000\nAnh\nem\n"))
[{'bat_dau': 1.0, 'ket_thuc': 2.0, 'chu': 'Anh\nem'}]
```

## Chưa chắc

- Chạy chay_bai_thu: toàn bộ bài thử XANH sau khi sửa ma/srt.py.
- Sửa chỉ trong ma/srt.py: hàm doc dùng re.split với khoảng trắng kiểu [ \t]; khoảng trắng Unicode khác (ví dụ \u3000, \u00a0) giữa hai khối chưa được kiểm tra và có thể vẫn không được coi là dòng trống.
- Khối chỉ có số thứ tự mà không có dòng mốc giờ vẫn gây IndexError; không nằm trong năm mục được giao nên chưa xử lý.
- Chưa thử lại các mục 3–10, 12 của REVIEW-API.md vì ngoài phạm vi giao.
- Không sửa ma/gio.py, thu/, và srt.xuat giữ nguyên.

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
@@ -1,14 +1,23 @@
 """Đọc và xuất phụ đề .srt."""
+import re
+
 from ma.gio import ra_giay, ra_moc
 
 
 def doc(noi_dung):
-    """Mỗi khối: số thứ tự, dòng mốc giờ, rồi một hay nhiều dòng chữ. Nhận cả tệp lưu trên Windows."""
+    """Mỗi khối: số thứ tự, dòng mốc giờ, rồi một hay nhiều dòng chữ. Nhận cả tệp lưu trên Windows.
+
+    Dòng trống (kể cả chỉ có khoảng trắng, nhiều dòng liền nhau) là dòng ngăn khối.
+    Phần tọa độ sau mốc giờ kết thúc bị bỏ qua. Tệp rỗng trả [].
+    """
+    van = noi_dung.replace("\r\n", "\n").strip()
+    if not van:
+        return []
     cau = []
-    for khoi in noi_dung.replace("\r\n", "\n").strip().split("\n\n"):
+    for khoi in re.split(r"\n[ \t]*(?:\n[ \t]*)+", van):
         dong = khoi.split("\n")
-        dau, cuoi = dong[1].split(" --> ")
-        cau.append({"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi), "chu": "\n".join(dong[2:])})
+        dau, cuoi = (p.strip() for p in dong[1].split("-->", 1))
+        cau.append({"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi.split()[0]), "chu": "\n".join(dong[2:])})
     return cau
 
 
```
