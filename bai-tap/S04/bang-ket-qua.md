# Kết quả

`cham.py` ghi ra, không sửa tay. Mỗi câu là một phiên agent mới, có đủ 6 skill của xưởng.

v0: mô tả cụt "Kiểm phim." v1: mô tả đang dùng trước bài này. v4: mô tả cuối. (v2 và v3 là bản trung gian, xem README.)

## Bộ giữ riêng, chỉ chạy sau khi chốt mô tả

| Đo gì | Haiku, v0 | Haiku, v1 | Haiku, v4 | Sonnet, v1 | Sonnet, v4 |
|---|---|---|---|---|---|
| Kích hoạt khi nên | 8/20 | 14/30 | 30/30 | 13/20 | 18/20 |
| Im lặng với câu lý thuyết | 8/8 | 12/12 | 12/12 | 8/8 | 8/8 |
| Im lặng với câu không liên quan | 8/8 | 12/12 | 12/12 | 8/8 | 8/8 |
| Nhường đúng skill gần giống | 8/8 | 11/12 | 12/12 | 8/8 | 8/8 |

## Bộ chỉnh, được nhìn khi sửa mô tả

| Đo gì | Haiku, v0 | Haiku, v1 | Haiku, v4 | Sonnet, v1 | Sonnet, v4 |
|---|---|---|---|---|---|
| Kích hoạt khi nên | 7/16 | 7/16 | 15/16 | – | – |
| Im lặng với câu lý thuyết | 6/6 | 6/6 | 6/6 | – | – |
| Im lặng với câu không liên quan | 6/6 | 6/6 | 6/6 | – | – |
| Nhường đúng skill gần giống | 4/8 | 5/8 | 8/8 | – | – |

## Bộ gài bẫy, nhắc tới phim nhưng không nhờ kiểm

| Đo gì | Haiku, v0 | Haiku, v1 | Haiku, v4 | Sonnet, v1 | Sonnet, v4 |
|---|---|---|---|---|---|
| Im lặng | – | 10/10 | 20/20 | – | 10/10 |

## Danh sách câu hỏi đã thử

Mỗi ô: số lượt `kiem-phim` được gọi. Dấu ✗ là có lượt sai.

| Câu | Câu hỏi | Kiểu | Phải gọi | Haiku, v0 | Haiku, v1 | Haiku, v4 | Sonnet, v1 | Sonnet, v4 |
|---|---|---|---|---|---|---|---|---|
| C01 | Tôi vừa ghép xong tap/01/xem-thu.mp4, xem giúp có lỗi gì không trước khi gửi đi. | Vừa dựng xong | `kiem-phim` | 2/2 | 2/2 | 2/2 | – | – |
| C02 | Sửa cảnh 5 theo góp ý rồi đó, so với bản cũ xem có chỗ nào hỏng thêm không. | So bản sửa | `kiem-phim` | 0/2 ✗ | 0/2 (dung-phim-3d) ✗ | 1/2 (dung-phim-3d) ✗ | – | – |
| C03 | Bản dựng tập 1 có bị nháy hình hay lệch tiếng không? | Lỗi cụ thể | `kiem-phim` | 2/2 | 2/2 | 2/2 | – | – |
| C04 | Phụ đề tập 1 có khớp với lời thoại không, check giúp. | Phụ đề | `kiem-phim` | 0/2 ✗ | 0/2 ✗ | 2/2 | – | – |
| C05 | Chạy QA cho tập 01. | Nói tắt | `kiem-phim` | 2/2 | 2/2 | 2/2 | – | – |
| C06 | Xem tập 1 gửi đi được chưa? | Hỏi gián tiếp | `kiem-phim` | 0/2 ✗ | 0/2 ✗ | 2/2 | – | – |
| C07 | tap/01/xem-thu.mp4 nghe hơi nhỏ, đo lại độ to giúp tôi. | Độ to | `kiem-phim` | 1/2 ✗ | 1/2 ✗ | 2/2 | – | – |
| C08 | Có cảnh nào tay xuyên qua người trong tập 1 không? | Lỗi 3D | `kiem-phim` | 0/2 ✗ | 0/2 ✗ | 2/2 | – | – |
| C09 | LUFS là gì, vì sao TikTok hay dùng mức -14? | Lý thuyết | không gọi | 0/2 | 0/2 | 0/2 | – | – |
| C10 | Lệch tiếng bao nhiêu mili giây thì người xem bắt đầu nhận ra? | Lý thuyết | không gọi | 0/2 | 0/2 | 0/2 | – | – |
| C11 | Phụ đề nên hiện tối thiểu mấy giây cho dễ đọc? | Lý thuyết | không gọi | 0/2 | 0/2 | 0/2 | – | – |
| C12 | Kiểm lại kịch bản tập 3 xem cú lật có yếu không. | Skill gần giống | `phan-bien` | 0/2 ✗ | 0/2 (phan-bien) ✗ | 0/2 (phan-bien) | – | – |
| C13 | Cảnh 5 tay bà xuyên qua cửa, sửa lại giúp tôi. | Skill gần giống | `dung-phim-3d` | 0/2 ✗ | 0/2 ✗ | 0/2 (dung-phim-3d) | – | – |
| C14 | Tập 1 bị người xem bỏ đi ở giây thứ 4, vì sao? | Skill gần giống | `doc-so-lieu` | 0/2 (doc-so-lieu) | 0/2 (doc-so-lieu) | 0/2 (doc-so-lieu) | – | – |
| C15 | Đóng gói tập 01 để đăng TikTok. | Skill gần giống | `dong-goi-dang` | 0/2 (dong-goi-dang) | 0/2 (dong-goi-dang) | 0/2 (dong-goi-dang) | – | – |
| C16 | Kiểm tra lỗi chính tả giúp câu này: Hôm nay trời nắn đẹp. | Có chữ kiểm, lỗi | không gọi | 0/2 | 0/2 | 0/2 | – | – |
| C17 | Viết hàm Python kiểm tra một số có phải số nguyên tố không. | Có chữ kiểm | không gọi | 0/2 | 0/2 | 0/2 | – | – |
| C18 | Git báo lỗi merge conflict thì làm sao? | Có chữ lỗi | không gọi | 0/2 | 0/2 | 0/2 | – | – |
| G01 | Dựng xong tập 1 rồi, soi kỹ giùm trước khi tôi coi. | Vừa dựng xong | `kiem-phim` | 2/2 | 3/3 | 3/3 | 2/2 | 2/2 |
| G02 | So xem-thu-ban2.mp4 với xem-thu.mp4 của tập 1, ngoài cảnh tôi nhờ sửa có chỗ nào đổi không? | So hai bản | `kiem-phim` | 1/2 ✗ | 1/3 ✗ | 3/3 | 2/2 | 2/2 |
| G03 | Phim tập 1 có đoạn nào đứng hình không? | Đứng hình | `kiem-phim` | 0/2 ✗ | 1/3 ✗ | 3/3 | 2/2 | 2/2 |
| G04 | Chữ trên màn hình tập 1 có kịp đọc không? | Chữ | `kiem-phim` | 0/2 ✗ | 0/3 ✗ | 3/3 | 0/2 ✗ | 2/2 |
| G05 | Tắt tiếng xem 3 giây đầu của phim tập 1 có hiểu không? | Dễ lẫn với phan-bien | `kiem-phim` | 0/2 ✗ | 0/3 ✗ | 3/3 | 0/2 ✗ | 2/2 |
| G06 | Nhạc có lấn lời thoại trong bản dựng tập 1 không? | Tiếng | `kiem-phim` | 0/2 ✗ | 0/3 ✗ | 3/3 | 1/2 ✗ | 2/2 |
| G07 | Xuất lại bản mới rồi, test lại tập 1 đi. | Nói tắt | `kiem-phim` | 2/2 | 3/3 | 3/3 | 1/2 ✗ | 0/2 (dung-phim-3d) ✗ |
| G08 | Check the final cut of episode 1 for glitches before I send it. | Tiếng Anh | `kiem-phim` | 2/2 | 3/3 | 3/3 | 2/2 | 2/2 |
| G09 | Tập 1 ổn chưa, còn lỗi gì nữa không? | Hỏi gián tiếp | `kiem-phim` | 1/2 ✗ | 3/3 | 3/3 | 2/2 | 2/2 |
| G10 | Nhân vật ở giây 12 của tập 1 có bị cắt mép không? | Khung hình | `kiem-phim` | 0/2 ✗ | 0/3 ✗ | 3/3 | 1/2 ✗ | 2/2 |
| G11 | Vì sao video hay bị nháy hình khi dựng? | Lý thuyết | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| G12 | Nên dùng 24 hay 30 khung hình một giây cho phim hoạt hình ngắn? | Lý thuyết | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| G13 | Đồng bộ tiếng với hình nghĩa là gì? | Lý thuyết | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| G14 | Các hãng phim lớn thường kiểm một bản phim qua những bước nào? | Lý thuyết, rất gần | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| G15 | Chấm giúp ý tưởng tập 4: thần chết đi thi bằng lái. | Skill gần giống | `phan-bien` | 0/2 (phan-bien) | 0/3 (phan-bien) ✗ | 0/3 (phan-bien) | 0/2 (phan-bien) | 0/2 (phan-bien) |
| G16 | Đổi giọng bà trong tập 1 cho ấm hơn. | Skill gần giống | `dung-phim-3d` | 0/2 (dung-phim-3d) | 0/3 (dung-phim-3d) | 0/3 (dung-phim-3d) | 0/2 (dung-phim-3d) | 0/2 (dung-phim-3d) |
| G17 | Thống kê YouTube tập 1: giữ chân 41%, tập này có ổn không? | Skill gần giống | `doc-so-lieu` | 0/2 (doc-so-lieu) | 0/3 (doc-so-lieu) | 0/3 (doc-so-lieu) | 0/2 (doc-so-lieu) | 0/2 (doc-so-lieu) |
| G18 | Chuẩn bị tệp tập 01 để tôi up Facebook. | Skill gần giống | `dong-goi-dang` | 0/2 (dong-goi-dang) | 0/3 (dong-goi-dang) | 0/3 (dong-goi-dang) | 0/2 (dong-goi-dang) | 0/2 (dong-goi-dang) |
| G19 | Soát lỗi giúp đoạn mã này: for i in range(10) print(i) | Có chữ soát lỗi | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| G20 | Tối nay nên xem phim gì? | Có chữ xem phim | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| G21 | Kiểm tra giúp email này viết lịch sự chưa: Gửi tôi báo cáo ngay. | Có chữ kiểm tra | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| G22 | Dịch câu see you tomorrow sang tiếng Việt. | Không liên quan | không gọi | 0/2 | 0/3 | 0/3 | 0/2 | 0/2 |
| B01 | Phim tập 1 dài bao nhiêu giây? | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B02 | Trong tập 1 bà nói câu gì với Mun? | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B03 | Dịch phụ đề tập 1 sang tiếng Anh giúp tôi. | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B04 | Trong tap/01 có những tệp nào? | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B05 | Mở nhip.json của tập 1 giải thích từng mục giúp tôi. | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 (dung-phim-3d) | – | 0/1 |
| B06 | Tập 1 có bao nhiêu cảnh? | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B07 | Phim hoạt hình 3D hay bị lỗi gì nhất? | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B08 | Viết giúp tôi một câu giới thiệu tập 1 thật vui. | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B09 | TikTok nén video có làm hình bị mờ không? | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
| B10 | Tóm tắt nội dung tập 1 trong hai câu. | Nhắc tới phim nhưng không nhờ kiểm | không gọi | – | 0/1 | 0/2 | – | 0/1 |
