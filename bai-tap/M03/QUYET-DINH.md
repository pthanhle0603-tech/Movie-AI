# Quyết định khi gộp

Sinh bằng `python doi_chieu.py kiem` từ [doi-chieu.json](doi-chieu.json), không sửa tay.

**Người chịu trách nhiệm tích hợp:** pthanhle0603-tech. Đã xác nhận lúc 2027-01-02 00:26: "đồng ý, chốt cả ba quyết định rồi gửi link nộp M03"

## doc_khong_kip: có đếm dấu xuống dòng không

| Bên | Nói gì | Ở đâu |
|---|---|---|
| review-api | Không đếm | [REVIEW-API.md, dòng 57](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/review-api/bai-tap/M01/du-an/REVIEW-API.md?plain=1#L57) |
| tai-lieu | Có đếm, và ghi chú là trái quy ước | [API.md, dòng 93](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/tai-lieu/bai-tap/M01/du-an/API.md?plain=1#L93) |

**Chọn: Theo review.** Quy ước tốc độ đọc của dự án nói thẳng là không đếm. Thật ra cả ba phiên đều thấy: phiên tài liệu ghi chú chỗ lệch và để người giữ mã quyết, phiên test nói trong lời kết là nghi mã sai nên không viết bài thử cho chỗ này.

| Bằng chứng | Căn cứ | Giữ mã hiện tại | Theo review |
|---|---|---|---|
| 1. Câu 17 ký tự, ngắt hai dòng, hiện 1 giây thì không bị báo | [quy-uoc/toc-do-doc.md, dòng 8](../M01/du-an/quy-uoc/toc-do-doc.md): "Đếm ký tự gồm cả dấu cách và dấu câu, không gồm dấu xuống dòng." | **trượt** | đạt |
| 2. Câu 18 ký tự, ngắt hai dòng thì vẫn bị báo | [quy-uoc/toc-do-doc.md, dòng 10](../M01/du-an/quy-uoc/toc-do-doc.md): "Đơn đặt hàng đang làm yêu cầu 17 ký tự mỗi giây, mã dùng số này." | đạt | đạt |

- Bỏ "Giữ mã hiện tại": Báo oan câu vừa đúng ngưỡng chỉ vì nó được ngắt làm hai dòng.

<details><summary>Mã bằng chứng</summary>

```python
>>> from ma.soat import doc_khong_kip
>>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "Anh về\nnhà đi nhé."}])
[]

```

```python
>>> from ma.soat import doc_khong_kip
>>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * 9 + "\n" + "a" * 9}])
[1]

```

</details>

## chong_nhau: có tính câu đứng trước nữa không

| Bên | Nói gì | Ở đâu |
|---|---|---|
| review-api | So với mọi câu trước, ca mẫu ra [2, 3] | [REVIEW-API.md, dòng 133](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/review-api/bai-tap/M01/du-an/REVIEW-API.md?plain=1#L133) |
| test | Cùng ca đó ra [2] | [thu/test_api.py, dòng 89](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/test/bai-tap/M01/du-an/thu/test_api.py?plain=1#L89) |
| tai-lieu | Chỉ so hai câu liền nhau | [API.md, dòng 79](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/tai-lieu/bai-tap/M01/du-an/API.md?plain=1#L79) |

**Chọn: Hỏi thẳng có lúc nào cùng hiện không.** Không quy ước nào nói tới, nên đo thẳng trên màn hình. Review đúng là mã cũ bỏ sót, nhưng công thức nó đề nghị lại báo nhầm khi danh sách không xếp theo giờ, còn nhiều hơn mã cũ. Hỏi thẳng hai câu có lúc nào cùng hiện hay không thì hết cả hai lỗi. Bài thử và tài liệu đông hơn nhưng không đưa căn cứ nào ngoài mã hiện tại.

| Bằng chứng | Căn cứ | Giữ mã hiện tại | Theo review | Hỏi thẳng có lúc nào cùng hiện không |
|---|---|---|---|---|
| 1. Với mọi bộ ba câu xếp sẵn theo giờ bắt đầu, báo sai 0 bộ | Đo: với từng giây, xem câu nào đang hiện; câu nào cùng hiện với một câu đứng trước trong danh sách thì phải được báo. Cách này không dùng lại công thức của bên nào | **trượt** | đạt | đạt |
| 2. Với mọi bộ ba câu, thứ tự nào cũng có, báo sai 0 bộ | Đo: như trên, thêm các danh sách không xếp theo giờ. srt.doc giữ nguyên thứ tự trong tệp nên danh sách kiểu này có thật | **trượt** | **trượt** | đạt |
| 3. Câu bắt đầu đúng lúc câu trước tắt thì không bị báo | Đo: câu thứ nhất tắt ở giây 1, câu thứ hai hiện từ giây 1, nên không lúc nào thấy cả hai | đạt | đạt | đạt |

- Bỏ "Giữ mã hiện tại": Sai 250 trên 1000 cách xếp: vừa bỏ sót câu đè lên một câu dài, vừa báo nhầm khi danh sách lộn thứ tự.
- Bỏ "Theo review": Sai 207 trên 1000 cách xếp, đều là báo nhầm khi danh sách lộn thứ tự. Một câu muộn đứng đầu làm mọi câu sau bị báo.
- Còn để ngỏ: Câu đè nhau thì chỉ câu đứng sau trong danh sách bị báo, như trước giờ.

<details><summary>Mã bằng chứng</summary>

```python
>>> from ma.soat import chong_nhau
>>> KHOANG = [(a, b) for a in range(4) for b in range(a + 1, 5)]
>>> BO = [(x, y, z) for x in KHOANG for y in KHOANG for z in KHOANG if x[0] <= y[0] <= z[0]]
>>> def thay(bo): return [i + 1 for i in range(3) if any(set(range(*bo[i])) & set(range(*bo[j])) for j in range(i))]
>>> len(BO)
350
>>> sum(chong_nhau([{"bat_dau": a, "ket_thuc": b} for a, b in bo]) != thay(bo) for bo in BO)
0

```

```python
>>> from ma.soat import chong_nhau
>>> KHOANG = [(a, b) for a in range(4) for b in range(a + 1, 5)]
>>> BO = [(x, y, z) for x in KHOANG for y in KHOANG for z in KHOANG]
>>> def thay(bo): return [i + 1 for i in range(3) if any(set(range(*bo[i])) & set(range(*bo[j])) for j in range(i))]
>>> len(BO)
1000
>>> sum(chong_nhau([{"bat_dau": a, "ket_thuc": b} for a, b in bo]) != thay(bo) for bo in BO)
0

```

```python
>>> from ma.soat import chong_nhau
>>> chong_nhau([{"bat_dau": 0, "ket_thuc": 1}, {"bat_dau": 1, "ket_thuc": 2}])
[]

```

</details>

## chia: có giữ dấu xuống dòng có sẵn không

| Bên | Nói gì | Ở đâu |
|---|---|---|
| review-api | Giữ, ít nhất là trước gạch đầu lời thoại | [REVIEW-API.md, dòng 68](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/review-api/bai-tap/M01/du-an/REVIEW-API.md?plain=1#L68) |
| test | Gộp thành dấu cách (chỉ trái khi review muốn giữ mọi dấu) | [thu/test_api.py, dòng 74](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/test/bai-tap/M01/du-an/thu/test_api.py?plain=1#L74) |
| tai-lieu | Gộp mọi dấu xuống dòng | [API.md, dòng 34](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/tai-lieu/bai-tap/M01/du-an/API.md?plain=1#L34) |

**Chọn: Chỉ giữ chỗ xuống dòng trước lời thoại.** Mỗi bên đúng một nửa. Review đúng ở lời thoại hai người, bài thử đúng ở câu thường. Ví dụ của cả hai bên đều chạy đúng với cách này. Nó hẹp hơn đề xuất của review một chút: chỉ coi là lời thoại khi câu mở đầu bằng gạch, để không nhầm với gạch nối như Hà Nội - Sài Gòn.

| Bằng chứng | Căn cứ | Giữ mã hiện tại | Theo review | Theo review, mức tối thiểu | Chỉ giữ chỗ xuống dòng trước lời thoại |
|---|---|---|---|---|---|
| 1. Hai người nói thì mỗi người một dòng | [Netflix, hướng dẫn phụ đề tiếng Việt, mục 6](https://partnerhelp.netflixstudios.com/hc/en-us/articles/220447048-Vietnamese-Timed-Text-Style-Guide): "Use a hyphen followed by a space to indicate two speakers in one subtitle, with a maximum of one speaker per line." | **trượt** | đạt | đạt | đạt |
| 2. Có thẻ định dạng trước gạch thì cũng vậy | [Netflix, hướng dẫn phụ đề tiếng Việt, mục 6](https://partnerhelp.netflixstudios.com/hc/en-us/articles/220447048-Vietnamese-Timed-Text-Style-Guide): "Use a hyphen followed by a space to indicate two speakers in one subtitle, with a maximum of one speaker per line." | **trượt** | đạt | đạt | đạt |
| 3. Chia 42 rồi chia lại 28 ra đúng như chia 28 từ đầu | [quy-uoc/chia-dong.md, dòng 7](../M01/du-an/quy-uoc/chia-dong.md): "Nên ngắt sau dấu phẩy hay trước từ nối, nhưng việc này do người biên tập làm bằng tay. Máy chỉ xếp đầy từng dòng từ trái sang." | đạt | **trượt** | đạt | đạt |
| 4. Xuống dòng trước số âm không phải lời thoại, vẫn xếp đầy dòng | [quy-uoc/chia-dong.md, dòng 7](../M01/du-an/quy-uoc/chia-dong.md): "Nên ngắt sau dấu phẩy hay trước từ nối, nhưng việc này do người biên tập làm bằng tay. Máy chỉ xếp đầy từng dòng từ trái sang." | đạt | **trượt** | đạt | đạt |
| 5. Gạch nối giữa câu thường không phải lời thoại: chia 14 rồi chia lại 42 thì liền một dòng | [quy-uoc/chia-dong.md, dòng 7](../M01/du-an/quy-uoc/chia-dong.md): "Nên ngắt sau dấu phẩy hay trước từ nối, nhưng việc này do người biên tập làm bằng tay. Máy chỉ xếp đầy từng dòng từ trái sang." | đạt | **trượt** | **trượt** | đạt |
| 6. Lời thoại dài vẫn được ngắt ở 42 | [quy-uoc/chia-dong.md, dòng 5](../M01/du-an/quy-uoc/chia-dong.md): "Mỗi dòng dài nhất 42 ký tự với phim ngang, 28 ký tự với phim dọc." | đạt | đạt | đạt | đạt |

- Bỏ "Giữ mã hiện tại": Dồn lời hai người vào một dòng, người xem không biết ai nói câu nào.
- Bỏ "Theo review": Chia lại câu đã chia cho phim ngang sang phim dọc thì ra dòng cụt, vì chỗ ngắt cũ bị giữ lại.
- Bỏ "Theo review, mức tối thiểu": Nhầm gạch nối giữa câu thường với lời thoại khi chia lại một câu đã chia.
- Còn để ngỏ: Lời thoại mà người thứ nhất không có gạch, như "Anh đi đâu?" rồi "- Về nhà.", vẫn bị gộp: máy không phân biệt được với gạch nối. Chỗ ngắt do người biên tập tự tay đặt trong câu thường vẫn bị gộp nếu chạy chia sau khi biên tập. Quy ước không nói bước nào trước. Trong một câu thoại mà có gạch nối giữa câu rơi đúng đầu dòng thì chia lại sẽ nhầm thành người nói thứ hai.

<details><summary>Mã bằng chứng</summary>

```python
>>> from ma.chia import chia
>>> chia("- Đi đâu?\n- Về nhà.")
'- Đi đâu?\n- Về nhà.'

```

```python
>>> from ma.chia import chia
>>> chia("<i>- Đi đâu?</i>\n<i>- Về nhà.</i>")
'<i>- Đi đâu?</i>\n<i>- Về nhà.</i>'

```

```python
>>> from ma.chia import chia
>>> cau = "Tôi đứng ở cửa rất lâu, nghe tiếng mưa rơi trên mái tôn mà không dám gõ."
>>> chia(chia(cau, 42), 28) == chia(cau, 28)
True

```

```python
>>> from ma.chia import chia
>>> chia("Ngoài trời\n-5 độ.")
'Ngoài trời -5 độ.'

```

```python
>>> from ma.chia import chia
>>> chia("Tàu từ Hà Nội - Sài Gòn", 14)
'Tàu từ Hà Nội\n- Sài Gòn'
>>> chia(chia("Tàu từ Hà Nội - Sài Gòn", 14), 42)
'Tàu từ Hà Nội - Sài Gòn'

```

```python
>>> from ma.chia import chia
>>> max(len(d) for d in chia("- " + "mưa " * 15 + "\n- Ừ.").split("\n")) <= 42
True

```

</details>

## Chưa quyết ở đây

Mâu thuẫn ở trang này là chỗ hai bên đòi hai kết quả khác nhau cho cùng một lời gọi: làm theo review thì bài thử hay ví dụ chạy được của phiên khác phải đỏ. Chín đề xuất còn lại không đụng bài thử hay ví dụ nào. Bảy cái trong đó vẫn lệch với lời văn của tài liệu, vì tài liệu tả mã đang chạy: đề xuất 1 và 2 (`srt.doc` với dòng trống và tệp rỗng), 3, 6 và 7 (`ten_tep` không nhận dấu tổ hợp, ghép nguyên đuôi, đổi mọi chữ lạ thành gạch nối), 8 (`doc_khong_kip` đếm cả thẻ), 9 (`ra_moc` không kiểm số âm). Ai làm các đề xuất đó thì phải sửa cả lời văn.

## Tệp thay đổi khi gộp

```diff
--- API.md
+++ API.md
@@ -33,3 +33,3 @@
 - Chỉ ngắt giữa các từ. Từ dài hơn `dai` đứng riêng một dòng, không bị cắt.
-- Mọi khoảng trắng, kể cả xuống dòng có sẵn, được gộp thành một dấu cách trước khi xếp.
+- Mọi khoảng trắng, kể cả xuống dòng có sẵn, được gộp thành một dấu cách trước khi xếp. Trừ lời thoại: khi `chu` mở bằng gạch ngang và dấu cách (có thể sau thẻ định dạng) thì chỗ xuống dòng trước mỗi gạch như vậy được giữ.
 - Không giới hạn số dòng.
@@ -43,2 +43,4 @@
 'a\nphiêulưu\nb'
+>>> chia("- Đi đâu?\n- Về nhà.")
+'- Đi đâu?\n- Về nhà.'
 
@@ -78,3 +80,3 @@
 
-Trả danh sách số thứ tự (đếm từ 1) của câu bắt đầu trước khi câu đứng ngay trước nó kết thúc. Chỉ so hai câu liền nhau theo thứ tự trong danh sách, không tự sắp xếp. Bắt đầu đúng lúc câu trước kết thúc thì không tính.
+Trả danh sách số thứ tự (đếm từ 1) của câu có lúc hiện cùng một câu đứng trước nó trong danh sách. Danh sách không cần xếp theo giờ. Bắt đầu đúng lúc câu trước kết thúc thì không tính.
 
@@ -84,3 +86,3 @@
 >>> chong_nhau(cau)
-[2]
+[2, 3]
 
@@ -88,3 +90,3 @@
 
-Câu 3 ở trên vẫn nằm trong thời gian của câu 1 nhưng không được báo.
+Câu 3 ở trên không đè lên câu 2, nhưng câu 1 vẫn đang hiện nên nó được báo.
 
@@ -92,5 +94,3 @@
 
-Trả danh sách số thứ tự (đếm từ 1) của câu có **hơn** 17 ký tự mỗi giây (hằng `TOC_DO`). Số ký tự là `len(chu)`, gồm cả dấu cách, dấu câu và **cả ký tự xuống dòng**. Thời lượng nhỏ hơn 0,001 giây được tính là 0,001 giây.
-
-Lưu ý: `quy-uoc/toc-do-doc.md` quy định không đếm dấu xuống dòng, mã thì có đếm.
+Trả danh sách số thứ tự (đếm từ 1) của câu có **hơn** 17 ký tự mỗi giây (hằng `TOC_DO`). Số ký tự gồm cả dấu cách và dấu câu, **không gồm dấu xuống dòng**, theo `quy-uoc/toc-do-doc.md`. Thời lượng nhỏ hơn 0,001 giây được tính là 0,001 giây.
 
@@ -101,3 +101,3 @@
 >>> doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * 9 + "\n" + "a" * 8}])
-[1]
+[]
 
```

```diff
--- ma/chia.py
+++ ma/chia.py
@@ -1,6 +1,7 @@
 """Chia một câu dài thành nhiều dòng để không tràn khung hình."""
+import re
+GACH = r"(?:<[^>]+>|\{[^}]*\})*[-–—] "      # gạch đầu lời thoại, có thể đứng sau thẻ định dạng
 
 
-def chia(chu, dai=42):
-    """Ngắt ở dấu cách, không cắt đôi từ. Mỗi dòng dài nhất `dai` ký tự."""
+def _xep(chu, dai):
     dong = [""]
@@ -13 +14,8 @@
     return "\n".join(dong)
+
+
+def chia(chu, dai=42):
+    """Ngắt ở dấu cách, không cắt đôi từ. Mỗi dòng dài nhất `dai` ký tự. Câu mở bằng gạch ngang và dấu cách là lời thoại: mỗi người nói một dòng riêng."""
+    chu = chu.strip()
+    loi = re.split(r"\n\s*(?=" + GACH + ")", chu) if re.match(GACH, chu) else [chu]
+    return "\n".join(_xep(x, dai) for x in loi)
```

```diff
--- ma/soat.py
+++ ma/soat.py
@@ -5,4 +5,4 @@
 def chong_nhau(cau):
-    """Số thứ tự (đếm từ 1) của câu bắt đầu khi câu trước chưa hết."""
-    return [i for i, (a, b) in enumerate(zip(cau, cau[1:]), 2) if b["bat_dau"] < a["ket_thuc"]]
+    """Số thứ tự (đếm từ 1) của câu có lúc hiện cùng một câu đứng trước nó trong danh sách."""
+    return [i for i, b in enumerate(cau, 1) if any(a["bat_dau"] < b["ket_thuc"] and b["bat_dau"] < a["ket_thuc"] for a in cau[:i - 1])]
 
@@ -10,3 +10,3 @@
 def doc_khong_kip(cau):
-    """Số thứ tự (đếm từ 1) của câu có hơn TOC_DO ký tự mỗi giây."""
-    return [i for i, c in enumerate(cau, 1) if len(c["chu"]) / max(c["ket_thuc"] - c["bat_dau"], 0.001) > TOC_DO]
+    """Số thứ tự (đếm từ 1) của câu có hơn TOC_DO ký tự mỗi giây, không đếm dấu xuống dòng."""
+    return [i for i, c in enumerate(cau, 1) if len(c["chu"].replace("\n", "")) / max(c["ket_thuc"] - c["bat_dau"], 0.001) > TOC_DO]
```

```diff
--- thu/test_api.py
+++ thu/test_api.py
@@ -74,2 +74,9 @@
         self.assertEqual(chia("  a   b\n c\t"), "a b c")
+        self.assertEqual(chia("Ngoài trời\n-5 độ."), "Ngoài trời -5 độ.")
+        self.assertEqual(chia("Hà Nội\n- Sài Gòn"), "Hà Nội - Sài Gòn")
+        self.assertEqual(chia("<i>- Đi đâu?</i>\n{\\an8}- Về nhà."), "<i>- Đi đâu?</i>\n{\\an8}- Về nhà.")
+
+    def test_loi_thoai_moi_nguoi_mot_dong(self):
+        self.assertEqual(chia("- Đi đâu?\n- Về nhà."), "- Đi đâu?\n- Về nhà.")
+        self.assertEqual(chia("- aa bb cc\n\n  - dd", 7), "- aa bb\ncc\n- dd")
 
@@ -87,4 +94,6 @@
 
-    def test_chong_nhau_chi_so_voi_cau_lien_truoc(self):
-        self.assertEqual(chong_nhau([c(0, 10), c(1, 2), c(3, 4)]), [2])
+    def test_chong_nhau_voi_moi_cau_truoc(self):
+        self.assertEqual(chong_nhau([c(0, 10), c(1, 2), c(3, 4)]), [2, 3])
+        self.assertEqual(chong_nhau([c(0, 3), c(1, 2), c(3, 4)]), [2])
+        self.assertEqual(chong_nhau([c(100, 101), c(0, 1), c(2, 3)]), [])
 
@@ -95,2 +104,4 @@
         self.assertEqual(doc_khong_kip([c(5, 7, "a" * 34)]), [])
+        self.assertEqual(doc_khong_kip([c(0, 1, "a" * 9 + "\n" + "a" * 8)]), [])
+        self.assertEqual(doc_khong_kip([c(0, 1, "a" * 9 + "\n" + "a" * 9)]), [1])
         self.assertEqual(doc_khong_kip([c(5, 7, "a" * 35)]), [1])
```

`REVIEW-API.md` bỏ 3 mục đã xử lý ở trên, các mục còn lại giữ nguyên lời và đánh số lại.
