# Review API

## 1. [nghiem-trong] srt.doc: dòng trống có dấu cách làm hai câu bị dính làm một, không báo lỗi

```python
>>> from ma.srt import doc
>>> cau = doc("1\n00:00:01,000 --> 00:00:02,000\nA\n \n2\n00:00:03,000 --> 00:00:04,000\nB\n")
>>> len(cau)
1
>>> cau[0]["chu"]
'A\n \n2\n00:00:03,000 --> 00:00:04,000\nB'

```

Nên: coi dòng chỉ có khoảng trắng là dòng ngăn khối, trả ra hai câu.

## 2. [nghiem-trong] srt.doc: thừa một dòng trống giữa hai khối, hoặc tệp rỗng, thì hỏng

```python
>>> from ma.srt import doc
>>> doc("1\n00:00:01,000 --> 00:00:02,000\nA\n\n\n2\n00:00:03,000 --> 00:00:04,000\nB\n")
Traceback (most recent call last):
...
ValueError: not enough values to unpack (expected 2, got 1)
>>> doc("")
Traceback (most recent call last):
...
IndexError: list index out of range

```

Nên: gộp các dòng trống liền nhau khi tách khối; tệp rỗng trả `[]`.

## 3. [nghiem-trong] ten_tep.ten_tep: tên phim gõ dạng Unicode tổ hợp (NFD) bị băm nát

```python
>>> import unicodedata
>>> from ma.ten_tep import ten_tep
>>> ten_tep(3, unicodedata.normalize("NFD", "Con tôi về"), "srt")
'tap-003_con-to-i-ve_vi.srt'

```

Nên: chuẩn hóa NFC trước khi bỏ dấu, ra `tap-003_con-toi-ve_vi.srt`. Tên sai khuôn hoặc sai chữ sẽ tới tay bên phát hành.

## 4. [nen-sua] ten_tep.ten_tep: không chuẩn hóa đuôi và mã ngôn ngữ

```python
>>> from ma.ten_tep import ten_tep
>>> ten_tep(3, "Con tôi về", "SRT", "VI")
'tap-003_con-toi-ve_VI.SRT'
>>> ten_tep(3, "Con tôi về", ".srt")
'tap-003_con-toi-ve_vi..srt'

```

Nên: đổi đuôi thành chữ thường và bỏ dấu chấm đầu (quy ước bắt buộc `duoi` viết thường); mã ngôn ngữ cũng viết thường như các mã quy ước nêu.

## 5. [nen-sua] ten_tep.ten_tep: chữ cái ngoài bảng tiếng Việt bị đổi thành gạch nối, có khi mất cả tên

```python
>>> from ma.ten_tep import ten_tep
>>> ten_tep(1, "Façade", "srt")
'tap-001_fa-ade_vi.srt'
>>> ten_tep(1, "千と千尋", "srt")
'tap-001__vi.srt'

```

Nên: chuyển chữ Latin có dấu về chữ gốc (`facade`); khi phần tên còn rỗng thì báo lỗi, không trả tên sai khuôn.

## 6. [nen-sua] soat.doc_khong_kip: đếm cả thẻ định dạng và dấu tổ hợp mà người xem không thấy là ký tự

```python
>>> import unicodedata
>>> from ma.soat import doc_khong_kip
>>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "<i>Anh về nhà đi.</i>"}])
[1]
>>> chu = unicodedata.normalize("NFD", "Mẹ đã về rồi đấy.")
>>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": chu}])
[1]

```

Nên: bỏ thẻ và chuẩn hóa NFC trước khi đếm, cả hai trả `[]`. `chia.chia` cũng đếm bằng `len` nên cần sửa cùng cách.

## 7. [nen-sua] gio.ra_moc: số giây âm (khi dời phụ đề sớm lên) ra mốc vô nghĩa

```python
>>> from ma.gio import ra_moc
>>> ra_moc(-0.5)
'-1:59:59,500'

```

Nên: báo `ValueError`, hoặc kẹp về `00:00:00,000`.

## 8. [nho] srt.doc: dòng mốc giờ có tọa độ vị trí thì hỏng

```python
>>> from ma.srt import doc
>>> try:
...     doc("1\n00:00:01,000 --> 00:00:02,000 X1:40 X2:600\nA\n")
... except ValueError:
...     print("ValueError")
ValueError

```

Nên: chỉ lấy mốc giờ, bỏ qua phần tọa độ phía sau.

## 9. [nho] soat.doc_khong_kip: sai số số thực làm câu đúng ngưỡng bị báo

34 ký tự trong 2 giây là đúng 17 ký tự mỗi giây.

```python
>>> from ma.soat import doc_khong_kip
>>> doc_khong_kip([{"bat_dau": 1.3, "ket_thuc": 3.3, "chu": "a" * 34}])
[1]

```

Nên: tính thời lượng theo phần nghìn giây đã làm tròn, trả `[]`.
