# TC: Gọi tool, bằng chứng cho mục 5, 6, 7 của module Tool Calling, MCP

Trợ lý sổ việc của xưởng phim: mô hình đề xuất, [host.py](host.py) chạy tool và trả kết quả. Gửi yêu cầu bằng SDK chính thức của Anthropic.

| Mục | Yêu cầu | Mã | Bằng chứng |
|---|---|---|---|
| 5 | Trả mọi `tool_result` ở tin kế tiếp, đúng id, chung một tin; tool hỏng thì `is_error` kèm cách sửa | `tra_ket_qua`, `mot` trong [host.py](host.py) | [Một lượt bốn lệnh có một lệnh hỏng](KET-QUA.md#một-lượt-bốn-lệnh-một-lệnh-hỏng), Haiku thật |
| 6 | Mỗi ý định một tool, kết quả phân trang hoặc cắt ngắn, mã đọc được, khóa chống lặp ở mọi lệnh ghi, chỉ đưa tool cần dùng | [cong_cu.py](cong_cu.py), [so_viec.py](so_viec.py) | [40/40 lần chạy thật](KET-QUA.md) |
| 7 | `tool_choice` auto hoặc none, tool `strict` | `yeu_cau` trong [host.py](host.py), `strict` trong [cong_cu.py](cong_cu.py) | Bài thử qua SDK và HTTP. **Chưa gửi tới API thật** |

## Mục 5: trả kết quả

- Một lượt có bao nhiêu `tool_use` thì tin user ngay sau có bấy nhiêu `tool_result`, đúng thứ tự. Lệnh hỏng, tool lạ, lệnh vượt quá 12 cái một lượt cũng có kết quả riêng.
- Toàn lệnh đọc thì chạy song song. Có lệnh ghi thì chạy lần lượt theo thứ tự mô hình đưa ra.
- Lỗi là JSON: `loi` (trường nào, sai kiểu gì, cần gì, kể cả danh sách giá trị được nhận), `goi_lai` (có nên gọi lại không), `lam_tiep` (làm gì tiếp). Tool hỏng bất ngờ thì không chép câu lỗi gốc, vì nó có thể chứa đường dẫn.
- Phản hồi bị cắt (`max_tokens`) hay sai khuôn (`schema_enforcement_failed`) thì bỏ cả, không chạy lệnh nào trong đó.

Haiku thật gọi 75 lệnh trong 40 lần chạy, có lượt bốn lệnh và lượt hai lệnh. Cả 40 lần ghép id đúng, do [bang.py](bang.py) đối chiếu lại từ tin nhắn đã lưu.

## Mục 6: nắn tool cho agent

| Yêu cầu | Ở đây |
|---|---|
| Mỗi ý định một tool | `tim_viec`, `xem_viec`, `cap_nhat_viec`, `tao_viec`. Đổi trạng thái kèm ghi chú là một lần gọi, không phải hai |
| Phân trang | 10 việc một trang, kèm `tong_khop`. Trang sau tính từ mã cuối đã thấy, nên việc vừa rời bộ lọc không làm trang sau bị trượt |
| Cắt ngắn | Mô tả 400 ký tự, năm ghi chú mới nhất mỗi lần. Còn bao nhiêu và đọc tiếp thế nào đều nói rõ |
| Mã đọc được | `XP-07`, không phải số thứ tự nội bộ |
| Khóa chống lặp | Lệnh ghi nào cũng bắt buộc có khóa. Host tạo khóa từ id của `tool_use`, mô hình không phải lo. Khóa và dữ liệu được ghi trong cùng một lần thay tệp |
| Chỉ đưa tool cần dùng | `tra-cuu` hai tool đọc, `cap-nhat` thêm tool cập nhật, `bao-loi` có tìm và tạo. Nơi gọi chọn bộ, không phải mô hình |

Khóa theo id của lệnh chứ không theo nội dung: đóng việc, mở lại, rồi đóng lần nữa là ba lần đổi thật, không được nuốt mất lần nào.

Ca `ghi-song-song-bi-dut` và `tao-bi-dut` cho sổ ghi xong rồi mới mất phản hồi. Cả 10 lần, host gửi lại và sổ chỉ có một bản.

## Mục 7: auto và none, không ép

Opus 5.5 và Sonnet 5.5 trả lỗi 400 khi `tool_choice` là `any` hay `tool`. Host này chỉ dùng hai giá trị:

- `auto` ở mọi lượt. `auto` không hứa mô hình sẽ gọi, nên việc nào bắt buộc phải gọi thì host tự kiểm, và nhắc một lần nếu chưa có lệnh nào.
- `none` ở lượt cuối, để mô hình trả lời từ những gì đã có thay vì bị cắt ngang giữa lúc gọi tool. Host báo cho mô hình biết là đã hết lượt, và trả về trạng thái `het_luot_tra_cuu` để nơi gọi biết câu trả lời có thể thiếu.

Tool nào cũng `strict: true`. Strict không ép được khoảng số và độ dài chữ, nên `strict()` chuyển các giới hạn đó thành lời trong mô tả, còn host vẫn kiểm bằng schema đầy đủ trước khi chạy.

**Chưa kiểm được:** tôi không có khóa API, nên yêu cầu mới gửi tới một [API đóng thế](may_chu_gia.py) trong máy, từ chối theo các luật tôi chép từ tài liệu. Lỗi 400 thật và strict thật thì chưa thấy tận mắt. [chay_api.py](chay_api.py) viết sẵn để kiểm cả hai, tự dừng trước khi vượt 0,30 USD.

## Lỗi tìm ra khi chạy thật

Vòng đầu đạt 21/24, dù 45 bài thử lúc đó xanh hết ([nhật ký](nhat-ky/lan-1.jsonl)):

- **Cắt mô tả mà báo không đủ rõ.** Haiku đọc hai trong ba đoạn của XP-20 rồi kết luận "chưa hết lỗi", trong khi đoạn cuối ghi đã hết. Giờ tool nói còn bao nhiêu ký tự, và phần sau có thể nói ngược lại phần này. Bản cũ đúng 11/13, bản mới 5/5: quá ít để khẳng định là khá hơn.
- **Mô hình không gọi tool nào** rồi nói công cụ chưa được kích hoạt. Lúc đó host chỉ nhắc ở việc ghi, và lượt sau đã là `none`. Giờ việc tra cứu cũng được nhắc, và lượt nhắc không ăn vào số lượt. Ở vòng cuối chuyện này không xảy ra lại, nên nhánh nhắc mới được thử bằng kịch bản.

- **Lượt cuối mô hình nói sai lý do.** Ở vòng hai, cả 5 lần hết lượt Haiku đều nói với người dùng là "không có công cụ", trong khi bộ chấm vẫn cho đạt ([nhật ký](nhat-ky/lan-2.jsonl)). Tôi chỉ thấy khi đọc tay. Giờ host nói rõ là hết lượt, và bộ chấm bắt lỗi này. Vòng ba và vòng cuối đều đạt 40/40.

## Lỗi do phiên khác tìm ra

Một phiên Claude không viết bài này [soát](../soat-doc-lap/vong-1/TC.json), chấm mục 5 và 6 **một phần**, mục 7 **đạt**. Đã sửa, mỗi lỗi có ca thử:

- Câu báo lỗi `gia_tri_la` không kể các giá trị được nhận, nên mô hình không biết sửa thành gì.
- README nói lật trang không bao giờ sót việc. Sai: xem phần hạn chế.
- Từ XP-100 trở đi, mã do chính sổ sinh ra bị host coi là sai dạng.
- Ghi chú cũ hơn năm cái mới nhất thì không cách nào đọc được.
- "Nhân vật bị mù" và "nhân vật bị mũ" bị coi là trùng tiêu đề.
- Hai đối tượng cùng mở một tệp sổ thì không khóa nhau.

[Vòng hai](../soat-doc-lap/vong-2/TC.json) chấm mục 5 và 7 **đạt**, mục 6 **một phần**, vì bỏ qua quá số ghi chú đang có thì trả về sai ghi chú. Nó cũng thấy phản hồi bị cắt ở gần cuối làm mất lời báo hết lượt, và đọc trong lúc ghi có thể hỏng trên Windows. Đã vá cả ba và chạy lại với Haiku. Bản vá này chưa có phiên nào soát lại.

## Còn hạn chế

- Giữa hai trang mà có việc **mới lọt vào** bộ lọc, và mã của nó nhỏ hơn mã cuối đã thấy, thì lần lật đó không hiện nó. Thường thì `tong_khop` ở trang sau lớn hơn số đã nhận, nhưng nếu cùng lúc có việc rời bộ lọc thì cũng không lộ ra, và không có gì nhắc mô hình.

- Ở lần chạy thật, mô hình nói chuyện qua Claude Code: nó trả về danh sách lệnh, [chay_that.py](chay_that.py) gắn id. Việc chọn lệnh và số lệnh một lượt là của mô hình, còn id không phải do API sinh.
- API đóng thế có chỗ cố ý gắt hơn API thật: kết quả bị tách thành hai tin thì nó báo lỗi luôn, còn tài liệu chỉ gọi đó là cách làm sai.
- Sổ việc là một tệp, chỉ khóa được trong một tiến trình. Nhiều tiến trình cùng ghi thì cần cơ sở dữ liệu thật. Khóa chống lặp cũng chưa có hạn xóa.
- 10 việc đầu trong sổ là thật, 38 việc còn lại bịa ra để sổ đủ dài.
- Hai ca `khong-co-tool-ghi` và `het-luot` chấm câu trả lời bằng cách dò chữ, có thể sót cách nói khác.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

## Chạy lại

```
pip install -r requirements.txt
python thu.py                # 56 ca, không gọi mô hình
python thu_pha.py            # gỡ 59 chốt, bài thử phải đỏ cả 59
python chay_that.py 5 lan-4  # Haiku thật, cần Claude Code
python bang.py               # gom thành KET-QUA.md
python chay_api.py           # in hướng dẫn; chạy thật thì tốn tiền
```

Tài liệu đã đọc: [trả kết quả tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls), [gọi song song](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use), [khai báo tool và tool_choice](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools), [strict](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use), [schema được nhận](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules).
