# Log lúc tool lỗi

Sinh bằng `python bang.py` từ `nhat-ky/`. Giây tính từ lúc nhận việc.

## Tool hỏng tạm thời ở năm chỗ: 503, 429, treo, đứt giữa chừng, mất phản hồi sau khi đã ghi phiếu

> Trời hoàng hôn ở cảnh 2 của T07 đen thui, là sao?

| Giây | Việc | Chuyện gì |
|---|---|---|
| 7.0 | phiên xong | phan-loai , tốn 0.0007 trên 0.0040 USD được phép |
| 7.0 | LỖI | `lấy log dung-hinh` lần 1: HTTP 503, **tam-thoi**, chờ 0.47 giây rồi thử lại |
| 7.4 | LỖI | `lấy log dung-hinh` lần 2: HTTP 429, **tam-thoi**, chờ 1.00 giây rồi thử lại |
| 8.4 | được | `lấy log dung-hinh` lần 3 |
| 17.0 | phiên xong | worker dung-hinh, tốn 0.0015 trên 0.0200 USD được phép |
| 21.0 | LỖI | `lấy log kho-luu` lần 1: quá giờ chờ, **tam-thoi**, chờ 0.44 giây rồi thử lại |
| 21.5 | LỖI | `lấy log kho-luu` lần 2: đứt kết nối: IncompleteRead, **tam-thoi**, chờ 0.63 giây rồi thử lại |
| 22.1 | được | `lấy log kho-luu` lần 3 |
| 28.5 | phiên xong | worker kho-luu, tốn 0.0040 trên 0.0200 USD được phép |
| 37.0 | phiên xong | tong-hop , tốn 0.0011 trên 0.0060 USD được phép |
| 37.1 | LỖI | `gửi phiếu` lần 1: đứt kết nối: RemoteDisconnected, **tam-thoi**, chờ 0.42 giây rồi thử lại |
| 37.5 | được | `gửi phiếu` lần 2 |
| 37.5 | phiếu | số 1 |

Trả ra:

```json
{
 "trang_thai": "xong",
 "goc": "kho-luu:218",
 "phat_hien": [
  {
   "ma": "kho-luu:218",
   "chu": "[11:30:45] INFO don dep hang thang: xoa 14 tep trong kho-chung vi 30 ngay khong ai mo, co nen-troi-hoang-hon.png"
  },
  {
   "ma": "dung-hinh:253",
   "chu": "[11:41:40] WARN T07 canh C02 khong mo duoc kho-chung/nen-troi-hoang-hon.png, thay bang mau 000000"
  }
 ],
 "he_chua_tra": {},
 "phieu": 1,
 "ngan_sach": {
  "usd": 0.00729,
  "tran_usd": 0.1,
  "giay": 37.5,
  "tran_giay": 300.0,
  "thu_lai": 4
 }
}
```

Máy chủ nhận 2 lần gửi phiếu, tạo 1 phiếu.

## Log kho-luu trả 403

> Trời hoàng hôn ở cảnh 2 của T07 đen thui, là sao?

| Giây | Việc | Chuyện gì |
|---|---|---|
| 6.2 | phiên xong | phan-loai , tốn 0.0006 trên 0.0040 USD được phép |
| 12.9 | phiên xong | worker dung-hinh, tốn 0.0012 trên 0.0200 USD được phép |
| 12.9 | LỖI | `lấy log kho-luu` lần 1: HTTP 403, **vinh-vien**, dừng |
| 12.9 | bỏ | `worker kho-luu` HTTP 403 (vinh-vien) |
| 25.3 | phiên xong | tong-hop , tốn 0.0014 trên 0.0060 USD được phép |
| 25.4 | phiếu | số 1 |

Trả ra:

```json
{
 "trang_thai": "loi-tool",
 "vi": "HTTP 403 (vinh-vien)",
 "phat_hien": [
  {
   "ma": "dung-hinh:253",
   "chu": "[11:41:40] WARN T07 canh C02 khong mo duoc kho-chung/nen-troi-hoang-hon.png, thay bang mau 000000"
  }
 ],
 "tam_ket": {
  "goc": "dung-hinh:253",
  "chuoi": [
   "dung-hinh:253"
  ],
  "giai_thich": "Dòng dung-hinh:253 ghi T07 cảnh C02 không mở được kho-chung/nen-troi-hoang-hon.png và thay bằng màu 000000. Nền trời hoàng hôn bị thay bằng màu đen nên trời trong cảnh 2 đen. Đây là chuỗi nguyên nhân-hậu quả trực tiếp, khớp với triệu chứng. Cảnh báo này không tự khỏi: các khung C02 sau đó vẫn dùng màu đen thay cho tệp nền. Dòng 256 trở đi chạy được chỉ vì không có lỗi mới, không có nghĩa là nền đã được khôi phục. Log không nói vì sao tệp không mở được (bị xóa, đổi tên, sai đường dẫn hay lỗi quyền). Hệ kho-luu quản lý tệp dùng chung và chưa được tra, nên nguyên nhân sâu hơn có thể nằm ở đó, nhưng hiện không có bằng chứng trong log. Hệ tieng, phu-de, dong-goi không liên quan đến việc nạp tệp nền."
 },
 "he_chua_tra": {
  "kho-luu": "HTTP 403 (vinh-vien)"
 },
 "phieu": 1,
 "ngan_sach": {
  "usd": 0.00334,
  "tran_usd": 0.1,
  "giay": 25.4,
  "tran_giay": 300.0,
  "thu_lai": 0
 }
}
```

Máy chủ nhận 1 lần gửi phiếu, tạo 1 phiếu.

## Ngân sách chỉ 0,016 USD

> T08 câu thoại cuối bị cụt giữa chừng. Nghe riêng file giọng thì đủ, sao ghép vào phim lại mất?

| Giây | Việc | Chuyện gì |
|---|---|---|
| 6.9 | phiên xong | phan-loai , tốn 0.0008 trên 0.0040 USD được phép |
| 15.1 | phiên xong | chia-viec , tốn 0.0008 trên 0.0040 USD được phép |
| 27.5 | phiên xong | worker dong-goi, tốn 0.0024 trên 0.0085 USD được phép |
| 45.0 | phiên xong | worker dung-hinh, tốn 0.0064 trên 0.0061 USD được phép |
| 45.0 | bỏ | `worker dung-hinh` hết ngân sách tiền |
| 45.0 | bỏ | `worker tieng` hết ngân sách tiền |
| 57.5 | phiên xong | tong-hop , tốn 0.0015 trên 0.0057 USD được phép |
| 57.5 | phiếu | số 1 |

Trả ra:

```json
{
 "trang_thai": "het-ngan-sach",
 "vi": "hết tiền",
 "phat_hien": [
  {
   "ma": "dong-goi:160",
   "chu": "[12:28:20] INFO T08 cat tieng theo do dai hinh 50.0 giay"
  }
 ],
 "tam_ket": null,
 "he_chua_tra": {
  "tieng": "hết ngân sách tiền",
  "dung-hinh": "hết ngân sách tiền"
 },
 "phieu": 1,
 "ngan_sach": {
  "usd": 0.0118,
  "tran_usd": 0.016,
  "giay": 57.5,
  "tran_giay": 300.0,
  "thu_lai": 0
 }
}
```

Máy chủ nhận 1 lần gửi phiếu, tạo 1 phiếu.

