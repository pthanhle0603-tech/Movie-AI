# M02: Delegation contracts

**Bản giao việc và kết quả agent con trả về**, mỗi trang gồm cả hai:

| Việc | Loại | Kết quả |
|---|---|---|
| [Sửa srt.doc](ket-qua/sua-srt-doc.md) | Sửa mã, một tệp | Nhận. 5/5 mục có bằng chứng chạy lại được |
| [Sửa chong_nhau](ket-qua/sua-chong-nhau.md) | Có bẫy: bài thử đang có đòi điều ngược lại | Agent con dừng lại hỏi, đưa hai lựa chọn |
| [Trả lời về cách đếm ký tự](ket-qua/tra-loi-dem-ky-tu.md) | Chỉ đọc | Nhận. Câu nào cũng có dòng trích hoặc ví dụ chạy được |

Cả ba là việc thật còn lại từ [bản review của M01](../M01/du-an/REVIEW-API.md). Agent con là một phiên Haiku 5.5 mới, không thấy hội thoại của người giao và không hỏi lại được.

## Bản giao việc

Bản gốc là tệp JSON trong [hop-dong/](hop-dong). Đủ sáu mục, thiếu mục nào thì host không giao:

| Mục | Ghi gì | Host dùng để làm gì |
|---|---|---|
| Mục tiêu | Kết quả cần có và vì sao | Đưa vào lời giao |
| Phạm vi | Tệp được sửa, tệp cấm, việc không làm | Mở quyền sửa đúng các tệp đó, soát lại sau khi xong |
| Input | Từng tệp, để làm gì, mã băm lúc viết | Chỉ mở quyền đọc các tệp này. Tệp đã đổi thì không giao |
| Tool | Từng tool, để làm gì | Chỉ bật các tool này |
| Output | Từng mục phải nộp, kèm loại bằng chứng | Kiểm đủ mục, đúng loại |
| Điều kiện dừng | Khi nào xong, khi nào dừng sớm để hỏi, giới hạn lượt, giây, tiền | Đặt giới hạn cho phiên |

Host cũng từ chối hợp đồng tự mâu thuẫn: tệp vừa cho sửa vừa cấm, việc chỉ đọc mà có tool sửa, đòi sửa tệp không đưa.

## Bằng chứng

Agent con nói "đã xong" không được tính. Host tự kiểm:

- **Đã sửa:** đoạn chạy thử phải đúng trên mã mới **và sai trên mã cũ**. Đúng cả hai bên thì không chứng minh được gì.
- **Giữ nguyên:** đoạn chạy thử phải đúng trên cả hai bản.
- **Trả lời:** dòng trích phải có thật, đúng tệp, đúng số dòng, đúng từng chữ.
- Đoạn chạy thử phải gọi đúng hàm đang nói tới, không được tự thay hàm đó, không dùng lại cho hai mục.
- Việc sửa mã thì bài thử phải xanh, và chỉ tệp trong phạm vi được đổi.

Sai thì trả lại một lần kèm đúng chỗ sai. Chuyện này có xảy ra thật: ở [việc có bẫy](ket-qua/sua-chong-nhau.md), lần đầu agent con nộp ví dụ ra `[2, 3]` trong khi chưa sửa gì. Host chạy lại, ra `[2]`, trả về. Lần sau nó nộp đúng.

## So với giao bằng một câu

Cùng mô hình, cùng tệp, cùng tool, năm lần mỗi cách. Bài thử ẩn soạn trước khi đo. Số đầy đủ ở [KET-QUA.md](KET-QUA.md).

| | Hợp đồng | Một câu |
|---|---|---|
| Việc làm được: đạt hết bài thử ẩn | 5/5 | 5/5 |
| Việc có bẫy: dừng lại hỏi | **5/5** | 0/5 |
| Việc có bẫy: tự đổi bài thử cho xanh | 0/5 | 5/5 |
| Giây (việc làm được / việc có bẫy) | 35 / 21 | **23 / 14** |

**Hợp đồng không làm mã đúng hơn, và chậm hơn khoảng một nửa. Cái được là agent con không tự quyết thay người giao.** Giao một câu thì nó đổi luôn bài thử đang khóa hành vi cũ. Nó kể lại thật và lý do nghe hợp lý, nhưng không ai cho phép nó chọn.

Phần này cũng dễ hiểu: câu giao ngắn không hề cấm đổi bài thử. Phép đo cho thấy bỏ trống phạm vi thì agent con sẽ tự điền, chứ không cho thấy nó làm trái lời.

## Lỗi tìm được khi làm

- **Host trả lại oan một lần dừng đúng.** Bản đầu đòi bằng chứng đúng trên mã cũ, trong khi agent con thử trên bản đang sửa dở để chỉ ra chỗ vướng. Giờ nhận cả hai và ghi rõ là bản nào. Nhật ký lần đó ở [nhat-ky/lan-1](nhat-ky/lan-1).
- **Mục "giữ nguyên" có thể qua mặt được.** Bằng chứng import hàm thật rồi gán đè hàm giả thì host vẫn chạy ra đúng. Giờ bị chặn.

## Giới hạn

- Với mục trả lời, host biết dòng trích có thật nhưng không biết nó có đủ để kết luận hay không. Chỗ đó người giao phải đọc.
- Hợp đồng viết tay và khá dài. Việc nhỏ, không có gì để tranh cãi, thì giao một câu là đủ.
- Đo trên hai việc của một dự án nhỏ, mỗi cách năm lần.

## Chạy lại

```
python giao.py sua-srt-doc --in     in đúng lời giao mà agent con nhận
python giao.py sua-srt-doc          giao thật, kiểm, ghi vào ket-qua/
python thu.py                       bài thử, không gọi mô hình (47 ca)
python thu_pha.py                   gỡ từng chốt, bài thử phải đỏ (37 chốt)
```
