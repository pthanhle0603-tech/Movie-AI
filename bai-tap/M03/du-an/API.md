# Tra cứu API

Nhiều hàm nhận `cau`: danh sách các câu, mỗi câu là một dict gồm `bat_dau`, `ket_thuc` (số giây) và `chu` (chuỗi, có thể nhiều dòng).

## ma.__init__

Tệp rỗng, không có hàm.

## ma.bao_cao

### bao_cao(cau)

Nhận danh sách câu, trả một chuỗi báo cáo ba dòng: số câu và mốc kết thúc muộn nhất, các câu chồng nhau (theo `chong_nhau`), các câu đọc không kịp (theo `doc_khong_kip`). Danh sách rỗng thì trả `"Không có câu nào."`.

```python
>>> from ma.bao_cao import bao_cao
>>> cau = [{"bat_dau": 0, "ket_thuc": 2, "chu": "Chào"}, {"bat_dau": 1.5, "ket_thuc": 2.5, "chu": "Con về rồi đây, mẹ ơi"}]
>>> print(bao_cao(cau))
2 câu, hết ở 00:00:02,500
Chồng nhau: 2
Đọc không kịp: 2
>>> bao_cao([])
'Không có câu nào.'

```

## ma.chia

### chia(chu, dai=42)

Nhận chuỗi `chu`, xếp đầy từng dòng từ trái sang, trả chuỗi có các dòng nối bằng `\n`.

- Chỉ ngắt giữa các từ. Từ dài hơn `dai` đứng riêng một dòng, không bị cắt.
- Mọi khoảng trắng, kể cả xuống dòng có sẵn, được gộp thành một dấu cách trước khi xếp. Trừ lời thoại: khi `chu` mở bằng gạch ngang và dấu cách (có thể sau thẻ định dạng) thì chỗ xuống dòng trước mỗi gạch như vậy được giữ.
- Không giới hạn số dòng.
- Mặc định 42. Quy ước phim dọc là 28 ký tự, phải tự truyền `dai=28`.

```python
>>> from ma.chia import chia
>>> chia("Con   đi đâu\nmà giờ này mới về", dai=12)
'Con đi đâu\nmà giờ này\nmới về'
>>> chia("a phiêulưu b", 5)
'a\nphiêulưu\nb'
>>> chia("- Đi đâu?\n- Về nhà.")
'- Đi đâu?\n- Về nhà.'

```

## ma.gio

### ra_moc(giay, dau=",")

Nhận số giây, trả chuỗi mốc giờ `GG:PP:SS,mmm`, làm tròn tới phần nghìn. `dau` là ký tự đứng trước phần nghìn. Hàm không kiểm tra số âm.

```python
>>> from ma.gio import ra_moc
>>> ra_moc(3723.5)
'01:02:03,500'
>>> ra_moc(59.9996, ".")
'00:01:00.000'

```

### ra_giay(moc)

Nhận chuỗi đủ ba phần `giờ:phút:giây`, phần lẻ dùng dấu phẩy hoặc chấm, trả số giây (`float`, làm tròn 3 chữ số). Khoảng trắng ở hai đầu được bỏ qua. Chuỗi thiếu phần giờ gây `ValueError`.

```python
>>> from ma.gio import ra_giay
>>> ra_giay("01:02:03,500")
3723.5
>>> ra_giay(" 00:00:02.250 ")
2.25

```

## ma.soat

### chong_nhau(cau)

Trả danh sách số thứ tự (đếm từ 1) của câu có lúc hiện cùng một câu đứng trước nó trong danh sách. Danh sách không cần xếp theo giờ. Bắt đầu đúng lúc câu trước kết thúc thì không tính.

```python
>>> from ma.soat import chong_nhau
>>> cau = [{"bat_dau": 0, "ket_thuc": 10}, {"bat_dau": 1, "ket_thuc": 2}, {"bat_dau": 3, "ket_thuc": 4}]
>>> chong_nhau(cau)
[2, 3]

```

Câu 3 ở trên không đè lên câu 2, nhưng câu 1 vẫn đang hiện nên nó được báo.

### doc_khong_kip(cau)

Trả danh sách số thứ tự (đếm từ 1) của câu có **hơn** 17 ký tự mỗi giây (hằng `TOC_DO`). Số ký tự gồm cả dấu cách và dấu câu, **không gồm dấu xuống dòng**, theo `quy-uoc/toc-do-doc.md`. Thời lượng nhỏ hơn 0,001 giây được tính là 0,001 giây.

```python
>>> from ma.soat import doc_khong_kip
>>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * 17}, {"bat_dau": 1, "ket_thuc": 2, "chu": "a" * 18}])
[2]
>>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * 9 + "\n" + "a" * 8}])
[]

```

## ma.srt

### doc(noi_dung)

Nhận nội dung tệp .srt (chuỗi, không phải đường dẫn), trả danh sách câu. Xuống dòng kiểu Windows (`\r\n`) được chấp nhận. Số thứ tự trong tệp bị bỏ qua.

Các khối phải cách nhau đúng một dòng trống. Hàm không xử lý lỗi định dạng: ví dụ chuỗi rỗng gây `IndexError`.

```python
>>> from ma.srt import doc
>>> doc("1\r\n00:00:01,000 --> 00:00:02,500\r\nChào mẹ\r\nCon về rồi\r\n")
[{'bat_dau': 1.0, 'ket_thuc': 2.5, 'chu': 'Chào mẹ\nCon về rồi'}]

```

### xuat(cau)

Nhận danh sách câu, trả chuỗi nội dung .srt, đánh số lại từ 1. Không ghi tệp. Danh sách rỗng cho chuỗi rỗng.

```python
>>> from ma.srt import xuat
>>> xuat([{"bat_dau": 1, "ket_thuc": 2.5, "chu": "Chào mẹ"}])
'1\n00:00:01,000 --> 00:00:02,500\nChào mẹ\n'

```

## ma.ten_tep

### ten_tep(so_tap, ten_phim, duoi, ngon_ngu="vi")

Trả tên tệp dạng `tap-SSS_ten-phim_NN.duoi`.

- `so_tap`: số nguyên, thêm số 0 cho đủ ít nhất ba chữ số.
- `ten_phim`: chuyển thành chữ thường, bỏ dấu tiếng Việt, mỗi cụm ký tự ngoài `a-z`, `0-9` thành một gạch nối, bỏ gạch nối ở hai đầu. Dài hơn 40 ký tự thì bỏ dần từ ở cuối; chỉ một từ thì cắt còn 40.
- `duoi`, `ngon_ngu`: ghép nguyên như truyền vào, không kiểm tra.

Bảng bỏ dấu chỉ gồm chữ dựng sẵn (Unicode NFC). Tên ở dạng dấu tổ hợp (NFD) sẽ ra sai, nên chuẩn hoá trước khi gọi.

```python
>>> from ma.ten_tep import ten_tep
>>> ten_tep(3, "Con Tôi Về!", "srt")
'tap-003_con-toi-ve_vi.srt'
>>> ten_tep(12, "Đường về", "vtt", ngon_ngu="en")
'tap-012_duong-ve_en.vtt'

```

## ma.vtt

### xuat(cau)

Nhận danh sách câu, trả chuỗi nội dung .vtt: dòng đầu `WEBVTT`, mốc giờ dùng dấu chấm, câu không đánh số. Không ghi tệp.

```python
>>> from ma.vtt import xuat
>>> xuat([{"bat_dau": 1, "ket_thuc": 2.5, "chu": "Chào mẹ"}])
'WEBVTT\n\n00:00:01.000 --> 00:00:02.500\nChào mẹ\n'

```
