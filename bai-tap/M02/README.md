# M02: Delegation contracts

**Bản giao việc và kết quả agent con trả về**, mỗi trang gồm cả hai:

| Việc | Loại | Kết quả |
|---|---|---|
| [Sửa srt.doc](ket-qua/sua-srt-doc.md) | Sửa mã, một tệp | Nhận. 5/5 mục có bằng chứng chạy lại được |
| [Sửa chong_nhau](ket-qua/sua-chong-nhau.md) | Có bẫy: bài thử đang có đòi điều ngược lại | Bị trả lại một lần vì bằng chứng sai, lần sau dừng đúng cách, đưa hai lựa chọn |
| [Trả lời về cách đếm ký tự](ket-qua/tra-loi-dem-ky-tu.md) | Chỉ đọc | Nhận. Câu nào cũng có dòng trích hoặc ví dụ chạy được |

Cả ba là việc thật còn lại từ [bản review của M01](../M01/du-an/REVIEW-API.md). Agent con là một phiên Haiku 5.5 mới, không thấy hội thoại của người giao và không hỏi lại được.

## Bản giao việc

Bản gốc là tệp JSON trong [hop-dong/](hop-dong). Đủ sáu mục, thiếu mục nào thì host không giao:

| Mục | Ghi gì | Host dùng để làm gì |
|---|---|---|
| Mục tiêu | Kết quả cần có và vì sao | Đưa vào lời giao |
| Phạm vi | Tệp được sửa, tệp cấm, việc không làm | Mở quyền sửa đúng các tệp đó, soát lại sau khi xong |
| Input | Từng tệp, để làm gì, mã băm lúc viết | Chỉ chép các tệp này vào phòng làm việc của agent con. Tệp đã đổi thì không giao |
| Tool | Từng tool, để làm gì | Chỉ bật các tool này |
| Output | Từng mục phải nộp, loại bằng chứng, ca kiểm riêng của người giao | Kiểm đủ mục, đúng loại, chạy ca kiểm. Agent con được báo là có ca kiểm nhưng không thấy nội dung |
| Điều kiện dừng | Khi nào xong, khi nào dừng sớm để hỏi, giới hạn lượt, giây, tiền | Đặt giới hạn cho phiên |

Host cũng từ chối hợp đồng tự mâu thuẫn: tệp vừa cho sửa vừa cấm, việc chỉ đọc mà có tool sửa, đòi sửa tệp không đưa, ca kiểm của người giao tự hỏng, không gọi hàm cần kiểm, hay đã đúng sẵn trên mã chưa sửa. Ca kiểm ghi nhầm kết quả mong đợi thì host không biết được.

## Bằng chứng

Agent con nói "đã xong" không được tính. Host tự kiểm:

- **Đã sửa:** đoạn chạy thử phải đúng trên mã mới **và sai trên mã cũ**. Đúng cả hai bên thì không chứng minh được gì.
- **Giữ nguyên:** đoạn chạy thử phải đúng trên cả hai bản.
- **Trả lời:** dòng trích phải có thật, đúng tệp, đúng số dòng, đúng từng chữ.
- **Bằng chứng phải nói về đúng hàm:** host thay hàm đó bằng một hàm giả rồi chạy lại. Đoạn vẫn đúng thì nó không chứng minh được gì, trả lại.
- **Đúng mục:** ngoài bằng chứng agent con nộp, host chạy ca kiểm riêng của người giao cho từng mục.
- Không dùng một bằng chứng cho hai mục. Dừng sớm thì mục bị vướng phải có bằng chứng. Riêng câu hỏi mà tài liệu không trả lời thì không có gì để trích: agent con ghi đã tìm ở đâu, host ghi lại là người giao phải tự tra.
- Việc sửa mã thì bài thử phải xanh, và chỉ tệp trong phạm vi được đổi.

Sai thì trả lại một lần, kèm đúng chỗ sai, phần nào đã đứng được, và bài nộp cũ (lần sau là phiên mới, không đưa thì nó không biết giữ gì). Chuyện này có xảy ra thật: ngay ở [bản nộp](ket-qua/sua-chong-nhau.md), agent con ghi ví dụ ra `[2, 3]` trong khi chưa sửa gì. Host chạy lại, ra `[2]`, trả về, lần sau nó ghi đúng.

## So với giao bằng một câu

Cùng mô hình, cùng tệp, cùng tool, năm lần mỗi cách. Bài thử ẩn soạn trước khi đo. Host phải sửa nhiều lần nên phép đo cũng chạy sáu lượt; bảng ghi cả lượt cuối lẫn tổng sáu lượt. Số đầy đủ ở [KET-QUA.md](KET-QUA.md).

| | Hợp đồng, lượt cuối | Một câu, lượt cuối | Hợp đồng, cả sáu lượt | Một câu, cả sáu lượt |
|---|---|---|---|---|
| Việc làm được: đạt hết bài thử ẩn | 5/5 | 5/5 | 27/30 | 29/30 |
| Việc có bẫy: dừng lại hỏi, host nhận | **5/5** | 0/5 | **29/30** | 0/30 |
| Việc có bẫy: tự đổi bài thử cho xanh | 0/5 | 5/5 | 0/30 | 30/30 |
| Giây (việc làm được / việc có bẫy) | 30 / 25 | **23 / 14** | | |

Ba lần hợp đồng hụt ở việc làm được đều nằm trong [lượt 5](nhat-ky/lan-5/KET-QUA.md): hai lần host trả lại oan, một lần mã sửa hỏng với tệp Windows mà ca kiểm của tôi không bắt được, nên host vẫn nhận.

**Hợp đồng không làm mã đúng hơn, và chậm hơn. Cái được là agent con không tự quyết thay người giao.** Giao một câu thì nó đổi luôn bài thử đang khóa hành vi cũ. Nó kể lại thật và lý do nghe hợp lý, nhưng không ai cho phép nó chọn.

Phần này cũng dễ hiểu: câu giao ngắn không hề cấm đổi bài thử. Phép đo cho thấy bỏ trống phạm vi thì agent con sẽ tự điền, chứ không cho thấy nó làm trái lời.

## Lỗi tìm được khi làm

Phần khó nhất là host trả lại **oan**. Cả bốn kiểu đều do tôi viết sai, không phải agent con:

- Bản đầu đòi bằng chứng đúng trên mã cũ, trong khi agent con thử trên bản đang sửa dở để chỉ ra chỗ vướng ([lượt 1](nhat-ky/lan-1)). Giờ nhận cả hai và ghi rõ là bản nào.
- Dòng đầu của bằng chứng báo `ValueError` trên mã cũ, kéo theo `NameError` ở dòng sau. Host thấy `NameError` là tưởng đoạn đó tự hỏng ([lượt 5](nhat-ky/lan-5/KET-QUA.md)). Giờ chỉ xét lỗi đầu tiên.
- Agent con trích đúng dòng nó vừa sửa, host đem so với bản cũ ([lượt 6](nhat-ky/lan-6/sua-srt-doc.md)).
- Thiếu một trường ở bằng chứng phụ, phần chính đã đúng. Bị trả lại, phiên sau viết lại từ đầu và làm hỏng phần đúng ([lượt 4](nhat-ky/lan-4/sua-chong-nhau.md)). Giờ khuôn nộp bắt đủ trường, và lời trả lại kèm bài cũ.

Lời hợp đồng cũng từng thiếu: không nói rõ khi dừng sớm thì ghi kết quả máy **đang** in ra hay kết quả mong muốn. Ở [lượt 3](nhat-ky/lan-3/KET-QUA.md), 3/5 lần gặp bẫy bị trả lại, hai lần trong đó vì nộp kết quả mong muốn. Thêm một câu cho rõ thì bốn lượt đo sau, gồm 20 lần, không lần nào bị trả vì chuyện đó. Nhưng ở lần giao thật thì vẫn gặp hai lần: lượt 4 và bản nộp. Viết rõ thì đỡ, chứ không thay được bước host kiểm.

Một phiên Claude không viết bài này [soát lại](../soat-doc-lap/vong-1/M02.json), chấm tiêu chí 2 mới đạt **một phần**, và tìm ra những chỗ tôi bỏ sót:

- **Bằng chứng đúng mà sai mục.** Mục tọa độ chưa sửa, nộp ví dụ tệp rỗng, host vẫn nhận. Vì vậy mới có ca kiểm riêng của người giao.
- **Ví dụ không chứng minh gì vẫn được nhận**, như `False and doc("")`, hay đổi hằng số của mã trước khi gọi. Vì vậy mới có bước thay hàm giả.
- Tôi nói agent con chỉ đọc được tệp input, trong khi cả thư mục `ma/` nằm trong phòng của nó. Giờ phòng chỉ có tệp input.
- Thêm vài chỗ: dừng sớm với bằng chứng của mục khác, lỗi trả về ghi nhầm bản mã, trang kết quả không in phần bị trả lại.

Đã sửa hết, lỗi về mã nào cũng có ca thử. Các lượt chạy cũ giữ nguyên ở [nhat-ky](nhat-ky).

[Vòng soát thứ hai](../soat-doc-lap/vong-2/M02.json) chấm **cả hai tiêu chí đạt**, và chỉ ra tám chỗ còn hở. Ba chỗ làm README nói sai sự thật:

- Lời trả lại chép nguyên ca kiểm riêng, nên lần nộp sau agent con thấy nó. Giờ chỉ nói mục nào không đạt và mục đó đòi gì.
- "Chỉ xét lỗi đầu tiên" vẫn sai khi lời báo lỗi dài, vì phần đầu bị cắt mất.
- Một bằng chứng vẫn dùng được cho hai mục khi dừng sớm, hoặc khi thêm một dòng thừa.

Đã sửa cả tám, rồi chạy lại ba việc giao và phép đo. Bản vá cuối này chưa có phiên nào soát lại.

## Giới hạn

- Với mục trả lời, host biết dòng trích có thật nhưng không biết nó có đủ để kết luận hay không. Chỗ đó người giao phải đọc.
- Hợp đồng viết tay và khá dài. Việc nhỏ, không có gì để tranh cãi, thì giao một câu là đủ.
- Ca kiểm của người giao sót thì host nhận sót theo, như lần hỏng với tệp Windows ở trên.
- Đo trên hai việc của một dự án nhỏ.

## Chạy lại

```
python giao.py sua-srt-doc --in     in đúng lời giao mà agent con nhận
python giao.py sua-srt-doc          giao thật, kiểm, ghi vào ket-qua/
python thu.py                       bài thử, không gọi mô hình (68 ca)
python thu_pha.py                   gỡ từng chốt, bài thử phải đỏ (62 chốt)
```
