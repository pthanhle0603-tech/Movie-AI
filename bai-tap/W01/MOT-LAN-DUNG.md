# Ba lần dừng ở bước giữa

Lần chạy thật, lấy từ `nhat-ky/`, máy dựng lại bằng `python bang.py`.

## Lần 1: mô hình nộp sai, cửa chặn

`nhat-ky/truoc-khi-soat/giu-2/G12.json`. Bước 2 ghi tên tham số kèm cả lời giải thích, nên tên đó không có trong phiếu. Kết quả này sai thật và đi tiếp thì test sẽ gọi một tham số không tồn tại. Phiếu này vốn làm được, nên bảng kết quả vẫn tính đây là một lần quy trình không hoàn thành.

Phiếu: Nhờ thêm hàm tim_cau(cau, tu_khoa): trả về số thứ tự, tính từ 1, của những câu có chứa tu_khoa, không phân biệt chữ hoa chữ thường.

**Bước 1, phan-loai.** Mô hình nộp:

```json
{
 "cach_hieu": [
  {
   "loai": "tinh_nang",
   "ham": "tim_cau",
   "trich": "Nhờ thêm hàm tim_cau(cau, tu_khoa): trả về số thứ tự, tính từ 1, của những câu có chứa tu_khoa, không phân biệt chữ hoa chữ thường."
  }
 ]
}
```

Cửa kiểm: **qua**

**Bước 2, yeu-cau.** Mô hình nộp:

```json
{
 "ham": "tim_cau",
 "tham_so_moi": [
  "cau",
  "tu_khoa"
 ],
 "tham_so": [
  "cau: danh sách câu phụ đề (mỗi câu là dict với bat_dau, ket_thuc, chu)",
  "tu_khoa: chuỗi từ khóa cần tìm"
 ],
 "hanh_vi": [
  {
   "y": "Trả về số thứ tự, tính từ 1, của những câu có chứa tu_khoa",
   "trich": "trả về số thứ tự, tính từ 1, của những câu có chứa tu_khoa, không phân biệt chữ hoa chữ thường."
  }
 ],
 "con_thieu": []
}
```

Cửa kiểm: **tên tham số không có trong phiếu: 'cau: danh sách câu phụ đề (mỗi câu là dict với bat_dau, ket_thuc, chu)'**

Dừng. Chưa gọi: sinh-ca, tinh-lai, chay. Không có sản phẩm, phiếu được trả về cho người.

## Lần 2: hai lần tính không khớp

`nhat-ky/giu-2/G06.json`. Bước 3 đưa ra một kết quả mong đợi, bước 4 tính lại mà không được thấy nó, hai bên ra khác nhau.

Phiếu: Lọc câu trống rồi mà tệp vẫn còn mấy câu chỉ toàn dấu cách.

**Bước 1, phan-loai.** Mô hình nộp:

```json
{
 "cach_hieu": [
  {
   "loai": "loi",
   "ham": "loc_trong",
   "trich": "Lọc câu trống rồi mà tệp vẫn còn mấy câu chỉ toàn dấu cách."
  }
 ]
}
```

Cửa kiểm: **qua**

**Bước 2, doi-chieu.** Mô hình nộp:

```json
{
 "ket_luan": "dung_la_loi",
 "cau_tai_lieu": "`loc_trong(cau)`: bỏ những câu không có chữ, kể cả câu chỉ có dấu cách hay xuống dòng.",
 "tinh_huong": "Danh sách câu có một câu với `chu` chỉ gồm dấu cách (ví dụ \"   \"), gọi `loc_trong` rồi câu đó vẫn còn trong kết quả."
}
```

Cửa kiểm: **qua**

**Bước 3, sinh-ca.** Mô hình nộp:

```json
{
 "ca": [
  {
   "tham_so_json": "{\"cau\": [{\"bat_dau\": 0, \"ket_thuc\": 1, \"chu\": \"a\"}, {\"bat_dau\": 1, \"ket_thuc\": 2, \"chu\": \"   \"}, {\"bat_dau\": 2, \"ket_thuc\": 3, \"chu\": \"b\"}]}",
   "mong_doi_json": "[{\"bat_dau\": 0, \"ket_thuc\": 1, \"chu\": \"a\"}, {\"bat_dau\": 2, \"ket_thuc\": 3, \"chu\": \"b\"}]",
   "nem": ""
  },
  {
   "tham_so_json": "{\"cau\": [{\"bat_dau\": 0, \"ket_thuc\": 1, \"chu\": \"\\\\n\"}, {\"bat_dau\": 1, \"ket_thuc\": 2, \"chu\": \"xin\"}]}",
   "mong_doi_json": "[{\"bat_dau\": 1, \"ket_thuc\": 2, \"chu\": \"xin\"}]",
   "nem": ""
  }
 ]
}
```

Cửa kiểm: **qua**

**Bước 4, tinh-lai.** Mô hình nộp:

```json
{
 "ket_qua": [
  {
   "mong_doi_json": "[{\"bat_dau\": 0, \"ket_thuc\": 1, \"chu\": \"a\"}, {\"bat_dau\": 2, \"ket_thuc\": 3, \"chu\": \"b\"}]",
   "nem": ""
  },
  {
   "mong_doi_json": "[{\"bat_dau\": 0, \"ket_thuc\": 1, \"chu\": \"\\\\n\"}, {\"bat_dau\": 1, \"ket_thuc\": 2, \"chu\": \"xin\"}]",
   "nem": ""
  }
 ]
}
```

Cửa kiểm: **ca 2: hai lần tính ra khác nhau: [{'bat_dau': 1, 'ket_thuc': 2, 'chu': 'xin'}] và [{'bat_dau': 0, 'ket_thuc': 1, 'chu': '\\n'}, {'bat_dau': 1, 'ket_thuc': 2, 'chu': 'xin'}]**

Dừng. Chưa gọi: chay. Không có sản phẩm, phiếu được trả về cho người.

## Lần 3: phiếu không phải là lỗi

`nhat-ky/giu-1/G17.json`. Mô hình đối chiếu đúng: điều người gửi chê chính là điều tài liệu tả. Dừng, không sinh test.

Phiếu: ngat_dong bị lỗi rồi, để 20 ký tự mà có một dòng 27 ký tự. Dòng đó chỉ có đúng một từ là đường dẫn trang web.

**Bước 1, phan-loai.** Mô hình nộp:

```json
{
 "cach_hieu": [
  {
   "loai": "loi",
   "ham": "ngat_dong",
   "trich": "ngat_dong bị lỗi rồi, để 20 ký tự mà có một dòng 27 ký tự. Dòng đó chỉ có đúng một từ là đường dẫn trang web."
  }
 ]
}
```

Cửa kiểm: **qua**

**Bước 2, doi-chieu.** Mô hình nộp:

```json
{
 "ket_luan": "dung_nhu_tai_lieu",
 "cau_tai_lieu": "Một từ dài hơn `toi_da` thì để nguyên trên một dòng riêng.",
 "tinh_huong": "Gọi ngat_dong với toi_da=20 trên một lời có đường dẫn trang web dài 27 ký tự (một từ duy nhất, không có dấu cách). Hàm trả về dòng 27 ký tự đó nguyên vẹn, vì từ này dài hơn toi_da nên được để nguyên trên một dòng riêng."
}
```

Cửa kiểm: **hàm đang chạy đúng như tài liệu: Một từ dài hơn `toi_da` thì để nguyên trên một dòng riêng.**

Dừng. Chưa gọi: sinh-ca, tinh-lai, chay. Không có sản phẩm, phiếu được trả về cho người.
