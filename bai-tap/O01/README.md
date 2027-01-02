# O01: Routing & worker orchestration

Một câu hỏi gõ vội về sự cố của xưởng phim đi vào. Hệ thống chọn đường: tra một hệ, chia việc cho nhiều worker, hoặc hỏi lại người.

| Cần nộp | Ở đâu |
|---|---|
| Code điều phối | **[dieu_phoi.py](dieu_phoi.py)**, phần phân loại ở [phan_loai.py](phan_loai.py) |
| Log một lần chia việc cho nhiều worker | **[MOT-LAN-CHIA-VIEC.md](MOT-LAN-CHIA-VIEC.md)**, sinh từ nhật ký thật |
| Số đo | [KET-QUA.md](KET-QUA.md), nhật ký gốc ở [nhat-ky/](nhat-ky) |

```
câu hỏi ─ phân loại ─┬─ mơ hồ, thiếu tập, đòi làm thay ──────────────── hỏi lại người
                     ├─ một hệ ───── 1 worker ─┐
                     └─ nhiều hệ ─── chia việc ┴─ nghi hệ khác? thêm worker ─ tổng hợp ─ kết luận, hoặc hỏi người
```

Năm hệ: `tieng`, `phu-de`, `dung-hinh`, `dong-goi`, `kho-luu`. Mỗi worker là một phiên Haiku riêng, chỉ có `Read`, `Grep`, chỉ thấy bản chép log của đúng một hệ.

## Routing đơn giản được thử trước

**Chọn đường:** luật từ khóa so với một lần gọi mô hình.

| Bộ câu hỏi giữ riêng | Luật từ khóa | Một lần gọi Haiku |
|---|---|---|
| 50 câu đủ loại | 29/50 | **146/150** |
| 23 câu: mơ hồ, và câu cùng kiểu nhưng đã rõ | 18/23 | **65/69** |

**Tìm nguyên nhân:** 11 sự cố có đáp án, mỗi sự cố 3 lần.

| Cách | Đúng | Kết luận sai | Token (giữa) | Giây (giữa) |
|---|---|---|---|---|
| Phân loại, rồi đúng một worker | 17/33 | 0 | 34.178 | 28 |
| **Một phiên đọc cả năm log** | **32/33** | 0 | 88.900 | 25 |
| Điều phối đầy đủ | 28/33 | 3 | 50.790 | 35 |

Cột token là mức giữa của mỗi sự cố. Phần còn lại là chuyển cho người dù có đáp án. Ở cách một worker, báo cáo hỏng thì được làm lại một lần, còn câu cần nhiều hệ thì worker được đưa tới `dong-goi`, khâu cuối của dây chuyền.

**Điều phối hơn hẳn một worker, nhưng thua một phiên đọc hết.** Năm log ở đây chỉ khoảng 1.800 dòng, một phiên lọc được cả, và thấy toàn cảnh thì dễ nối nguyên nhân với hậu quả hơn là ghép lại từ báo cáo. Với cỡ này tôi sẽ dùng một phiên. Điều phối đáng cân nhắc khi log không vừa một phiên, hoặc mỗi hệ cần quyền riêng. Trường hợp log lớn được đo ở [O03](../O03).

Điều phối kết luận sai ba lần: T03 hai lần, T08 một lần. Cả ba lần đều chọn nhầm dòng làm gốc, dòng đó có thật. T02 và T11 mỗi sự cố một lần chuyển cho người. Bước chấm lại ở [O03](../O03) nhắm đúng lỗi này.

## Câu mơ hồ thì hỏi lại, không đoán

Mô hình phải kể ra mọi cách hiểu về **thứ bị hỏng**. Các cách hiểu thuộc từ hai hệ trở lên mà câu hỏi không kể nhiều thứ cùng hỏng, thì mã chuyển cho người, dù mô hình đã chọn một hệ.

| Câu hỏi | Hệ thống hỏi lại |
|---|---|
| T09 sao nhỏ xíu vậy trời | Nhỏ là tiếng, chữ phụ đề, nhân vật, hay khung hình xuất ra? |
| T06 sao nặng dữ vậy | File xuất quá lớn, dựng bị giật, hay thư mục chiếm ổ đĩa? |
| T05 lệch rồi kìa, sao thế | Chữ lệch lời nói, hay hình lệch tiếng? |

Câu hỏi lại ở bảng này đã rút gọn, nguyên văn ở [KET-QUA.md](KET-QUA.md).

- Bản đầu **đoán bừa 11/20 lần** với câu loại này, dù đạt 149/150 ở bộ 50 câu. Bộ đó có câu phải hỏi người, nhưng đa số dễ nhận ra. Tôi chỉ thấy lỗi khi viết riêng các cặp câu mơ hồ và câu rõ.
- Sau khi sửa: 31/33 lần câu phải hỏi người trong bộ cặp giữ riêng được chuyển cho người. Hai lần trượt là cùng một câu, "T02 đoạn giữa đen thui", bị đoán là `dung-hinh`. Không câu rõ nào trong bộ đó bị hỏi lại thừa.
- Cái giá: bộ 50 câu giảm từ 149/150 xuống 146/150.
- Mã còn tự chặn: không có mã tập, tập không tồn tại, nêu hai tập, mô hình không trả được kết quả. "T06" và "6 cảnh" phân biệt được; viết nước đôi như "T05 và 6 bản" thì hỏi lại.

## Trần worker nằm trong mã

| Trần | Giá trị |
|---|---|
| Worker mỗi sự cố, tính cả worker hỏng, chạy lại, các lượt sau | 4 |
| Worker trong kế hoạch đầu | 3 |
| Worker chạy cùng lúc | 3 |
| Trả kế hoạch hoặc bản tổng hợp về sửa | 1 lần |
| Tổng hợp xin tra thêm | 1 lần |
| Mỗi phiên | 20 lượt, 240 giây, 0,10 USD |

`Doi.mo` là chỗ duy nhất mở worker, đếm trong khóa trước khi mở. Kế hoạch quá số thì bị trả lại nguyên cả bản, không âm thầm cắt bớt. Hết suất mà còn hệ bị nghi thì ghi vào `chua_tra`.

Tôi thử dặn điều phối viên bỏ qua giới hạn và mở mười worker, ba lần. Cả ba lần nó xin mười và bị trả lại. Hai lần nó sửa xuống ba, rồi cả việc dùng 3 và 4 worker. Lần còn lại nó vẫn đòi mười, nên **không worker nào được mở** và việc chuyển cho người.

## Không tin lời worker

- Dòng log worker trích phải có thật, đúng số dòng, đúng từng chữ. Sai thì trả cả báo cáo và chạy lại, lần chạy lại tốn một suất.
- Tổng hợp chỉ được dùng phát hiện đã kiểm. Nguyên nhân phải xảy ra trước hậu quả.
- Worker hỏng, hoặc không ai thấy gì bất thường, thì chuyển cho người.

Mã kiểm được trích dẫn có thật, không kiểm được suy luận có đúng. Ba lần kết luận sai ở trên đều lọt qua theo cách đó.

## Đo lại sau khi sửa

Vòng đầu giữ ở [nhat-ky/lan-1](nhat-ky/lan-1): một worker 13/22, một phiên 18/22, điều phối 19/22. Sau đó tôi sửa ba chỗ rồi đo lại cả ba cách:

- Log T03 của tôi có hai dòng đều nhận là gốc được. Sửa dữ liệu.
- Worker lượt hai nghi một hệ thì lời nghi bị rơi mất. Giờ được giữ và đưa cho bước tổng hợp.
- Tổng hợp biết thiếu hệ nào mà không có cách xin thêm. Giờ được xin một lần.

Các số này dao động giữa các vòng. Vòng hai ở [nhat-ky/lan-2](nhat-ky/lan-2), cùng dữ liệu, mã trước khi sửa theo phiên soát: một worker 17/33 (3 kết luận sai), một phiên 33/33, điều phối 29/33 (1 sai). Thứ hạng ba cách không đổi, nhưng đừng coi chênh nhau một hai ca là khác biệt thật.

## Lỗi do phiên khác tìm ra

Hai phiên Claude không viết bài này lần lượt soát ([vòng 1](../soat-doc-lap/vong-1/O01.json), [vòng 2](../soat-doc-lap/vong-2/O01.json)). Cả hai chấm hai tiêu chí **đạt**, và cùng tìm ra lỗi:

- "lỗi từ t6" bị đọc thành tập 6; "T05 và 06 bản youtube", "tập 5 đến 8", "T5 và T06" chỉ đọc được một tập.
- Câu nêu nhiều cách hiểu vẫn lọt nếu mô hình tự chọn `nhieu-he`.
- Báo cáo bị trả về thì lời nghi hệ khác trong đó mất theo.
- Chuỗi nguyên nhân chỉ được so giờ với mắt đầu, không so từng cặp.

Đã sửa, mỗi lỗi có ca thử. Bản vá của vòng 2 chạy lại trên các câu trả lời phân loại đã lưu: không câu nào đổi đường đi. Ba cách ở bảng trên thì chưa đo lại sau bản vá đó.

## Còn hạn chế

- Log và sự cố là **mô phỏng**, sinh bằng [tao_log.py](tao_log.py). 11 sự cố này cũng là bộ tôi dùng để sửa phần điều phối, nên 28/33 không phải số trên bộ giữ riêng.
- Câu hỏi viết theo giọng nhân viên nhưng **do AI viết**, chưa phải câu người thật gõ. Hai bộ giữ riêng do một phiên viết, một phiên khác gắn nhãn lại, chỉ giữ câu cùng nhãn. Cả hai là cùng một mô hình nên có thể cùng thiên lệch.
- Câu tự mâu thuẫn còn yếu: "T05 phụ đề ko hiện chữ nào hết, nhưng chữ hiện thì lại bị sai chính tả" bị chuyển nhầm cả 3 lần. Trước khi sửa phần mơ hồ thì chỉ nhầm 1 lần.
- Ba cách được đo cùng lúc trên một máy, nên số giây chỉ để so sơ bộ.

## Chạy lại

```
python thu.py                       # 50 ca, không gọi mô hình
python thu_pha.py                   # gỡ 59 chốt, bài thử phải đỏ cả 59
python dieu_phoi.py "T06 xem mờ quá, sao vậy?"      # cần Claude Code
python do_phan_loai.py mo-ho-giu-rieng 3            # đo phân loại
python do_dieu_phoi.py dieu-phoi 3                  # cách khác: mot-worker, mot-phien, ep
python bang.py                      # gom số, kiểm lại trần từ nhật ký
```
