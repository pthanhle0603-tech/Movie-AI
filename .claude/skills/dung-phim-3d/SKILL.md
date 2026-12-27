---
name: dung-phim-3d
description: Dựng một tập phim 3D dọc bằng Blender ở máy, miễn phí, từ kịch bản đã duyệt tới tệp mp4 có giọng, tiếng, chữ. Dùng khi làm tập mới, sửa cảnh, chữa một lỗi hình đã biết, đổi nhịp, thay giọng, thêm nhân vật hay đồ vật. Luôn gọi skill này trước khi tự mở hay sửa tệp cảnh, kể cả khi chỉ chỉnh một chi tiết nhỏ. Không dùng khi cảnh đã sửa xong và người dùng chỉ nhờ xem lại, tìm lỗi hay so với bản cũ: việc đó là của kiem-phim. Có sẵn Mun, bà Sáu, sếp, căn nhà, tủ lưỡi hái, đồng hồ, mặt trăng.
metadata:
  owner: pthanhle0603-tech
  version: "1.0.0"
  status: dang-dung
  review-by: "2027-03-27"
---
# Dựng phim 3D

Chỉ dựng kịch bản đã qua `phan-bien` và người dùng đã duyệt. Đứng ở `xuong-moi/`. `P=D:/cong-cu/kiem/Scripts/python.exe`, `G=D:/cong-cu/giong/Scripts/python.exe`, `S=.claude/skills/dung-phim-3d/scripts`.

| Bước | Lệnh | Ghi chú |
|---|---|---|
| 1. Tạo tập | chép `assets/tap-mau/` thành `tap/NN/dung/` | sửa `giay.py` rồi chạy nó để có `giay.png` |
| 2. Giọng | `$G $S/giong.py tap/NN` | đọc `loi-thoai.json`, tự chọn lượt rõ nhất, in độ dài từng câu |
| 3. Viết cảnh | `tap/NN/dung/canh.py` | mỗi cảnh một hàm `C1(s, t)`; công thức ở `references/dan-canh.md` |
| 4. Khung thử | `$P $S/quay.py tap/NN thu C1@0.5 C1@1.8 ...` | mở `D:/cong-cu/khung/tap-NN/thu.jpg`, sửa tới khi đạt |
| 5. Quay thật | `$P $S/quay.py tap/NN that` | chạy nền; chỉ quay cảnh có mã đã đổi. Khoảng 3 giây một khung ở cỡ 1920, 30 giây phim mất 35-45 phút |
| 6. Nhịp | `tap/NN/dung/nhip.py` | cắt cảnh, chữ, tiếng; mọi mốc viết bằng `L("C3", 1.2)` nên đổi nhịp không phải tính lại |
| 7. Ghép | `$P $S/ghep.py tap/NN` | dưới 1 phút, không quay lại hình |
| 8. Kiểm | skill `kiem-phim` | chưa đạt thì không gửi |

**Luật tiết kiệm:** thử ở bước 4 cho hết lỗi rồi mới quay thật. Cỡ thử chỉ mất vài giây một khung. Trước khi sửa một bản người dùng đã xem, chép nó thành `xem-thu-banN.mp4`.

**Hai máy quay cùng lúc** đôi khi làm sập trình điều khiển card 4 GB. `quay.py` tự quay nốt bằng một máy, khung đã có giữ nguyên. Đừng mở thêm Blender khác trong lúc đó.

**Có sẵn thêm:** người lớn khác vai bằng `Ba(**NGUOI["ong_tu"])` (ông Tư, con, hàng xóm), nụ cười `them_cuoi` rồi `cuoi_to`, trang phục `mac_vest`, `mac_ao_dai`; sân Tết trong `do_tet.py` (mâm cỗ, mai, rào, cổng, xe, pháo hoa). Xem cách dùng ở `tap/02/dung/canh.py`.

**Món mới thì đưa vào kho:** nhân vật, đồ vật dùng được cho tập khác viết vào `scripts/do_vat.py`; tiếng mới vào `scripts/am_thanh.py`; vai mới vào `VAI` trong `scripts/giong.py`; hình mẫu vào `ho-so/`. Vật chỉ dùng một tập thì tạo trong `dung_them()` của tập đó. Sửa mã dùng chung xong, quay thử lại vài khung của tập cũ để chắc nó không hỏng; cần quay lại hết thì thêm `--het`.

Bài học dàn cảnh, bảng hàm và các lỗi đã gặp: `references/dan-canh.md`. Đọc trước khi viết cảnh.
