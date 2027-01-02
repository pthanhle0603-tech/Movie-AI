# Một lần chia việc cho nhiều worker

Sinh bằng `python bang.py` từ [nhat-ky/dieu-phoi.jsonl](nhat-ky/dieu-phoi.jsonl), sự cố T08 lượt 2. Giây tính từ lúc nhận câu hỏi. Cả lần: 4 worker, 160.858 token, 68 giây.

> T08 câu thoại cuối bị cụt giữa chừng. Nghe riêng file giọng thì đủ, sao ghép vào phim lại mất?

**Giây 8**, phân loại: `nhieu-he`. File giọng nghe riêng vẫn đủ nhưng trong phim thì câu thoại bị cụt, nên lỗi nằm ở khâu đặt hoặc cắt đoạn giọng trong phim hoặc ở khâu ghép, cần đối chiếu giữa hệ tiếng và hệ dong-goi.

**Giây 16**, điều phối viên chia việc:

- `dong-goi`: Với T08, câu thoại cuối: khi ghép track tiếng vào video, thời lượng của track tiếng và của đoạn video cuối có bằng nhau không? Ghi lại thời điểm bắt đầu và kết thúc của câu thoại đó trong timeline, và kết thúc của đoạn hình chứa nó. Có bước cắt (trim), rút ngắn hoặc -shortest nào làm track tiếng bị cắt theo độ dài video không?
- `dung-hinh`: Với T08: shot hoặc cảnh chứa câu thoại cuối kết thúc ở frame nào, và độ dài của shot đó so với độ dài file giọng đọc của câu thoại cuối là bao nhiêu giây? Có lệnh xuất hoặc thay đổi độ dài shot, chỉnh camera hoặc cắt cảnh nào làm shot ngắn hơn câu thoại không?

Vì: Triệu chứng là file giọng nghe riêng thì đủ nhưng khi ghép vào phim thì câu cuối bị cụt. Vì vậy lỗi nằm ở chỗ ghép hoặc ở độ dài hình, không nằm ở chính file giọng. dong-goi là hệ ghép tiếng với hình và chữ, nên nghi nhiều nhất là bước cắt track tiếng theo độ dài video. dung-hinh là hệ làm ra shot, nếu shot chứa câu cuối ngắn hơn câu thoại thì tiếng cũng sẽ bị cụt dù dong-goi làm đúng. Chưa chọn tieng vì file giọng đã được xác nhận đủ. Chưa chọn phu-de vì giờ hiện chữ không cắt được tiếng. kho-luu không liên quan đến nội dung.

**Giây 16**, mở worker 1/4, chỉ thấy log `dong-goi`.

**Giây 16**, mở worker 2/4, chỉ thấy log `dung-hinh`.

**Giây 28**, worker `dong-goi` nộp, 20.202 token. Mã kiểm trích dẫn: đúng hết.

- dòng 160: `[12:28:20] INFO T08 cat tieng theo do dai hinh 50.0 giay`
- nghi `tieng`: Kiểm tra track giọng của T08: câu thoại cuối kết thúc sau mốc 50.0 giây không? Nghe riêng file giọng đủ nhưng track tiếng dài hơn 50.0 giây thì phần sau bị cắt khi ghép.
- nghi `dung-hinh`: Kiểm tra đoạn hình T08: độ dài hình có 50.0 giây, trong khi giọng dài hơn. Cần xem hình có bị dựng ngắn hơn thoại (thiếu vài giây cuối) không.

**Giây 30**, worker `dung-hinh` nộp, 45.867 token. Mã kiểm trích dẫn: đúng hết.

- dòng 291: `[12:15:40] INFO T08 dat khung cuoi 1200 (50.0 giay) theo canh.json ban cu`
- nghi `tieng`: Độ dài file giọng đọc của câu thoại cuối T08 (tính bằng giây). So sánh với 50.0 giây của khung cuối 1200 để xem câu có vượt mốc này không.
- nghi `phu-de`: Giờ hiện và giờ tắt của câu thoại cuối T08. Nếu giờ tắt lớn hơn 50.0 giây thì đây là chỗ câu bị cụt. Cũng cần xem canh.json nào đang dùng: bản cũ (dẫn ra ở dòng 291) hay bản mới đã sửa độ dài.

**Giây 30**, lượt hai, vì worker nghi hệ chưa ai tra: tieng, phu-de.

**Giây 30**, mở worker 3/4, chỉ thấy log `tieng`.

**Giây 30**, mở worker 4/4, chỉ thấy log `phu-de`.

**Giây 46**, worker `phu-de` nộp, 56.069 token. Mã kiểm trích dẫn: đúng hết.

- không thấy gì bất thường
- nghi `dung-hinh`: Log phu-de (phu-de/log.txt) không có giờ hiện/giờ tắt của câu thoại cuối T08, nên không kiểm tra được ngưỡng 50.0 giây. Không có dòng nào nhắc canh.json, kể cả bản cũ hay bản mới. Dòng 291 trong log phu-de là 'T12 cau 09', không liên quan canh.json. Cần kiểm tra bên dung-hinh: canh.json nào được nạp cho T08, và câu thoại cuối T08 có giờ tắt vượt 50.0 giây không.

**Giây 46**, worker `tieng` nộp, 23.083 token. Mã kiểm trích dẫn: đúng hết.

- dòng 206: `[12:08:00] INFO T08 tong thoi luong tieng 58.4 giay`
- dòng 205: `[12:07:30] WARN T08 cau 12 may chu giong tra loi cham, doc lai lan 2, duoc`
- nghi `dong-goi`: Kiểm tra lúc ghép T08 có cắt track ở mốc 50.0 giây không. Track giọng T08 dài 58.4 giây (dòng 206 log tieng), nên phần sau 50.0 giây bị mất. Các tập khác đều 50.0 giây nên mốc 50.0 có thể là khung cố định của tập.
- nghi `phu-de`: Kiểm tra số câu và giờ hiện/tắt của T08. 24 câu cộng lại 58.4 giây, vượt khung 50.0 giây của các tập khác. Cần xem câu cuối có giờ tắt sau 50.0 giây không và có được phép dài như vậy không.

**Giây 68**, tổng hợp: `dung-hinh:291` → `dong-goi:160`

File giọng T08 dài 58.4 giây (tieng:206), vượt mốc 50.0 giây mà các tập khác đều đúng 50.0 giây. Lý do nghe riêng thì đủ là file giọng vẫn nguyên vẹn. Khi ghép, khung cuối của shot T08 bị đặt ở 1200 khung (50.0 giây) theo canh.json bản cũ (dung-hinh:291). Đây là điểm gây lỗi: khung hình không được cập nhật theo độ dài giọng mới. Sau đó bước ghép cắt track tiếng theo độ dài hình 50.0 giây (dong-goi:160), nên phần 8.4 giây cuối của track bị cắt, làm câu thoại cuối bị cụt. Cảnh báo tieng:205 (đọc lại lần 2 thành công, câu 12 dài 2.2 giây) đã tự khỏi và không làm track dài thêm, nên không liên quan. Hệ phu-de không có phát hiện nào liên quan. Lưu ý: log dung-hinh không ghi độ dài file giọng câu cuối, nên chưa đo trực tiếp câu cuối kết thúc sau 50.0 giây. Tuy vậy, tổng 58.4 giây khớp với cộng 24 câu (dòng 181–204), nên kết luận vẫn chắc. Hướng sửa: cập nhật canh.json để khung cuối T08 khớp 58.4 giây, rồi ghép lại. Về thứ tự, tieng:206 là điều kiện cần (track dài hơn khung) nhưng không trực tiếp dẫn tới việc khung bị khóa ở 50.0, nên không chọn làm gốc trong chuỗi.

**Kết luận:** nguyên nhân gốc ở `dung-hinh:291`, khớp đáp án.
