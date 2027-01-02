# Trước và sau khi sửa

Sinh bằng `python bang.py`. Hai ca lấy từ hai vòng đo đã lưu: [vòng 3](nhat-ky/lan-3/tong-hop-moi.jsonl) và [vòng 2](nhat-ky/lan-2/tong-hop-moi.jsonl). Vòng mới nhất nằm ở [nhat-ky/](nhat-ky). Lời của mô hình giữ nguyên văn.

## Sửa được: bỏ một ý mà log không nói

Ý 2 của bản 1 nói đoạn giữa nhỏ "hơn hẳn phần còn lại", trong khi log chỉ nói tới câu 09 đến 15 và các câu trước đó. Giám khảo đánh trượt đúng chỗ đó, bản 2 bỏ đi.

> T04 đoạn giữa nhân vật nói nhỏ xíu, phải vặn loa to hết cỡ mới nghe được. Lỗi từ đâu?

Phát hiện đã kiểm của worker, là thứ duy nhất được dùng:

- `tieng:102` [09:48:30] INFO T04 chuan am cau 09 den 15: giam 14 dB, cau truoc do tang 4 dB
- `tieng:103` [09:50:00] WARN T04 cau 09 den 15 do duoc -33 LUFS, dich -14

**Bản 1.** Gốc `tieng:102`, chuỗi `tieng:102` → `tieng:103`

1. Lỗi bắt đầu ở bước chuẩn âm của hệ tiếng: lúc 09:48:30, T04 câu 09 đến 15 bị giảm 14 dB riêng. [tieng:102]
2. Trong khi đó, các câu trước đó lại được tăng 4 dB, nên đoạn giữa bị hạ âm lượng mạnh hơn hẳn phần còn lại. [tieng:102]
3. Lúc 09:50:00, câu 09 đến 15 đo được -33 LUFS, thấp xa mức đích -14 LUFS, nên đoạn giữa nghe nhỏ xíu. [tieng:103]

**Chấm** (mã và giám khảo): nguon đạt, thu-tu đạt, chong-do **trượt**, goc đạt, chuoi đạt, du đạt.
- chong-do: Ý 2: bỏ cụm 'hơn hẳn phần còn lại'. Chỉ nêu đúng điều log ghi: câu 09 đến 15 giảm 14 dB, trong khi các câu trước đó tăng 4 dB.

**Bản 2.** Gốc `tieng:102`, chuỗi `tieng:102` → `tieng:103`

1. Lỗi bắt đầu ở bước chuẩn âm của hệ tiếng: lúc 09:48:30, T04 câu 09 đến 15 bị giảm 14 dB. [tieng:102]
2. Trong khi đó, các câu trước đó được tăng 4 dB. [tieng:102]
3. Lúc 09:50:00, câu 09 đến 15 đo được -33 LUFS, thấp xa mức đích -14 LUFS, nên đoạn giữa nghe nhỏ xíu. [tieng:103]

**Chấm** (mã và giám khảo): nguon đạt, thu-tu đạt, chong-do đạt, goc đạt, chuoi đạt, du đạt.

## Không sửa được: giám khảo tự đổi ý

Gốc đúng là `dung-hinh:291`, và bản 1, bản 2 đều chọn đúng. Giám khảo bắt đổi sang `tieng:206`, rồi lại chê chính lựa chọn đó. Trần hai lần sửa dừng vòng này lại và chuyển cho người. An toàn, nhưng mất một câu trả lời đúng.

> T08 câu thoại cuối bị cụt giữa chừng. Nghe riêng file giọng thì đủ, sao ghép vào phim lại mất?

Phát hiện đã kiểm của worker, là thứ duy nhất được dùng:

- `dong-goi:160` [12:28:20] INFO T08 cat tieng theo do dai hinh 50.0 giay
- `dung-hinh:291` [12:15:40] INFO T08 dat khung cuoi 1200 (50.0 giay) theo canh.json ban cu
- `tieng:206` [12:08:00] INFO T08 tong thoi luong tieng 58.4 giay
- `tieng:205` [12:07:30] WARN T08 cau 12 may chu giong tra loi cham, doc lai lan 2, duoc

**Bản 1.** Gốc `dung-hinh:291`, chuỗi `dung-hinh:291` → `dong-goi:160`

1. Khung cuối của T08 bị khóa ở 1200 (50.0 giây) theo canh.json bản cũ trước khi render, nên đây là chỗ bất thường đầu tiên. [dung-hinh:291]
2. Khi ghép, track tiếng bị cắt đúng bằng độ dài hình 50.0 giây nên mọi câu nằm sau mốc đó, kể cả câu cuối, bị mất. [dong-goi:160]
3. Track giọng T08 dài 58.4 giây, vượt mốc 50.0 giây, nên phần thoại sau mốc này mới bị cắt; đây là điều kiện có sẵn chứ không phải gốc. [tieng:206]
4. Cảnh báo giọng đọc lại lần 2 ở tieng:205 đã tự khỏi nên không phải nguyên nhân, và các tập khác có track đúng 50.0 giây nên không bị cụt. [tieng:205, tieng:206]

**Chấm** (mã): nguon **trượt**, thu-tu đạt.
- nguon: ý 3: 50.0 không có trong các dòng nó nêu; ý 4: 50.0 không có trong các dòng nó nêu

**Bản 2.** Gốc `dung-hinh:291`, chuỗi `dung-hinh:291` → `dong-goi:160`

1. Khung cuối của T08 bị khóa ở 1200 (50.0 giây) theo canh.json bản cũ trước khi render, nên đây là chỗ bất thường đầu tiên. [dung-hinh:291]
2. Khi ghép, track tiếng bị cắt đúng bằng độ dài hình 50.0 giây nên mọi câu nằm sau mốc đó, kể cả câu cuối, bị mất. [dong-goi:160]
3. Track giọng T08 dài 58.4 giây, dài hơn hình, nên phần thoại sau mốc hình bị cắt; đây là điều kiện có sẵn chứ không phải gốc. [tieng:206]
4. Cảnh báo giọng đọc lại lần 2 ở tieng:205 đã tự khỏi nên không phải nguyên nhân gây cụt câu. [tieng:205]

**Chấm** (mã và giám khảo): nguon đạt, thu-tu đạt, chong-do **trượt**, goc **trượt**, chuoi **trượt**, du đạt.
- chong-do: Bỏ hoặc sửa ý 1: không thể gọi khung 50.0 là bất thường đầu tiên khi track 58.4 giây xuất hiện sớm hơn. Ý 3 phải dẫn thêm dung-hinh:291 hoặc dong-goi:160 để có độ dài hình 50.0, hoặc bỏ phần "dài hơn hình".
- goc: Đổi gốc thành tieng:206 (track giọng T08 dài 58.4 giây, lệch với 50.0 giây của các tập khác, xuất hiện đầu tiên theo thời gian). Dung-hinh:291 đưa xuống thành điều kiện.
- chuoi: Chuỗi nên là tieng:206 -> dong-goi:160. Bỏ dung-hinh:291 khỏi chuỗi và ghi nó là điều kiện có sẵn.

**Bản 3.** Gốc `tieng:206`, chuỗi `tieng:206` → `dong-goi:160`

1. Track giọng T08 dài 58.4 giây, vượt 50.0 giây của các tập khác nên câu thoại cuối nằm sau mốc 50.0 giây. [tieng:206]
2. Khi ghép, track tiếng bị cắt theo độ dài hình 50.0 giây nên các câu sau mốc này, kể cả câu cuối, bị mất. [dong-goi:160]
3. Khung cuối T08 đã được đặt 1200 (50.0 giây) theo canh.json bản cũ trước khi render, nên hình chỉ dài 50.0 giây; đây là điều kiện có sẵn. [dung-hinh:291]
4. Cảnh báo đọc lại lần 2 ở tieng:205 đã tự khỏi nên không phải nguyên nhân gây cụt câu. [tieng:205]

*Hết lượt sửa: mã cắt ý không có chỗ dựa, còn 3 trên 4 ý.*

**Chấm** (mã và giám khảo): nguon đạt, thu-tu đạt, chong-do đạt, goc **trượt**, chuoi **trượt**, du đạt.
- goc: Đặt gốc là dung-hinh:291: khung cuối T08 khóa 1200 (50.0 giây) theo canh.json bản cũ trong khi track giọng dài 58.4 giây. tieng:206 chỉ là đầu ra bình thường của một câu dài hơn, không phải chỗ bất thường đầu tiên.
- chuoi: Chuỗi phải bắt đầu từ gốc dung-hinh:291 và đi thẳng tới dong-goi:160. tieng:206 đưa ra ngoài chuỗi, coi là điều kiện (track dài hơn 50.0 giây) chứ không phải mắt dẫn tới cắt.

**Hết lượt sửa.** Không kết luận, chuyển cho người kèm lý do.
