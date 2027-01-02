# O03: Evaluator & aggregation

Worker của [O01](../O01) nộp các dòng log bất thường. Bài này ghép chúng thành một kết luận, chấm kết luận đó, sửa, rồi mới trả ra.

| Cần nộp | Ở đâu |
|---|---|
| Bước tổng hợp và tiêu chí chấm | **[tong_hop.py](tong_hop.py)**, tiêu chí ở bảng `TIEU_CHI` |
| Một kết quả trước và sau khi sửa | **[TRUOC-SAU.md](TRUOC-SAU.md)**, kèm một ca sửa không thành |
| Số đo | [KET-QUA.md](KET-QUA.md), nhật ký gốc ở [nhat-ky/](nhat-ky) |

## Cổng qua module: chưa đạt trọn

**Thắng phương án đơn giản hơn, cùng ngân sách: chưa.** 12 sự cố mới, log lớn gấp khoảng 3,8 lần, viết sau khi đã chốt cách làm và chưa dùng để chỉnh gì. Mỗi cách chạy 3 lần, mỗi lần tối đa 0,02 USD và 300 giây.

| Cách | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | USD (giữa) | Giây (giữa) |
|---|---|---|---|---|---|
| Phân loại, rồi đúng một worker | 21/36 | 1 | 14 | 0,0046 | 24 |
| **Một phiên đọc cả năm log** | **32/36** | 3 | 1 | 0,0070 | 19 |
| Điều phối đầy đủ, có chấm và sửa | 26/36 | **0** | 10 | 0,0110 | 60 |
| *Điều phối, đo lại sau khi vá lỗi* | 22/36 | 0 | 14 | 0,0120 | 61 |

Đúng nghĩa là nêu đúng dòng gốc. Ba dòng đầu là lần đo chính thức. Dòng cuối chạy trên mã hiện tại, nhưng lúc đó tôi đã xem kết quả của bộ này nên nó không còn là bộ giữ riêng.

Điều phối thắng cách một worker ở lần đo chính thức (26 so với 21; đo lại sau khi vá chỉ còn 22), và thua rõ một phiên đọc hết. Điểm hơn duy nhất là không kết luận sai lần nào, so với 3 lần; với 36 lượt thì chênh lệch đó còn nhỏ. 8 trong 10 lần chuyển cho người là do cạn ngân sách: ba worker, người viết và giám khảo cùng chia số tiền mà một phiên được dùng trọn.

Với việc cỡ này tôi sẽ dùng một phiên. Ngân sách 0,02 USD do tôi chốt trước khi chạy; tôi không nới ra sau khi thấy kết quả. Ở lần đầu, điều phối còn tiêu lẹm trần 2 lần (nhiều nhất 0,0232 USD), tức được lợi hơn một chút mà vẫn thua. Vá cho giữ đúng trần thì nó hết tiền sớm hơn, nên số đúng giảm.

**Gây lỗi thì fallback đúng: đạt, 30/30.** Mười kịch bản chạy trên cả hệ, mỗi kịch bản 3 lần: tool hỏng tạm thời, hỏng hẳn, phiên bị tắt, sai tên mô hình, hết tiền, hết giờ, máy chủ phiếu chết, giám khảo chết. Lần nào cũng đúng trạng thái và đúng một phiếu. Giám khảo chết thì hệ không tự nhận bản chưa chấm là kết luận, mà chuyển cho người.

## Tiêu chí chấm

| Tiêu chí | Ai chấm | Điều phải đúng |
|---|---|---|
| `nguon` | mã | Mỗi ý nêu dòng log có thật trong báo cáo của worker. Số, giờ, tên tệp trong ý phải có trong chính các dòng đó hoặc trong câu hỏi |
| `thu-tu` | mã | Chuỗi bắt đầu từ gốc, không đi ngược thời gian |
| `chong-do` | giám khảo | Các dòng được nêu thật sự nói ra ý đó |
| `goc` | giám khảo | Bỏ gốc đi thì sự cố không xảy ra |
| `chuoi` | giám khảo | Mắt trước dẫn thẳng tới mắt sau |
| `du` | giám khảo | Giải thích được mọi chi tiết người hỏi kể |

Giám khảo là một phiên riêng, không thấy lý lẽ của người viết. Nó chấm từng tiêu chí; đạt hay không do mã tính.

## Vòng chấm và sửa có trần

```
viết ─ mã kiểm ─ giám khảo chấm ─┬─ đạt ───────────────── trả ra
  ↑                              ├─ trượt, còn lượt ───── sửa (tối đa 2 lần)
  └──────────────────────────────┘
hết lượt ─┬─ chỉ vướng ý không chỗ dựa hoặc thiếu ý ── cắt ý hỏng, trả ra, ghi là chưa giải thích hết
          └─ gốc, chuỗi, nguồn hay thứ tự còn trượt ── không kết luận, chuyển cho người kèm lý do
```

Cắt ý rồi thì mọi mắt của chuỗi vẫn phải còn ý chống đỡ, không thì chuyển cho người. Khi bản tổng hợp xin tra thêm một hệ, vòng này chạy lại đúng một lần nữa, nên một sự cố có tối đa 6 bản viết. Dừng giữa chừng vì lỗi hay hết ngân sách thì giả thuyết cũng qua vòng này, thêm tối đa 3 bản.

Trong 29 lần đo, 14 lần dừng ở bản đầu, 10 lần cần hai bản, 5 lần dùng đủ ba bản.

## Bước chấm có ích không

**Trên cùng các phát hiện đã lưu ở O01:**

| Bước tổng hợp | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | Token |
|---|---|---|---|---|
| Viết một lần, mã soát | 25/29 | 3 | 1 | 174.848 |
| Viết, chấm, sửa | **26/29** | **1** | 2 | 712.602 |

Gộp cả ba vòng đo đã lưu (`lan-2`, `lan-3` và vòng này, mã có vá giữa chừng): bước cũ đúng 74/87 và sai 9, bước mới đúng 80/87 và sai 1. Cả 10 lần sai đều ở một sự cố, T08, nên đây chưa phải bằng chứng cho mọi loại sự cố. Kết luận sai giảm rõ nhưng chưa hết hẳn, và tốn khoảng 4 lần token.

**Chấm chính giám khảo:** 20 bản soạn sẵn, mỗi bản 3 lần. Bản cài lỗi bị chặn 42/42. Bản tốt được nhận 16/18; cả 2 lần bắt oan chỉ vướng `chong-do` hoặc `du`. Hai tiêu chí này thường chỉ dẫn tới cắt ý; `chong-do` vẫn chặn kết luận khi ý bị cắt là ý duy nhất đỡ một mắt của chuỗi.

Bản đầu của bước này chấm quá gắt: đúng 21/29, 8 lần chuyển cho người ([nhat-ky/lan-1](nhat-ky/lan-1)). Tôi viết lại lời dặn, giới hạn 4 ý, và cho cắt riêng ý hỏng thay vì bỏ cả bản.

## Lỗi do phiên khác tìm ra

Một phiên Claude không viết bài này [soát](../soat-doc-lap/vong-1/O03.json) và chấm tiêu chí 1 **không đạt**. Nó đúng:

- Lời giám khảo được ghép thẳng vào câu trả lời, trong đó có ý không worker nào nộp. Giờ chỉ ghép một câu cố định.
- Bản "không rõ" không ai chấm mà ý của nó vẫn ra ngoài. Giờ không ý nào của bản đó được đưa ra.
- Giả thuyết lúc dừng giữa chừng đi vòng qua giám khảo. Giờ phải qua đủ các bước, không chấm được thì không có giả thuyết.
- "61MB", "99s", "font.ttf" lọt phép kiểm số. Hiệu của hai số khác đơn vị cũng lọt.
- Giám khảo đánh số sai ý hỏng thì không ý nào bị cắt. Bản trả ra được có lúc bị bỏ để lấy bản không trả được.

Khi chuyển cho người, lời giám khảo và lời đề nghị của người viết vẫn kèm theo, ghi rõ là chưa kiểm.

[Vòng 2](../soat-doc-lap/vong-2/O03.json) chấm tiêu chí 1 và cổng module **một phần**, tiêu chí 2 **đạt**, và tìm thêm ba lỗi: bản sửa sau thành "không rõ" thì bản trước trả ra được cũng mất theo; mã cắt ý ở lượt cuối có thể cắt luôn ý duy nhất đỡ gốc; cắt ý mà không báo là còn thiếu.

Lỗi nào về mã cũng đã vá và có ca thử. Sau đó tôi đo lại điều phối trên bộ mới, bước tổng hợp cũ và mới, giám khảo, và gây lỗi. Các bản vá của vòng 2 chưa có phiên nào soát lại.

## Còn hạn chế

- **Giám khảo có lúc tự đổi ý.** Ở T08 (vòng trước), hai bản đầu chọn đúng gốc; nó bắt đổi, rồi chê chính lựa chọn đó. Trần sửa dừng vòng này lại, nhưng mất một câu trả lời đúng.
- Người viết và giám khảo cùng là Haiku 5.5 nên có thể cùng nhầm một kiểu.
- Hai bảng ở mục "Bước chấm có ích không" đo trên dữ liệu tôi đã dùng để chỉnh bước này. Chỉ bảng 12 sự cố mới là giữ riêng, và giờ đã xem rồi nên không dùng lại làm bộ giữ riêng được nữa.
- Log và sự cố là mô phỏng, do tôi viết.
- Phần tiền để dành cho tổng hợp (0,006 USD) chỉ chắc chắn đủ một lượt viết, chưa chắc đủ cả lượt chấm. Tôi không chỉnh số này sau khi đã xem kết quả của bộ 12 sự cố.
- Lần đo chính thức của cổng chạy trên mã trước khi vá. Mã băm lúc đó ở [khoa-truoc-khi-do.json](nhat-ky/khoa-truoc-khi-do.json).
- `mot-worker` và `mot-phien` không đo lại sau khi vá, vì các bản vá không chạm tới cách chúng kết luận.

## Chạy lại

```
python thu.py                    # 43 ca, không gọi mô hình
python thu_pha.py                # gỡ 49 chốt, bài thử phải đỏ cả 49
python do_cham.py 3              # bước tổng hợp cũ và mới, cần Claude Code
python do_giam_khao.py 3         # chấm giám khảo
python do_module.py dieu-phoi 3 -chay-lai   # cách khác: mot-phien, mot-worker
python do_gay_loi.py 3           # gây lỗi cho cả hệ
python bang.py                   # gom số
```
