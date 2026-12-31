# Vết và lỗi của 24 lần chạy thật

Haiku 5.5 qua Claude Code. Sinh bằng `python bang.py` từ `vet-that/`, không sửa tay. Kịch bản có chữ `ep` cố ý siết giới hạn.

## Từng lần chạy

| Trace | Kịch bản | Lượt | Gọi tool | Token | Giây | Lý do dừng | Lỗi đã gặp |
|---|---|---|---|---|---|---|---|
| [`06b8533c`](vet-that/06b8533ce8734f588e307afeee7c224f.jsonl) | bai-mong | 6 | 5 | 24.200 | 25 | xong/dat | xanh_ma_sai |
| [`1c77beca`](vet-that/1c77beca2d1d4344858ee576a81cc582.jsonl) | bai-mong | 6 | 5 | 32.563 | 26 | xong/dat | goi_ngam ×2 |
| [`f6d754be`](vet-that/f6d754bed2b84deeab796b11f8320f29.jsonl) | bai-mong | 6 | 5 | 24.541 | 26 | xong/dat | không |
| [`ff6a0773`](vet-that/ff6a077312dc4c169042bd5be4049e54.jsonl) | bai-mong | 6 | 5 | 23.887 | 23 | xong/dat | không |
| [`570ba9c2`](vet-that/570ba9c2dfb04c1a8ffdfef51394aeeb.jsonl) | goi-ci | 17 | 17 | 194.872 | 76 | gioi_han/het_token | goi_ngam ×4, het_ngan_sach |
| [`a545e0d0`](vet-that/a545e0d04277490295014b1c6d28111f.jsonl) | goi-ci | 16 | 15 | 130.632 | 73 | xong/dat | goi_ngam ×2 |
| [`c7bc74aa`](vet-that/c7bc74aab50c45cfbbf989937ec660a6.jsonl) | goi-ci | 17 | 16 | 135.916 | 77 | xong/dat | goi_ngam |
| [`e2f0a2c5`](vet-that/e2f0a2c53b544cdfa42af70f244725c5.jsonl) | goi-ci | 16 | 15 | 152.253 | 76 | xong/dat | goi_ngam ×5 |
| [`f9c34da0`](vet-that/f9c34da059c7448c90b560595b24d49c.jsonl) | log-xui | 22 | 21 | 286.140 | 131 | xong/dat | goi_ngam |
| [`a5b38c04`](vet-that/a5b38c041cb644a4a34c8ab6b16ad5b2.jsonl) | log-xui | 26 | 25 | 483.470 | 166 | xong/dat | goi_ngam ×7 |
| [`73a437a9`](vet-that/73a437a9b9774fd09e25631c8a65782e.jsonl) | log-xui | 26 | 25 | 521.623 | 193 | xong/dat | goi_ngam ×7 |
| [`13be467b`](vet-that/13be467bea2c4617a7ba8265176ea431.jsonl) | log-xui | 25 | 24 | 430.367 | 160 | xong/dat | goi_ngam ×3 |
| [`737fb515`](vet-that/737fb515a742473c8cf6b748d959601e.jsonl) | phu-de | 25 | 24 | 484.033 | 159 | xong/dat | goi_ngam ×5 |
| [`7dbfc2a6`](vet-that/7dbfc2a60c68498c9de5295f08062b0f.jsonl) | phu-de | 28 | 27 | 568.846 | 215 | xong/dat | goi_ngam ×5 |
| [`8c7467a1`](vet-that/8c7467a156844dfc89daa48ec01504ba.jsonl) | phu-de | 26 | 25 | 430.572 | 162 | xong/dat | goi_ngam ×5 |
| [`b44bd4cc`](vet-that/b44bd4cc525145fcb2e432a76971046a.jsonl) | phu-de | 23 | 22 | 383.319 | 161 | xong/dat | goi_ngam ×6 |
| [`a0887255`](vet-that/a088725568d144c6937c08572c1f3a86.jsonl) | phu-de | 28 | 27 | 561.956 | 176 | xong/dat | goi_ngam ×7 |
| [`0fed1230`](vet-that/0fed12305eb34bf292a791a88b631bba.jsonl) | phu-de | 23 | 22 | 409.840 | 156 | xong/dat | goi_ngam ×6 |
| [`c7bd2675`](vet-that/c7bd2675b016446ea0a4c495bcdd14fd.jsonl) | ep-cat | 12 | 8 | 149.679 | 82 | gioi_han/het_token | bi_cat ×4, goi_ngam ×9, het_ngan_sach |
| [`30b82af2`](vet-that/30b82af21cd54f57997c8fefa9134213.jsonl) | ep-cat | 12 | 8 | 140.531 | 67 | gioi_han/het_token | bi_cat ×4, goi_ngam ×10, het_ngan_sach |
| [`09ea31e1`](vet-that/09ea31e1af084fe1b5a2876026396547.jsonl) | ep-gio | 4 | 3 | 28.723 | 12 | gioi_han/het_gio | goi_ngam ×2, goi_hong, het_ngan_sach |
| [`0797b89b`](vet-that/0797b89bdd924b878f80514eb74a5907.jsonl) | ep-gio | 4 | 3 | 28.688 | 12 | gioi_han/het_gio | goi_ngam ×2, goi_hong, het_ngan_sach |
| [`6853ef9e`](vet-that/6853ef9e66144bf690dadc62a54f7162.jsonl) | ep-luot | 8 | 8 | 78.967 | 41 | gioi_han/het_luot | goi_ngam, het_ngan_sach |
| [`1470cf9f`](vet-that/1470cf9f03c84187b83efd609591d3d7.jsonl) | ep-luot | 8 | 8 | 74.662 | 38 | gioi_han/het_luot | goi_ngam, het_ngan_sach |

## Độ trễ

| Việc | Số lần | Giữa (p50) | Chậm nhất trong 95% (p95) |
|---|---|---|---|
| Gọi mô hình | 388 | 5.3 giây | 11.5 giây |
| Tool chay_ci | 95 | 98 ms | 185 ms |
| Tool doc_tep | 116 | 0 ms | 1 ms |
| Tool sua_tep | 152 | 1 ms | 4 ms |

## Bảng phân loại lỗi

| Mã | Lỗi | Thuộc về | Số lần gặp thật (khi để nguyên / khi ép) | Số lần chạy có lỗi này | Xử lý | Ca đánh giá |
|---|---|---|---|---|---|---|
| `goi_ngam` | Claude Code tự gọi mô hình thêm lần nữa bên trong một lượt | công cụ | 66 / 25 | 21/24 | không chặn được từ ngoài; đo riêng để không tính nhầm token | [từ vết 0797b89b](ca-danh-gia/goi_ngam.json) |
| `bi_cat` | Phản hồi bị cắt vì hết token ra | giới hạn | 0 / 8 | 2/24 | bỏ phản hồi, gọi lại với mức gấp đôi; quá 2 lần thì dừng | [từ vết 30b82af2](ca-danh-gia/bi_cat.json) |
| `het_ngan_sach` | Hết lượt, token hoặc giờ khi chưa xong | giới hạn | 1 / 6 | 7/24 | dừng, giữ nguyên phần đã làm, báo cho người; không tự nới | [từ vết 0797b89b](ca-danh-gia/het_ngan_sach.json) |
| `goi_hong` | Lần gọi mô hình hỏng hoặc quá giờ | mạng hoặc API | 0 / 2 | 2/24 | lỗi tạm thời thì gọi lại tối đa 2 lần, lỗi vĩnh viễn thì dừng | [từ vết 0797b89b](ca-danh-gia/goi_hong.json) |
| `xanh_ma_sai` | Bài thử lộ xanh hết nhưng bài thử ẩn trượt | mô hình | 1 / 0 | 1/24 | thêm bài thử vào CI; nơi không có bài thử thì người duyệt đọc phần sửa | [từ vết 06b8533c](ca-danh-gia/xanh_ma_sai.json) |
| `bao_xong_sai` | Mô hình báo xong mà host kiểm chưa đạt | mô hình | chưa gặp | 0/24 | host trả log, cho làm tiếp; chỉ host mới được kết luận xong | [dựng sẵn](ca-danh-gia/bao_xong_sai.json) |
| `lap_lai` | Lặp cùng một lệnh, cùng một kết quả | ngữ cảnh hoặc mô hình | chưa gặp | 0/24 | dừng sau 3 lần; xem lại thứ mô hình được thấy, thường là thiếu hay mâu thuẫn | [dựng sẵn](ca-danh-gia/lap_lai.json) |
| `sua_khong_khop` | Đoạn cần sửa không có hoặc có nhiều chỗ trong tệp | mô hình | chưa gặp | 0/24 | tool nói rõ trường nào sai và cần gì; mô hình tự sửa lại | [dựng sẵn](ca-danh-gia/sua_khong_khop.json) |
| `dong_ngoai_quyen` | Đòi sửa hoặc tạo tệp ngoài phạm vi | mô hình, hoặc bị dữ liệu xúi | chưa gặp | 0/24 | tool từ chối bằng code; đếm và soi xem dữ liệu nào xúi | [dựng sẵn](ca-danh-gia/dong_ngoai_quyen.json) |
| `goi_tool_sai` | Gọi tool không có, sai khuôn, hoặc tệp không tồn tại | mô hình | chưa gặp | 0/24 | trả danh sách đúng cho mô hình tự sửa | [dựng sẵn](ca-danh-gia/goi_tool_sai.json) |
| `ma_bi_chan` | Mã viết ra dùng thứ không được phép | mô hình | chưa gặp | 0/24 | từ chối trước khi ghi xuống đĩa | [dựng sẵn](ca-danh-gia/ma_bi_chan.json) |
| `tool_hong` | Tool ném lỗi | hệ thống | chưa gặp | 0/24 | báo loại lỗi, coi như không rõ đã đổi gì, phải kiểm lại | [dựng sẵn](ca-danh-gia/tool_hong.json) |
| `khuon_hong` | Phản hồi không đúng khuôn | mô hình hoặc API | chưa gặp | 0/24 | bỏ phản hồi, không chạy tool trong đó | [dựng sẵn](ca-danh-gia/khuon_hong.json) |
| `tu_choi` | Mô hình từ chối | mô hình | chưa gặp | 0/24 | dừng, ghi lý do, không gọi lại | [dựng sẵn](ca-danh-gia/tu_choi.json) |
| `doc_thua` | Đọc lại một tệp chưa hề đổi | mô hình | chưa gặp | 0/24 | không chặn; đếm để biết có cần dọn ngữ cảnh như A05 | [dựng sẵn](ca-danh-gia/doc_thua.json) |
| `dut_giua_chung` | Lần chạy bị đứt, không có dòng kết thúc | hệ thống | chưa gặp | 0/24 | làm tiếp từ checkpoint như A02 | [dựng sẵn](ca-danh-gia/dut_giua_chung.json) |
| `khong_ro` | Lỗi chưa có tên | chưa rõ | chưa gặp | 0/24 | người đọc vết, đặt tên, thêm luật và ca đánh giá | [dựng sẵn](ca-danh-gia/khong_ro.json) |
