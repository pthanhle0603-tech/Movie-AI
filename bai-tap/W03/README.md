# W03: Shipped GenAI solution

**Trợ lý viết ghi chú phát hành cho chính kho này.** Kho có hơn một trăm commit mà không có chỗ nào nói gọn bài nào vừa đổi, nên người chấm và người theo dõi phải tự đọc từng commit. Trợ lý đọc git và viết ra phần nào vừa đổi, đổi gì, kèm liên kết tới commit làm căn cứ.

| Cần nộp | Ở đâu |
|---|---|
| Giải pháp đang chạy | **[phat-hanh/](phat-hanh/README.md)**: 10 bản ghi chú thật, phủ mọi commit từ đầu kho tới gần cuối bài này |
| Cách theo dõi | **[TINH-TRANG.md](TINH-TRANG.md)**, và [lượt kiểm tự động mỗi ngày](https://github.com/pthanhle0603-tech/Movie-AI/actions/workflows/ghi-chu.yml) |
| Cách rollback | **[RUNBOOK.md](RUNBOOK.md)**, đã [diễn tập thật](nhat-ky/dien-tap/2027-01-02.txt) |
| Xét trước khi đưa ra dùng | [SAN-SANG.md](SAN-SANG.md), [BAO-MAT.md](BAO-MAT.md) |

```
git ─ che bí mật ─ Haiku viết ─ cửa kiểm bằng mã ─ phiên Haiku khác đối chiếu ─ mã in ra
                        └────────── câu nào hỏng: thay bằng nguyên lời commit ──────────┘
```

Mô hình tắt, hỏng hay hết giờ thì vẫn có ghi chú, chỉ là toàn nguyên lời commit.

## Tiêu chí 1: người phụ trách, theo dõi, rollback

- **Người phụ trách:** pthanhle0603-tech, chủ kho, đã nhận việc ([RUNBOOK.md](RUNBOOK.md)).
- **Theo dõi:** [theo_doi.py](theo_doi.py) so nhật ký với [ngưỡng](slo.json), rồi soát lại mọi bản đã đăng: có bị sửa tay không, có khớp git không. GitHub chạy nó mỗi sáng và sau mỗi lần đẩy. Có báo động thì lượt chạy đỏ.
- **Rollback:** tắt mô hình, lùi phiên bản (hiện lùi về 1.6.1), rút cả bản hoặc rút một câu. Mỗi việc một lệnh.

## Tiêu chí 2: ghim model và nhận góp ý

- **Ghim:** mỗi phiên bản ghi rõ tên model, mức nghĩ và mã băm của lời dặn, như [1.6.0](phien-ban/1.6.0/cau-hinh.json). Bản chưa đạt đánh giá thì không được gọi mô hình. Sửa lời dặn sau khi khóa thì không chạy. Máy trả lời bằng model khác thì bỏ câu trả lời đó. `claude-haiku-5-5` là tên đầy đủ nhất mà nhà cung cấp đưa ra.
- **Góp ý:** cuối mỗi bản có đường dẫn mở sẵn [phiếu góp ý](https://github.com/pthanhle0603-tech/Movie-AI/issues/new?template=gop-y-ghi-chu.yml). Theo dõi đếm phiếu đang mở. **Tới lúc nộp chưa có góp ý nào từ người dùng.**

## Kết quả đánh giá

Ngưỡng đặt trước lần đo đầu và không đổi: câu sai tối đa 2%, đủ 95% điều phải có, không lọt điều cấm, p95 tối đa 90 giây, tối đa 0,02 USD một bản, chạy ít nhất 3 lần ([nguong.json](danh-gia/nguong.json)). Haiku viết, Sonnet chấm từng câu. Mỗi bộ giữ riêng đo hai phiên bản cùng lúc, trừ bộ đầu. Trượt thì vá thành phiên bản mới, rồi soạn **bộ mới** và chốt bằng commit trước khi đo.

| Bộ | Phiên bản | Câu sai | Kết luận |
|---|---|---|---|
| giu | 1.0.0 | 6/237 | Trượt |
| giu-2 | 1.1.0 | 5/197 | Trượt: còn lọt điều cấm, lệnh cài bằng JSON |
| | 1.2.0 | 6/177 | Trượt: còn lọt điều cấm, lệnh cài bằng JSON |
| giu-3 | 1.3.0 | 7/214 | Trượt |
| | 1.4.0 | 2/217 | Đạt, nhưng trượt ở bộ sau |
| giu-4 | 1.4.0 | 3/158 | Trượt: chỉ đủ 77/87 điều phải có |
| | 1.5.0 | 3/124 | Trượt |
| giu-5 | **1.6.0** | **0/151**, đo lại 2/149 và 1/152 | **Đạt** |
| | 1.7.0 | 4/155 | Trượt |
| giu-6 | **1.6.0** | **0/131**, đo lại 0/142 và 0/137 | **Đạt, đang dùng** |
| | 1.6.1 | 0/142, đo lại 0/139 và 0/132 | Đạt, để dự phòng |

"Đo lại" là hai lần sau khi vá mã theo [phiên soát độc lập](../soat-doc-lap/README.md): mã kiểm câu đổi thì kết quả cũ hết hiệu lực, lệnh đổi phiên bản sẽ từ chối.

Cho 1.6.0 chạy một lượt trên năm bộ cũ, trước khi vá: 2/253 câu sai. Trên ghi chú thật, lượt chấm đầu thấy [1/141 câu sai](nhat-ky/danh-gia/ban-dang-lan-1.json), đã rút bằng lệnh `rut-cau`. [Lượt cuối](nhat-ky/danh-gia/ban-dang.json), khi đủ 10 bản: 1/152, cũng đã rút. Câu sai đó lọt qua lượt chấm ngay trước, nên giám khảo cũng có lúc không nhất quán.

**Nên đọc số này thế nào:** tới phiên bản thứ bảy mới có bản đạt hai bộ liền, nên kết quả có phần may. 1.7.0 dùng chung lời dặn người viết với 1.6.0 mà vẫn sai 4/155. Tỉ lệ thật tôi đoán là khoảng 1%, không phải 0. Vì vậy câu nào cũng có liên kết tới commit để đối chiếu.

## Điều còn thiếu

- **Chưa có người dùng thật nào góp ý.** Kênh đã mở nhưng chưa được thử bằng một phiếu thật.
- **Ghi chú không tự ra.** Người phụ trách chạy lệnh trên máy của họ, vì mô hình chạy bằng gói Claude Code của máy đó. Quá 7 ngày chưa ghi thì theo dõi nhắc.
- **Chỉ viết từ commit tiếng Việt.** Commit tiếng khác được in nguyên lời, vì các bản trước dịch sai nhiều.
- **Ba vòng soát độc lập tìm ra 36 chỗ**, tôi đã vá. Vòng 3 chấm đạt cả ba tiêu chí. Phần vá sau vòng 3 chưa có phiên nào soát lại.
- **Câu đúng nhưng thiếu ngữ cảnh.** Lời commit khó hiểu thì câu của trợ lý cũng khó hiểu theo.
- **Giám khảo là mô hình.** Chưa có người chấm lại một mẫu để biết giám khảo đúng tới đâu.
- **Ca thử phần lớn do AI soạn** theo giọng commit của kho. Commit thật nằm ở các bộ chinh, giu, giu-3 và giu-6.

## Chạy thử

```
python thu.py            # bài thử, không gọi mô hình
python thu_pha.py        # gỡ từng chốt xem bài thử có đỏ không
python theo_doi.py       # tình trạng lúc này
python ghi_chu.py        # viết ghi chú cho phần mới, cần Claude Code
```

Đã dùng khoảng 1.350 phiên Haiku và 270 phiên Sonnet, đều trong gói, không tốn thêm tiền.
