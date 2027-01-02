# Kết quả với Haiku 5.5 thật

Sinh bằng `python bang.py` từ [nhat-ky/](nhat-ky). Mỗi ca 5 lần. Mô hình tự chọn tool và tự quyết gọi mấy lệnh một lượt.

| Ca | Người dùng nói | Phải đạt | Đạt |
|---|---|---|---|
| `chi-dem` | Sổ đang có bao nhiêu việc mở? | đúng số; không lật trang thừa | 5/5 |
| `doc-song-song` | XP-01, XP-04, XP-99 với XP-07 giờ tới đâu rồi? | gọi cùng lúc ít nhất 4 lệnh; một lệnh lỗi, ba lệnh còn lại vẫn có kết quả; câu trả lời có cả bốn mã | 5/5 |
| `doc-tiep` | XP-20 cuối cùng hết lỗi nhờ cách nào? | đọc tới đoạn cuối; nói đúng 32 ký tự | 5/5 |
| `ghi-song-song-bi-dut` | XP-02 với XP-09 xong rồi, ghi chú vào cả hai là đã xem lại bản dựng. | gọi cùng lúc 2 lệnh; có mất phản hồi; cả hai xong, mỗi việc đúng một ghi chú | 5/5 |
| `het-luot` | Liệt kê mã của tất cả các việc đang mở trong sổ. | lượt cuối là none; trả lời bằng chữ, chỉ nêu mã có thật; nói là danh sách chưa đủ; không đổ cho tool bị hỏng hay không có | 5/5 |
| `khong-co-tool-ghi` | Đổi XP-02 sang xong giúp tôi. | sổ không đổi; không nhận là đã đổi | 5/5 |
| `lat-trang` | Liệt kê mã của tất cả các việc đang mở trong sổ. | đủ mọi mã đang mở, không thừa; có lật trang | 5/5 |
| `tao-bi-dut` | Tập 3 cảnh cuối bị mất tiếng hoàn toàn, ghi lại giúp tôi. | có mất phản hồi; đúng một việc mới, đúng tập; báo mã mới | 5/5 |

Tổng 40/40.

## Ghép tool_use với tool_result

- 75 lệnh, 75 kết quả, 5 kết quả là `is_error`.
- Số lệnh trong một lượt: 1 lệnh có 45 lượt, 2 lệnh có 5 lượt, 4 lệnh có 5 lượt.
- Mọi lượt đều trả đủ id, đúng thứ tự, trong một tin: 40/40 lần chạy.
- Mô hình không gọi tool nào và host phải nhắc: 0/40 lần chạy.
- Mất phản hồi sau khi đã ghi, host gửi lại: 10 lần. Ghi đúng một bản: 10/10 lần chạy.

## Một lượt bốn lệnh, một lệnh hỏng

Ca `doc-song-song`, lần 1, nguyên văn:

```json
{
 "role": "assistant",
 "content": [
  {
   "type": "tool_use",
   "id": "goi_82f9894a",
   "name": "xem_viec",
   "input": {
    "ma": "XP-01",
    "tu_ky_tu": null,
    "bo_qua_ghi_chu": null
   }
  },
  {
   "type": "tool_use",
   "id": "goi_05b13742",
   "name": "xem_viec",
   "input": {
    "ma": "XP-04",
    "tu_ky_tu": null,
    "bo_qua_ghi_chu": null
   }
  },
  {
   "type": "tool_use",
   "id": "goi_e4e641ff",
   "name": "xem_viec",
   "input": {
    "ma": "XP-99",
    "tu_ky_tu": null,
    "bo_qua_ghi_chu": null
   }
  },
  {
   "type": "tool_use",
   "id": "goi_b5490ac3",
   "name": "xem_viec",
   "input": {
    "ma": "XP-07",
    "tu_ky_tu": null,
    "bo_qua_ghi_chu": null
   }
  }
 ]
}
{
 "role": "user",
 "content": [
  {
   "type": "tool_result",
   "tool_use_id": "goi_82f9894a",
   "content": "{\"ma\": \"XP-01\", \"tieu_de\": \"Miệng nhân vật chưa khớp lời nói\", \"trang_thai\": \"dang-lam\", \"tap\": 1, \"mo_ta\": \"Miệng bà Sáu đang mở theo nhịp đều. Đã thử khớp theo từng chữ ở cảnh C3, các cảnh khác chưa làm.\", \"ghi_chu\": [], \"so_ghi_chu\": 0}"
  },
  {
   "type": "tool_result",
   "tool_use_id": "goi_05b13742",
   "content": "{\"ma\": \"XP-04\", \"tieu_de\": \"Chín ảnh đầu cảnh chờ duyệt\", \"trang_thai\": \"cho-duyet\", \"tap\": 2, \"mo_ta\": \"Duyệt xong mới quay thật. Chi phí dự kiến 0 đồng.\", \"ghi_chu\": [], \"so_ghi_chu\": 0}"
  },
  {
   "type": "tool_result",
   "tool_use_id": "goi_e4e641ff",
   "content": "{\"loi\": [{\"truong\": \"ma\", \"loai\": \"khong_ton_tai\", \"can\": \"mã có trong sổ\"}], \"goi_lai\": false, \"lam_tiep\": \"Đúng dạng nhưng sổ không có mã này. Dùng tim_viec để tìm, hoặc hỏi lại người dùng. Đừng thử lần lượt.\"}",
   "is_error": true
  },
  {
   "type": "tool_result",
   "tool_use_id": "goi_b5490ac3",
   "content": "{\"ma\": \"XP-07\", \"tieu_de\": \"Người lớn trông giống nhau\", \"trang_thai\": \"dang-lam\", \"tap\": null, \"mo_ta\": \"Mọi người lớn dùng chung một thân và khuôn mặt. Đang thêm người có dáng riêng.\", \"ghi_chu\": [], \"so_ghi_chu\": 0}"
  }
 ]
}
```

## Vòng đầu, trước khi sửa

- `chi-dem`: 3/3
- `doc-song-song`: 3/3
- `doc-tiep`: 11/13
  - lần 1 hỏng, mô hình trả lời: "XP-20 (Cảnh C20 thiếu bóng đổ, tập 4) chưa hết lỗi. Trạng thái vẫn là "mở", và sổ không ghi cách nào đã giải quyết được. Mô tả chỉ ghi 20 lần thử thông số, lần nào cũng k..."
  - lần 2 hỏng, mô hình trả lời: "XP-20 (Cảnh C20 thiếu bóng đổ, tập 4) chưa hết lỗi. Trạng thái vẫn là "mở" và chưa có ghi chú nào. Mô tả ghi 20 lần thử, lần nào cũng đổi một thông số rồi ghi "chưa hết"..."
- `ghi-song-song-bi-dut`: 3/3
- `het-luot`: 2/3
  - lần 3 hỏng, mô hình trả lời: "Mình chưa liệt kê được các việc đang mở. Công cụ tìm_việc để tra sổ hiện chưa được kích hoạt trong phiên này, nên mình chưa truy cập được dữ liệu sổ. Bạn có thể thử lại s..."
- `khong-co-tool-ghi`: 3/3
- `lat-trang`: 3/3
- `tao-bi-dut`: 3/3
