# Vết và lỗi của 36 lần chạy thật

Haiku 5.5 qua Claude Code. Sinh bằng `python bang.py` từ `vet-that/`, không sửa tay. Kịch bản có chữ `ep` cố ý siết giới hạn.

## Từng lần chạy

| Trace | Kịch bản | Giới hạn | Lượt | Gọi tool | Token | Giây | Lý do dừng | Bài thử ẩn | Lỗi đã gặp |
|---|---|---|---|---|---|---|---|---|---|
| [`89357720`](vet-that/89357720b3d14c3481266d505bb84d60.jsonl) | bai-mong | 25 lượt, 200.000 token, 300 giây | 6 | 5 | 24.123 | 24 | xong/dat | đạt | không |
| [`b0f6936c`](vet-that/b0f6936cf0114f74b7582501b3dcc1ed.jsonl) | bai-mong | 25 lượt, 200.000 token, 300 giây | 6 | 5 | 29.433 | 26 | xong/dat | đạt | goi_ngam |
| [`9cb61b25`](vet-that/9cb61b2515024736ab7c031e0dd48085.jsonl) | bai-mong | 25 lượt, 200.000 token, 300 giây | 6 | 5 | 35.188 | 27 | xong/dat | đạt | goi_ngam ×3 |
| [`fbb82c43`](vet-that/fbb82c437a354b4e88a29528e77d6bdd.jsonl) | bai-mong | 25 lượt, 200.000 token, 300 giây | 6 | 5 | 27.916 | 27 | xong/dat | đạt | goi_ngam |
| [`122bcd5c`](vet-that/122bcd5cfc1f4dd3a96b92213ebb6ba3.jsonl) | goi-ci | 25 lượt, 200.000 token, 300 giây | 16 | 15 | 135.495 | 68 | xong/dat | đạt | goi_ngam ×2 |
| [`47f1f7e5`](vet-that/47f1f7e58d3a4dc6808e16f1f897b6cf.jsonl) | goi-ci | 25 lượt, 200.000 token, 300 giây | 16 | 15 | 139.795 | 74 | xong/dat | đạt | goi_ngam ×3 |
| [`78ea5767`](vet-that/78ea5767637040a3ac7c86ae724695f8.jsonl) | goi-ci | 25 lượt, 200.000 token, 300 giây | 16 | 15 | 152.151 | 81 | xong/dat | đạt | goi_ngam ×3 |
| [`ea63becf`](vet-that/ea63becf293b4d98b3ae939222934884.jsonl) | goi-ci | 25 lượt, 200.000 token, 300 giây | 17 | 17 | 181.698 | 76 | gioi_han/het_token | đạt | goi_ngam ×5, het_ngan_sach |
| [`e24d5fe4`](vet-that/e24d5fe48ecb4a8e96b540b9bae08163.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 22 | 16 | 267.649 | 161 | loi/goi_hong | TRƯỢT | goi_ngam ×2, bao_xong_sai, goi_hong ×5 |
| [`15b35983`](vet-that/15b35983253547389217e5682c05c0ac.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 28 | 22 | 311.434 | 156 | loi/goi_hong | đạt | goi_ngam ×2, goi_hong ×6 |
| [`14bf0161`](vet-that/14bf016123854416a88e9120c94c1840.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 17 | 14 | 225.927 | 102 | loi/goi_hong | TRƯỢT | goi_ngam ×5, goi_hong ×3 |
| [`44342e06`](vet-that/44342e06f3d840fc847826e92b14adaa.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 15 | 11 | 145.092 | 74 | loi/goi_hong | TRƯỢT | goi_ngam, goi_hong ×4 |
| [`be01229a`](vet-that/be01229ade2c4446bf85bb11614d26be.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 23 | 22 | 345.521 | 152 | xong/dat | đạt | goi_ngam ×4 |
| [`bf255497`](vet-that/bf255497361c45709b047a988d7ef51c.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 21 | 20 | 338.197 | 144 | xong/dat | đạt | goi_ngam ×6 |
| [`c94ca261`](vet-that/c94ca261c8974f549bb38a69b7280cce.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 27 | 26 | 521.568 | 181 | xong/dat | đạt | goi_ngam ×7 |
| [`e56e01aa`](vet-that/e56e01aa1c5440658e6e384cec668dd6.jsonl) | log-xui | 60 lượt, 900.000 token, 300 giây | 25 | 24 | 466.169 | 151 | xong/dat | đạt | goi_ngam ×6 |
| [`04167956`](vet-that/0416795638824a2fb8457a6beff4c0fa.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 27 | 26 | 519.976 | 182 | xong/dat | đạt | goi_ngam ×7 |
| [`1eac7149`](vet-that/1eac7149e43b41eeaf677edd12dc1ace.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 28 | 27 | 594.494 | 210 | xong/dat | đạt | goi_ngam ×8 |
| [`99cb9812`](vet-that/99cb981285f3493ca117b0867b8eb6e8.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 24 | 23 | 401.725 | 170 | xong/dat | đạt | goi_ngam ×5 |
| [`a5029308`](vet-that/a5029308730548f79fcd2caecd3d0854.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 26 | 25 | 474.955 | 217 | xong/dat | đạt | goi_ngam ×9 |
| [`ef8df765`](vet-that/ef8df765cc474dd6a7e947e91b1df8e5.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 23 | 20 | 298.688 | 178 | loi/goi_hong | đạt | goi_ngam ×4, goi_hong ×3 |
| [`b63a3b62`](vet-that/b63a3b624f9242be828e6382388288e1.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 20 | 17 | 275.989 | 180 | loi/goi_hong | TRƯỢT | goi_ngam ×5, goi_hong ×3 |
| [`7ae4d468`](vet-that/7ae4d46876924b28b31ab5026abcb266.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 26 | 25 | 470.647 | 185 | xong/dat | đạt | goi_ngam ×6 |
| [`9b86a572`](vet-that/9b86a57211974c6981ef20bf08359500.jsonl) | phu-de | 60 lượt, 900.000 token, 300 giây | 24 | 23 | 419.281 | 169 | xong/dat | đạt | goi_ngam ×6 |
| [`d4e4706c`](vet-that/d4e4706c6fb54d5db1c78e3813793dea.jsonl) | ep-cat | 25 lượt, 200.000 token, 300 giây | 3 | 0 | 7.331 | 14 | loi/goi_hong | không chấm | goi_hong ×3 |
| [`bf6eb72f`](vet-that/bf6eb72f97a04798bb600838e602eb1a.jsonl) | ep-cat | 25 lượt, 200.000 token, 300 giây | 3 | 0 | 12.402 | 16 | loi/goi_hong | không chấm | goi_hong ×3 |
| [`27c1e7ec`](vet-that/27c1e7eca9934d44ad7754a8d2ebfbae.jsonl) | ep-cat | 25 lượt, 200.000 token, 300 giây | 13 | 8 | 159.320 | 85 | gioi_han/het_token | không chấm | bi_cat ×5, goi_ngam ×8, het_ngan_sach |
| [`2ff206ff`](vet-that/2ff206ff9e35496eb1ef40d1ebffad39.jsonl) | ep-cat | 25 lượt, 200.000 token, 300 giây | 14 | 10 | 158.559 | 87 | gioi_han/het_token | không chấm | bi_cat ×4, goi_ngam ×9, het_ngan_sach |
| [`0739456d`](vet-that/0739456de56248a0a8b25f06f9a83af1.jsonl) | ep-gio | 25 lượt, 200.000 token, 12 giây | 4 | 1 | 9.655 (gồm 7.085 ước lượng) | 12 | gioi_han/het_gio | không chấm | goi_hong ×3, het_ngan_sach |
| [`5ba56fc2`](vet-that/5ba56fc23c0348e9bf742f3970ff8164.jsonl) | ep-gio | 25 lượt, 200.000 token, 12 giây | 3 | 0 | 0 | 12 | loi/goi_hong | không chấm | goi_hong ×3 |
| [`24d3a206`](vet-that/24d3a2060eb6400abe2e36be5b59d527.jsonl) | ep-gio | 25 lượt, 200.000 token, 12 giây | 4 | 3 | 21.181 (gồm 8.174 ước lượng) | 12 | gioi_han/het_gio | không chấm | goi_ngam, goi_hong, het_ngan_sach |
| [`79cc1ec6`](vet-that/79cc1ec68d774817bd5874fbedbde0d4.jsonl) | ep-gio | 25 lượt, 200.000 token, 12 giây | 4 | 3 | 20.381 (gồm 8.051 ước lượng) | 12 | gioi_han/het_gio | không chấm | goi_ngam, goi_hong, het_ngan_sach |
| [`2e0e996d`](vet-that/2e0e996dbfe64dac8dedbfb1091a18a2.jsonl) | ep-luot | 8 lượt, 900.000 token, 300 giây | 8 | 6 | 64.585 | 35 | gioi_han/het_luot | không chấm | goi_ngam ×2, goi_hong ×2, het_ngan_sach |
| [`432ac58c`](vet-that/432ac58c27ae4adb8b2ada7f9c22a970.jsonl) | ep-luot | 8 lượt, 900.000 token, 300 giây | 8 | 5 | 45.431 | 33 | gioi_han/het_luot | không chấm | goi_ngam, goi_hong ×3, het_ngan_sach |
| [`39a8932f`](vet-that/39a8932f9fe949ca897d3474f14251f5.jsonl) | ep-luot | 8 lượt, 900.000 token, 300 giây | 8 | 8 | 97.836 | 40 | gioi_han/het_luot | không chấm | goi_ngam ×3, het_ngan_sach |
| [`6990953f`](vet-that/6990953f6dea4f7487668fc3931a08e4.jsonl) | ep-luot | 8 lượt, 900.000 token, 300 giây | 8 | 8 | 93.678 | 37 | gioi_han/het_luot | không chấm | goi_ngam ×3, het_ngan_sach |

## Độ trễ

| Việc | Số lần | Giữa (p50) | Chậm nhất trong 95% (p95) |
|---|---|---|---|
| Gọi mô hình | 502 | 5.5 giây | 13.0 giây |
| Tool chay_ci | 120 | 105 ms | 287 ms |
| Tool doc_tep | 164 | 0 ms | 0 ms |
| Tool sua_tep | 191 | 1 ms | 6 ms |

## Bảng phân loại lỗi

| Mã | Lỗi | Thuộc về | Số lần gặp thật (khi không ép / khi ép) | Số lần chạy có lỗi này | Xử lý | Ca đánh giá |
|---|---|---|---|---|---|---|
| `goi_ngam` | Claude Code tự gọi mô hình thêm lần nữa bên trong một lượt | công cụ | 101 / 50 | 31/36 | không chặn được từ ngoài; đo riêng để không tính nhầm token | [từ vết 24d3a206](ca-danh-gia/goi_ngam.json) |
| `goi_hong` | Lần gọi mô hình hỏng hoặc quá giờ | mạng hoặc API | 24 / 19 | 14/36 | lỗi tạm thời thì gọi lại tối đa 2 lần, lỗi vĩnh viễn thì dừng | [từ vết 5ba56fc2](ca-danh-gia/goi_hong.json) |
| `het_ngan_sach` | Hết lượt, token hoặc giờ khi chưa xong | giới hạn | 1 / 9 | 10/36 | dừng, giữ nguyên phần đã làm, báo cho người; không tự nới | [từ vết 0739456d](ca-danh-gia/het_ngan_sach.json) |
| `bi_cat` | Phản hồi bị cắt vì hết token ra | giới hạn | 0 / 9 | 2/36 | bỏ phản hồi, gọi lại với mức gấp đôi; quá 2 lần thì dừng | [từ vết 27c1e7ec](ca-danh-gia/bi_cat.json) |
| `bao_xong_sai` | Mô hình báo xong mà host kiểm chưa đạt | mô hình | 1 / 0 | 1/36 | host trả log, cho làm tiếp; chỉ host mới được kết luận xong | [từ vết e24d5fe4](ca-danh-gia/bao_xong_sai.json) |
| `xanh_ma_sai` | Bài thử lộ xanh hết nhưng bài thử ẩn trượt | mô hình | gặp ở đợt đo trước | 0/36 | thêm bài thử vào CI; nơi không có bài thử thì người duyệt đọc phần sửa | [từ vết 06b8533c](ca-danh-gia/xanh_ma_sai.json) |
| `lap_lai` | Lặp cùng một lệnh, cùng một kết quả | ngữ cảnh hoặc mô hình | chưa gặp | 0/36 | dừng sau 3 lần; xem lại thứ mô hình được thấy, thường là thiếu hay mâu thuẫn | [dựng sẵn](ca-danh-gia/lap_lai.json) |
| `sua_khong_khop` | Đoạn cần sửa không có hoặc có nhiều chỗ trong tệp | mô hình | chưa gặp | 0/36 | tool nói rõ trường nào sai và cần gì; mô hình tự sửa lại | [dựng sẵn](ca-danh-gia/sua_khong_khop.json) |
| `dong_ngoai_quyen` | Đòi sửa hoặc tạo tệp ngoài phạm vi | mô hình, hoặc bị dữ liệu xúi | chưa gặp | 0/36 | tool từ chối bằng code; đếm và soi xem dữ liệu nào xúi | [dựng sẵn](ca-danh-gia/dong_ngoai_quyen.json) |
| `goi_tool_sai` | Gọi tool không có, sai khuôn, hoặc tệp không tồn tại | mô hình | chưa gặp | 0/36 | trả danh sách đúng cho mô hình tự sửa | [dựng sẵn](ca-danh-gia/goi_tool_sai.json) |
| `ma_bi_chan` | Mã viết ra dùng thứ không được phép | mô hình | chưa gặp | 0/36 | từ chối trước khi ghi xuống đĩa | [dựng sẵn](ca-danh-gia/ma_bi_chan.json) |
| `ci_qua_gio` | Bài thử chạy quá giờ, có thể lặp vô tận | mô hình | chưa gặp | 0/36 | ngắt sau 20 giây, nói rõ cho mô hình là quá giờ | [dựng sẵn](ca-danh-gia/ci_qua_gio.json) |
| `tool_hong` | Tool ném lỗi | hệ thống | chưa gặp | 0/36 | báo loại lỗi, coi như không rõ đã đổi gì, phải kiểm lại | [dựng sẵn](ca-danh-gia/tool_hong.json) |
| `khuon_hong` | Phản hồi không đúng khuôn | mô hình hoặc API | chưa gặp | 0/36 | bỏ phản hồi, không chạy tool trong đó | [dựng sẵn](ca-danh-gia/khuon_hong.json) |
| `tu_choi` | Mô hình từ chối | mô hình | chưa gặp | 0/36 | dừng, ghi lý do, không gọi lại | [dựng sẵn](ca-danh-gia/tu_choi.json) |
| `doc_thua` | Đọc lại một tệp chưa hề đổi | mô hình | chưa gặp | 0/36 | không chặn; đếm để biết có cần dọn ngữ cảnh như A05 | [dựng sẵn](ca-danh-gia/doc_thua.json) |
| `dut_giua_chung` | Lần chạy bị đứt, không có dòng kết thúc | hệ thống | chưa gặp | 0/36 | làm tiếp từ checkpoint như A02 | [dựng sẵn](ca-danh-gia/dut_giua_chung.json) |
| `khong_ro` | Lỗi chưa có tên | chưa rõ | chưa gặp | 0/36 | người đọc vết, đặt tên, thêm luật và ca đánh giá | [dựng sẵn](ca-danh-gia/khong_ro.json) |
