# O02: Retries & budgets

Điều phối viên của [O01](../O01) phải lấy log qua HTTP, gọi mô hình, rồi gửi một phiếu báo kết quả. Cả ba thứ đều có thể hỏng. Bài này làm cho việc luôn kết thúc bằng **một kết quả có trạng thái và không bao giờ hai phiếu**, kể cả khi hỏng giữa chừng hoặc hết tiền. Máy chủ phiếu hỏng hẳn thì kết quả mang `phieu_cho_gui: true`, phiếu nằm trên đĩa và gửi lại được bằng `gui_lai()`.

| Cần nộp | Ở đâu |
|---|---|
| Phần xử lý retry và ngân sách | **[ben.py](ben.py)**, gắn vào điều phối viên ở [dieu_phoi_ben.py](dieu_phoi_ben.py) |
| Log lúc tool lỗi | **[LOG-TOOL-LOI.md](LOG-TOOL-LOI.md)**: tool hỏng rồi cứu được, tool hỏng hẳn, hết tiền |
| Số đo | [KET-QUA.md](KET-QUA.md), nhật ký gốc ở [nhat-ky/](nhat-ky) |

## Gây lỗi thật

Máy chủ HTTP thật chạy trên cùng máy, hỏng theo lệnh. Mô hình là Haiku 5.5 thật. Mỗi kịch bản 3 lần.

| Gây lỗi | Trạng thái trả ra | Đạt |
|---|---|---|
| Không gây lỗi | `xong` | 3/3 |
| Tool hỏng tạm thời ở năm chỗ: 503, 429, treo, đứt giữa chừng, mất phản hồi sau khi đã ghi phiếu | `xong` | 3/3 |
| Tắt phiên của worker đầu tiên sau 1 giây | `xong` | 3/3 |
| Một hệ trả 403 | `loi-tool` | 3/3 |
| Một hệ trả 503 mãi | `loi-tool` | 3/3 |
| Gọi mô hình không tồn tại | `loi-tool` | 3/3 |
| Chỉ cho 0,016 USD | `het-ngan-sach` | 3/3 |
| Chỉ cho 75 giây | `het-ngan-sach`, một lần `xong` | **2/3** |
| Máy chủ phiếu hỏng ba lần, rồi chạy lại việc | `xong` | 3/3 |

Đạt nghĩa là đúng trạng thái, đúng một phiếu, và nếu `xong` thì đúng dòng gốc. Tổng cộng 26/27, không lần nào tiêu quá ngân sách hay chạy quá giờ. Lần trượt là hệ làm xong và đúng trong 55 giây, nên chưa kịp hết giờ.

Hai vòng đo trước đó: 25/27 ([lan-1](nhat-ky/lan-1)) và 27/27 ([lan-2](nhat-ky/lan-2)). Hai lần trượt ở lan-1 do mô hình phán đoán, vẫn có thể gặp lại:

- Một lần tool hỏng đã được cứu, nhưng worker không nghi `kho-luu` nên kết luận dừng ở hậu quả.
- Một lần bước phân loại hỏi lại người ngay từ đầu, chưa kịp tiêu hết tiền.

## Lỗi tạm thời và lỗi vĩnh viễn

| Tạm thời, thử lại | Vĩnh viễn, dừng ngay |
|---|---|
| 408, 425, 429, 500, 502, 503, 504, 529 | Mã HTTP còn lại, như 400, 401, 403, 404 |
| Quá giờ chờ, đứt kết nối, chưa phân giải được tên miền, nội dung không khớp mã băm | Hết hạn mức của gói, chưa đăng nhập |
| Phiên mô hình bị treo, chết giữa chừng, hoặc không nộp đúng khuôn | Phiên chạm trần tiền hay trần lượt: chạy lại y như cũ thì lại chạm đúng trần đó |
| | Lỗi lạ không nhận ra |

Lỗi hỏng cho mọi vai (chưa đăng nhập, hết hạn mức, 401, 403, 404 từ mô hình) thì cả sự cố thôi gọi mô hình. Lỗi của riêng một phiên thì chỉ phiên đó dừng.

## Retry

- **Có trần:** mỗi lần giao việc gọi tối đa 3 lần, cả sự cố tối đa 6 lượt thử lại. Riêng bước gửi phiếu không tính vào quỹ 6 lượt, chỉ có trần 3 lần của nó. Worker nộp báo cáo sai thì O01 được giao lại một lần; lần đó không tính vào quỹ 6 lượt mà tính vào trần 4 worker.
- **Chờ lâu dần:** khoảng 0,5 rồi 1 giây, trần 8 giây, xê dịch ngẫu nhiên. Máy chủ gửi `Retry-After` (số giây hoặc ngày giờ) lâu hơn thì theo máy chủ. Phải chờ quá giờ còn lại thì dừng luôn.
- **Không lặp tác dụng phụ:** việc duy nhất ghi ra ngoài là gửi phiếu. Nội dung được lưu ra đĩa trước, rồi gửi kèm khóa chống lặp lấy từ mã việc.

Chỗ nguy hiểm nhất là máy chủ đã ghi phiếu rồi mới mất phản hồi. Đo riêng ca này bằng [doi_chung.py](doi_chung.py):

| Cách | Phiếu trên máy chủ |
|---|---|
| Thử lại, không có khóa | **2** |
| Thử lại, có khóa | **1** |

Khóa chỉ có tác dụng khi máy chủ hiểu nó. Với tool không hỗ trợ, `thu_lai(..., lap_an_toan=False)` dừng ngay sau lần đầu, và lỗi mang cờ `khong_ro` để người gọi biết là chưa rõ bên kia đã ghi hay chưa.

## Ngân sách

Mỗi sự cố có trần tiền, giây và số lượt thử lại. Mọi phiên phải **giữ chỗ trước khi gọi**, nên nhiều worker chạy song song không thể cùng tiêu một đồng. Worker không được đụng vào phần để dành cho bước tổng hợp và giờ gửi phiếu.

Sổ chi được ghi ra đĩa mỗi lần giữ chỗ và trả chỗ. Chương trình sập rồi chạy lại cùng mã việc thì tiêu tiếp phần còn lại, không được cấp mới.

Hết ngân sách thì trả về:

- `trang_thai` và `vi`: dừng vì hết gì;
- `phat_hien`: các dòng log đã kiểm là có thật;
- `he_chua_tra`: hệ đã chọn hay đang bị nghi mà chưa tra được, vì sao;
- `tam_ket`: giả thuyết viết từ phần đã có, nếu đủ để viết.

**`tam_ket` là giả thuyết, đừng đọc như kết luận.** Khi log kho-luu bị 403, cả 3 lần nó đều chỉ sai gốc, vì gốc thật nằm đúng trong log không đọc được. Khi hết giờ, nó có mặt 2/3 lần và đúng cả 2. Khi hết tiền, nó có mặt 1/3 lần và đúng; vòng trước cũng 1/3 nhưng sai.

## Lỗi tìm ra khi chạy thử

- Tool khác hỏng nhiều thì ăn hết lượt thử lại, làm mất phiếu. Giờ bước gửi phiếu có trần riêng.
- Worker bị từ chối vì thiếu tiền trong khi worker khác chỉ đang giữ chỗ mà chưa tiêu. Giờ nó chờ người kia trả chỗ.
- Tiền để dành cho tổng hợp bị bỏ phí khi dừng giữa chừng. Giờ dùng nó để viết `tam_ket`.

**Do phiên soát độc lập tìm ra** ([vòng 1](../soat-doc-lap/vong-1/O02.json), [vòng 2](../soat-doc-lap/vong-2/O02.json), [vòng 3](../soat-doc-lap/vong-3/O02.json)). Hai vòng đầu chấm tiêu chí 1 và 3 đạt một phần. Vòng 3 chấm tiêu chí 1, 2 **đạt**, tiêu chí 3 còn **một phần**. Các lỗi sau đã vá; bản vá của vòng 3 chưa có phiên nào soát lại:

- Phiên chết không báo giá bị tính 0 đồng. Giờ tính đủ phần đã giữ.
- "Chưa đăng nhập" bị thử lại 3 lần. Giờ dừng ngay; tôi đã gây thật lỗi này bằng một thư mục cấu hình rỗng để kiểm.
- Một worker gặp 429 làm mọi vai khác thôi được gọi. Giờ chỉ việc đó dừng.
- Sập giữa chừng rồi chạy lại thì được cấp ngân sách mới. Giờ đọc lại sổ chi.
- Phiếu không gửi được mà kết quả không nói. Máy chủ phiếu trả lời rác thì chương trình sập. Dừng sớm thì `he_chua_tra` để trống.
- Tool trả lời nhỏ giọt từng byte thì không bao giờ quá giờ. Giờ hạn tính cho cả lần gọi.
- Lỗi lạ từ mô hình bị thử lại, trái với bảng ở trên.
- Trích dẫn được soát trên bản log trên máy, không phải bản worker vừa tải về.
- `tam_ket` thấy chữ "HTTP 403" rồi tưởng đó là nguyên nhân sự cố. Giờ lỗi của tool không đưa cho bước tổng hợp.
- Một byte hỏng trong log làm cả chương trình sập, không trạng thái, không phiếu. Giờ lỗi nào không lường trước cũng ra `loi-tool` và vẫn gửi phiếu.
- Worker hỏng hẳn vẫn chiếm thêm một suất để "chạy lại" mà không chạy gì, làm hệ khác mất lượt.

**Do phép đo ở [O03](../O03) lộ ra:** hai trên 36 lần tiêu quá trần, nhiều nhất 0,0232 trên 0,02 USD. Claude Code chỉ xét trần tiền sau mỗi lượt, nên phiên được cho quá ít vẫn tiêu hết một lượt. Giờ còn ít hơn mức tối thiểu của vai thì không mở phiên.

## Còn hạn chế

- Vì trần tiền của Claude Code xét sau mỗi lượt, mức tối thiểu chỉ làm việc lẹm trần khó xảy ra hơn nhiều, không loại hẳn. Ở vòng cuối có 1 phiên tiêu quá phần được phép, 0,0003 USD, vẫn nằm trong trần của sự cố.
- Máy chủ do tôi viết và chạy trên cùng máy. Lỗi là thật ở tầng mạng, nhưng gây theo kịch bản.
- Nó giữ khóa chống lặp trong bộ nhớ; máy chủ thật phải lưu bền.
- Lỗi 429 và 529 từ chính Claude chỉ thử bằng kết quả giả. Với mô hình thật, tôi mới gây được ba lỗi: tắt phiên, gọi sai tên, chưa đăng nhập.
- Tiền là số USD quy đổi do Claude Code báo. Phiên bị tắt thì không báo số, nên tính đủ cả phần đã giữ.
- 3 lần mỗi kịch bản là ít. Nó cho thấy nhánh chạy đúng, không cho biết tỷ lệ hỏng ngoài thực tế.

## Chạy lại

```
python thu.py            # 64 ca, không gọi mô hình
python thu_pha.py        # gỡ 90 chốt, bài thử phải đỏ cả 90
python doi_chung.py      # có khóa và không có khóa
python do_loi.py 3       # gây lỗi với mô hình thật, cần Claude Code
python bang.py           # gom số và log
```
