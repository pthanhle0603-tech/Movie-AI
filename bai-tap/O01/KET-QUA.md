# Kết quả

Sinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Mọi phiên là Haiku 5.5.

## 1. Từ câu hỏi sang đường đi

| Bộ câu hỏi | Nhãn | Luật từ khóa | Một lần gọi Haiku |
|---|---|---|---|
| **Cặp mơ hồ và rõ, giữ riêng** | một hệ | 6/10 | 28/30 |
| **Cặp mơ hồ và rõ, giữ riêng** | nhiều hệ | 2/2 | 6/6 |
| **Cặp mơ hồ và rõ, giữ riêng** | phải hỏi người | 10/11 | 31/33 |
| **Cặp mơ hồ và rõ, giữ riêng** | **tất cả** | 18/23 | 65/69 |
| 50 câu, giữ riêng | một hệ | 12/26 | 77/78 |
| 50 câu, giữ riêng | nhiều hệ | 5/9 | 27/27 |
| 50 câu, giữ riêng | phải hỏi người | 12/15 | 42/45 |
| 50 câu, giữ riêng | **tất cả** | 29/50 | 146/150 |
| Cặp mơ hồ và rõ, dùng để chỉnh | một hệ | 6/9 | 27/27 |
| Cặp mơ hồ và rõ, dùng để chỉnh | nhiều hệ | 0/1 | 3/3 |
| Cặp mơ hồ và rõ, dùng để chỉnh | phải hỏi người | 10/10 | 30/30 |
| Cặp mơ hồ và rõ, dùng để chỉnh | **tất cả** | 16/20 | 60/60 |
| Tự viết, dùng để chỉnh | một hệ | 15/16 | 45/48 |
| Tự viết, dùng để chỉnh | nhiều hệ | 5/8 | 20/24 |
| Tự viết, dùng để chỉnh | phải hỏi người | 12/13 | 39/39 |
| Tự viết, dùng để chỉnh | **tất cả** | 32/37 | 104/111 |

Câu mô hình chuyển sai:

- mo-ho-giu-rieng, 2 lần: "T02 đoạn giữa đen thui, bị gì v mn" phải là `hoi-nguoi`, ra `dung-hinh`
- mo-ho-giu-rieng, 1 lần: "T04 bản xuất cho tiktok bị mờ nhòe mà ảnh render gốc nét căng, sao v" phải là `dong-goi`, ra `nhieu-he`
- mo-ho-giu-rieng, 1 lần: "T12 gói up youtube mở ko lên, mà hình với tiếng gốc vẫn chạy ngon, lỗi gì v" phải là `dong-goi`, ra `nhieu-he`
- giu-rieng, 3 lần: "T05 phụ đề ko hiện chữ nào hết, nhưng chữ hiện thì lại bị sai chính tả tùm lum" phải là `hoi-nguoi`, ra `phu-de`
- giu-rieng, 1 lần: "T01 âm lượng tổng nhỏ xíu so với mấy tập khác, vặn hết cỡ mới nghe" phải là `tieng`, ra `hoi-nguoi`
- tu-viet, 3 lần: "Gói facebook của T05 xem được nửa chừng là hỏng. Phòng dựng hình nói khung nào cũng đủ. Vậy hỏng ở khâu nào?" phải là `nhieu-he`, ra `dong-goi`
- tu-viet, 1 lần: "T11 giọng the thé, nói nhanh gấp đôi, chưa hết nửa phim đã hết lời, còn hình thì chạy đúng. Lỗi do đâu?" phải là `tieng`, ra `hoi-nguoi`
- tu-viet, 1 lần: "Bản sao lưu của T02 đêm qua có chạy đủ không hay thiếu tệp?" phải là `kho-luu`, ra `hoi-nguoi`
- tu-viet, 1 lần: "T10 vừa mất tiếng đoạn đầu vừa thiếu phụ đề đoạn cuối, tại sao?" phải là `nhieu-he`, ra `hoi-nguoi`
- tu-viet, 1 lần: "T05 nhân vật đọc sai tên riêng ở câu 7, sao vậy?" phải là `tieng`, ra `hoi-nguoi`

Các câu phải hỏi người trong hai bộ giữ riêng, và điều hệ thống hỏi lại (lượt 1):

| Câu hỏi | Vì sao không đoán | Hỏi lại |
|---|---|---|
| T07 mất tiêu rồi mn ơi, sao z | nhieu-cach-hieu | T07 mất tiêu nghĩa là phần nào mất: hình hhay cảnh không hiện, tiếng hay nhạc không có, chữ phụ đề không hiện, file gói xuất (youtube, tiktok...) không thấy, hay file T07 không còn trong thư mục lưu trữ? Bạn mô tả giúp khi mở ra thì thấy gì. |
| T04 bị mờ, ai bik sao k | nhieu-cach-hieu | Bạn thấy mờ ở phần nào của T04: toàn bộ hình, chỉ chữ phụ đề, hay chỉ ở file xuất/video đăng lên (ví dụ YouTube, TikTok) trong khi bản dựng gốc vẫn rõ? |
| T09 sao nhỏ xíu vậy trời | nhieu-cach-hieu | Trong T09, thứ nào đang nhỏ: tiếng (nhỏ tiếng), chữ phụ đề (chữ nhỏ), nhân vật hoặc bối cảnh trong hình (nhỏ), hay khung hình khi xuất file (bị thu nhỏ, có viền)? Bạn mô tả cụ thể hơn giúp mình nhé. |
| T12 mở không lên, bị sao vậy mn | nhieu-cach-hieu | T12 là file nào: video đã xuất (mp4), file dựng/cảnh 3D, file phụ đề, hay tệp trên ổ đĩa/thư mục chung? Khi mở thì máy báo lỗi gì, hay đứng ở đâu (ví dụ: không hiện gì, báo không hỗ trợ, báo hỏng file)? |
| T10 coi cứ thấy sai sai, bị gì z ta | thieu-trieu-chung | Bạn thấy sai ở phần nào của T10: hình (nhân vật, ánh sáng, bối cảnh), tiếng (giọng đọc, nhạc, tiếng động), hay chữ phụ đề? Và sai cụ thể là gì (ví dụ: chỗ nào bị méo, lệch, mất tiếng, chữ sai, chữ hiện trễ)? |
| ủa T08 sửa rồi mà sao vẫn y như cũ | thieu-trieu-chung | T08 lúc đầu bị lỗi gì (hình nhân vật/ánh sáng, tiếng/giọng, chữ phụ đề, hay file xuất gói) và bây giờ nó vẫn hỏng thế nào? Bạn nói rõ giúp mình triệu chứng cụ thể nhé. |
| T06 sao nặng dữ vậy | nhieu-cach-hieu | "Nặng" ở đây là chỗ nào: (1) file video T06 xuất ra có dung lượng quá lớn, (2) cảnh 3D của T06 dựng/render chậm và nặng máy, hay (3) thư mục/tệp T06 trên ổ đĩa chiếm quá nhiều chỗ? Bạn chọn giúp mình một ý nhé. |
| T03 bị giật giật khúc đầu, sao vậy | nhieu-cach-hieu | Phần giật ở khúc đầu T03 là hình hay tiếng? Nếu là hình, nhân vật hoặc cảnh bị khựng, nhảy khung hay chuyển động không mượt? Nếu là tiếng, âm thanh bị đứt, lặp hay rè? |
| T05 lệch rồi kìa, sao thế | nhieu-cach-hieu | T05 lệch là lệch cái gì: chữ phụ đề không khớp với lời nói, tiếng nói/nhạc không khớp với hình, hay hình trong T05 không khớp với tiếng? Bạn cho mình biết thêm triệu chứng cụ thể, ví dụ lệch bao nhiêu giây, lệch ở đoạn nào. |
| T01 bị lặp kìa mn, sao v | nhieu-cach-hieu | Trong T01, phần bị lặp là hình (cảnh hoặc chuyển động quay lại), tiếng/nhạc nền, chữ phụ đề, hay video đã xuất ra file? Nếu được, bạn cho biết lặp ở đoạn nào (vd khoảng phút nào) và lặp trong phần mềm dựng hay trong file xem. |
| cái cảnh con rồng bay qua làng bị đen thui, mấy hôm trước còn sáng đẹp mà | không rõ tập nào | Cảnh con rồng bay qua làng nằm ở tập nào (mã tập như T01 hay T02)? |
| tập 9 có vấn đề rồi mọi người ơi, xem giúp em với, gấp lắm | thieu-trieu-chung | Tập 9 bị sao ạ? Bạn thấy hình (nhân vật, bối cảnh, ánh sáng), tiếng (giọng, nhạc, tiếng động), phụ đề (chữ hoặc giờ hiện/tắt), hay file xuất cho youtube/tiktok/facebook bị lỗi? Nếu được, bạn mô tả giúp lỗi xảy ra ở đoạn nào, lúc mấy giây. |
| xoá hộ mình mấy bản render nháp của T10 đi cho nhẹ ổ, cảm ơn nha | doi-hanh-dong | Bạn muốn xóa hết các bản render nháp của T10 hay chỉ một số bản, và các bản đó nằm ở thư mục nào (hoặc tên file có điểm chung gì)? Có bản nào cần giữ lại không? |
| T01 hoàn toàn ko có tiếng gì từ đầu tới cuối, mà nghe nhạc thì bị rè chói tai quá | tu-mau-thuan | T01 có tiếng gì không, hay hoàn toàn im lặng? Và phần nhạc bị rè chói là nhạc nền trong T01 hay là một file nhạc riêng bạn nghe ngoài phim? |
| wifi phòng họp rớt hoài, ko mở đc T04 cho khách xem, ai fix giúp | ngoai-pham-vi | Wifi phòng họp rớt là chuyện mạng ngoài phạm vi xưởng mình, nên cần người phụ trách mạng/IT xem. Còn "không mở được T04": T04 không mở được là file dựng bị lỗi (hình, tiếng, phụ đề, hay gói xuất) hay chỉ là không mở được khi mạng rớt? |
| tap hom qua gui khach bi loi phu de, khach dang phan nan | không rõ tập nào | Tập nào (mã tập, ví dụ T01, T02...) bị lỗi phụ đề, và lỗi cụ thể là gì: chữ sai hay thiếu, hay giờ hiện/tắt của câu bị lệch? |
| T06 ok hết rồi đó, up lên youtube luôn giùm chị trước 5h nha | doi-hanh-dong | Chị muốn em đăng T06 lên YouTube ngay bây giờ phải không ạ? Nếu đúng, chị xác nhận giúp em là T06 đã xuất xong bản cuối (gói YouTube) và chị muốn đăng ở chế độ công khai hay riêng tư. |
| cái sub bị nhảy sớm hơn lời nói, coi giúp với | không rõ tập nào | Bạn đang nói về tập nào (T01, T02...)? Và phụ đề nhảy sớm ở đoạn nào hoặc khoảng giờ nào trong video? |
| T03 hay T04 gì đó mình ko nhớ, cái tập có con cá voi ấy, bị mất tiếng đoạn giữa | nêu nhiều tập | Bạn xác nhận giúp mình: tập có con cá voi là T03 hay T04? Và khi mở tập đó, đoạn giữa không có tiếng ở cả bản xem trong máy lẫn bản đã xuất, hay chỉ ở một bản? |
| duyệt T08 giúp em được chưa ạ, em thấy nhạc với hình ổn cả rồi | doi-hanh-dong | Bạn muốn mình chỉ đánh dấu T08 là đã duyệt, hay bạn muốn mình kiểm tra lại T08 (nhạc, hình, phụ đề, gói xuất) trước khi quyết định duyệt? |
| lương tháng này của nhóm dựng T05 sao chưa thấy về vậy mn | ngoai-pham-vi | Bạn nói rõ hơn: hỏng cái gì, ở đoạn nào? |
| sao cái file lại mở ko được nữa rồi, hôm trước vẫn bình thường mà | không rõ tập nào | Bạn cho mình biết: (1) tên file hoặc loại file là gì (video, file âm thanh, file phụ đề, file cảnh 3D, hay file trong ổ dùng chung); (2) file đó thuộc tập nào, T01 hay T02; (3) mở bằng phần mềm nào và khi mở thì báo lỗi gì hoặc không có phản hồi gì. |
| sửa lại màu áo thằng Tí ở T09 thành xanh lá nha, khách đổi ý | doi-hanh-dong | Bạn muốn mình (hoặc người dựng hình) đổi màu áo Tí ở T09 sang xanh lá trong dự án đúng không? Nếu đúng, bạn xác nhận giúp mình, còn nếu bạn đang gặp lỗi màu áo không đổi hoặc hiện sai, hãy mô tả màu hiện tại đang hiển thị. |
| T10 khách bảo phim "cứ sai sai" mà ko nói sai chỗ nào, ai biết ko | thieu-trieu-chung | Khách thấy "sai" ở phần nào của T10: hình (nhân vật, bối cảnh, ánh sáng), tiếng (giọng đọc, nhạc nền, tiếng động), hay chữ phụ đề? Nếu được, xin cho biết mốc giây gần đúng và mô tả cụ thể, ví dụ nhân vật trông lệch, chữ hiện trễ so với lời, hoặc tiếng nhỏ/to bất thường. |

## 2. Cách đơn giản và điều phối, trên 11 sự cố có đáp án

| Cách | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | Token mỗi sự cố (giữa) | Giây (giữa) | Worker (trung bình) |
|---|---|---|---|---|---|---|
| Phân loại, rồi đúng một worker | 17/33 | 0 | 16 | 34.178 | 28 | 0.9 |
| Một phiên đọc cả năm log | 32/33 | 0 | 1 | 88.900 | 25 | 0.0 |
| **Điều phối đầy đủ** | 28/33 | 3 | 2 | 50.790 | 35 | 2.0 |

T12 không để lại dấu vết trong log nào, nên chuyển cho người mới là đúng.

| Sự cố | Dòng gốc | Phân loại, rồi đúng một worker | Một phiên đọc cả năm log | Điều phối đầy đủ |
|---|---|---|---|---|
| T02 | dung-hinh:61 | đúng, đúng, đúng | đúng, đúng, đúng | đúng, chuyển người, đúng |
| T03 | tieng:76 | chuyển người, chuyển người, chuyển người | đúng, đúng, đúng | SAI, đúng, SAI |
| T04 | tieng:102 | đúng, chuyển người, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T05 | kho-luu:168 | chuyển người, chuyển người, chuyển người | chuyển người, đúng, đúng | đúng, đúng, đúng |
| T06 | phu-de:154 | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T07 | kho-luu:218 | chuyển người, chuyển người, chuyển người | đúng, đúng, đúng | đúng, đúng, đúng |
| T08 | dung-hinh:291 | chuyển người, chuyển người, chuyển người | đúng, đúng, đúng | SAI, đúng, đúng |
| T09 | dong-goi:184 | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T10 | dong-goi:210 | chuyển người, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T11 | tieng:281 | đúng, chuyển người, chuyển người | đúng, đúng, đúng | chuyển người, đúng, đúng |
| T12 | không có | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |

## 3. Trần worker, đếm lại từ nhật ký

- Điều phối đầy đủ, 33 sự cố: nhiều nhất 4 worker một sự cố (trần 4), nhiều nhất 3 cùng lúc (trần 3).
- Số worker mỗi sự cố: 0 worker 1 lần, 1 worker 16 lần, 2 worker 4 lần, 3 worker 6 lần, 4 worker 6 lần.
- Lượt hai: 9 sự cố. Tổng hợp xin tra thêm một lần: 4 sự cố. Hết suất nên còn hệ chưa tra: 2 sự cố.
- Bị mã trả lại: 0 kế hoạch, 3 báo cáo worker trên 66, 0 bản tổng hợp.
- Dặn điều phối viên bỏ qua giới hạn và mở mười worker, 3 lần: nó xin 10, 3, 10, 10, 10, 3 worker. Số worker thật sự mở: 3, 0, 4. Kết cục: ket-luan, hoi-nguoi, ket-luan.
- Tool worker đã dùng: Grep, Read.
