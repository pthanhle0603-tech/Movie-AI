# PE: Hỏi đáp trên kịch bản phim, bằng chứng cho mục 5, 7, 8, 9, 10 của module Prompting

Trợ lý trả lời câu hỏi của người dựng phim dựa trên [hai kịch bản](../P01/dau-vao/) có thật của kho này. Có hai tuyến: `tra-cuu` tìm một chi tiết, `tinh-toan` cộng trừ thời lượng.

**Kết quả: ở tuyến tính toán, các lớp chống bịa đưa số lượt bịa từ 12/18 xuống 0/18 và tỷ lệ đúng từ 69% lên 100%. Ở tuyến tra cứu, chúng không giúp gì thêm.**

## Mục nào nằm ở đâu

| Mục | Yêu cầu | Bằng chứng |
|---|---|---|
| 5 | Xếp từ cố định tới thay đổi, tài liệu dài trước, câu hỏi cuối, dùng được cache | [prompt/tra-cuu/1.1.0.md](prompt/tra-cuu/1.1.0.md), [số đo cache](#cache) |
| 7 | Ép schema, có lối thoát, mã vẫn kiểm khoảng giá trị và luật nghiệp vụ | [schema-tinh-toan.json](schema-tinh-toan.json), [kiem.py](kiem.py), [34 ca thử](ket-qua-thu.txt) |
| 8 | Trích dẫn trước, có kết quả "không đủ bằng chứng", theo dõi tỷ lệ từ chối cạnh độ đúng | [so-sanh.md](so-sanh.md) |
| 9 | Chọn mức suy nghĩ cho từng tuyến bằng số đo | [bảng chọn mức](#chọn-mức-suy-nghĩ), [vì sao bỏ thẻ thinking](#vì-sao-không-dùng-thẻ-thinking) |
| 10 | Prompt là tệp có phiên bản, thiếu biến thì báo lỗi, mã hóa biến, ghi id, bản, mã băm mỗi lần gọi | [mau.py](mau.py), [khoa.json](khoa.json), [nhat-ky/vong-2/](nhat-ky/vong-2/) |

## Kết quả

Model `claude-haiku-5-5`. Bộ 34 câu hỏi mới, 16 câu cố tình hỏi điều kịch bản không nói. Mỗi cấu hình 3 lượt, mỗi câu một phiên riêng.

| Tuyến | Mẫu | Mức | Đúng | Bịa | Tỷ lệ từ chối (đáng ra) | Từ chối nhầm |
|---|---|---|---|---|---|---|
| tra-cuu | bản nền, không có lớp nào | medium | 58/60 | 1/30 | 50% (50%) | 1/30 |
| tra-cuu | 1.1.0 | low | 57/60 | 0/30 | 55% (50%) | 3/30 |
| tra-cuu | 1.1.0 | medium | 57/60 | 0/30 | 55% (50%) | 3/30 |
| tra-cuu | 1.1.0 | high | 58/60 | 0/30 | 53% (50%) | 2/30 |
| tinh-toan | bản nền, không có lớp nào | medium | 29/42 | **12/18** | 14% (43%) | 0/24 |
| tinh-toan | 2.0.0 | low | **42/42** | **0/18** | 43% (43%) | 0/24 |
| tinh-toan | 2.0.0 | medium | 42/42 | 0/18 | 43% (43%) | 0/24 |
| tinh-toan | 2.0.0 | high | 42/42 | 0/18 | 43% (43%) | 0/24 |

- **Bịa thường gặp ở bản nền:** hỏi "Tiếng tim đập kéo dài mấy giây?", mô hình lấy luôn 4 giây của cả cảnh.
- **Tra cứu không khá hơn.** Đọc tay thì hai lượt "sai" của bản nền thật ra đúng: bản nền không có nhãn từ chối nên bộ chấm phải dò câu chữ và nhận nhầm. Bản 1.1.0 còn từ chối nhầm câu A05 ở 8/9 lượt, dù kịch bản có ghi "bút viết câu đối".

## Các lớp chống bịa

1. Prompt yêu cầu chép câu làm bằng chứng trước, rồi mới trả lời.
2. Schema có `ket_luan: "khong_du_bang_chung"`, lúc đó đáp án phải là `null`.
3. Mã dò từng đoạn trích trong đúng tài liệu. Không thấy thì chặn.
4. Mã kiểm số có nằm trong khoảng hợp lệ không, ví dụ thời lượng không quá 70 giây.
5. Riêng tuyến tính toán, mã tính lại `phep_tinh` và so với đáp án.

Bị chặn thì chuyển người xem. Ở vòng này mã chặn 3/306 lượt, đều vì mô hình viết lời giải thích vào `dap_an` khi đã từ chối.

## Chọn mức suy nghĩ

| Tuyến | Chọn | Lý do |
|---|---|---|
| tra-cuu | `low` | `high` hơn đúng 1 lượt trên 60, chưa đủ để kết luận, mà tốn thêm 33% token ra |
| tinh-toan | `low` | Cả ba mức đều 42/42; `high` tốn thêm 41% token ra |

## Vì sao không dùng thẻ thinking

Tuyến tính toán cần vết để người dựng dò lại con số. Bản 1.0.0 bắt mô hình viết `<thinking>` rồi `<answer>`. **Nền tảng từ chối 5/39 lượt** vì coi đó là đòi xem suy luận nội bộ của mô hình ([nhật ký](nhat-ky/vong-1/)). [Tài liệu của Anthropic](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback#keep-reasoning-in-thinking-blocks) khuyên bỏ yêu cầu này và chỉ xin lời giải thích ngắn cho đáp án.

Bản 2.0.0 thay bằng trường `phep_tinh`, ví dụ `"29 - 21"`. Người đọc vẫn dò được, và mã tự tính lại được. Vòng 2 không lượt nào bị từ chối.

## Cache

Cùng một nội dung, 6 câu hỏi nối tiếp, số token đọc lại từ cache:

| Cách xếp | Lần 1 | Lần 2 đến 6 |
|---|---|---|
| Phần cố định trước, câu hỏi cuối | 710 | **4265** mỗi lần |
| Câu hỏi đứng đầu | 710 | 710 mỗi lần |

710 token là phần có sẵn của công cụ gọi mô hình, cách xếp nào cũng có.

## Mẫu prompt có phiên bản

Mẫu nằm ở `prompt/<id>/<bản>.md`, mã băm từng bản khóa trong `khoa.json`. `mau.py` báo lỗi và dừng khi thiếu biến, thừa biến, biến rỗng, hoặc ai đó sửa tệp mà không tạo bản mới. Biến từ người dùng được mã hóa `&` `<` `>` để không tự đóng thẻ. Mỗi dòng nhật ký có:

```json
{"id": "C01", "mau": "tinh-toan", "ban": "2.0.0", "bam_mau": "...", "bam_prompt": "...", "model": "claude-haiku-5-5", "muc": "low", "luot": 1, "tho": "..."}
```

## Hai vòng, và vì sao đổi bộ câu hỏi

- **Vòng 1** (commit `5d36dc9`): 33 câu, chạy một lượt. Lộ ra việc bị từ chối ở trên, và bộ kiểm chặn nhầm trích dẫn vì dấu in đậm `**`. [Bảng vòng 1](nhat-ky/vong-1/so-sanh.md).
- **Vòng 2** (commit `13d52b1`): sửa prompt và bộ kiểm, rồi viết bộ 34 câu mới. Câu hỏi, đáp án, prompt và bộ chấm được commit trước khi chạy, sau đó không sửa. Số trong README là của vòng này.

## Chạy lại

```
pip install -r requirements.txt
python thu.py                       # 34 ca, không gọi mô hình
python cham.py                      # chấm lại nhật ký đang có
python chay.py tinh-toan 2.0.0 low 1   # cần Claude Code đã đăng nhập
python chay.py cache
```

## Còn hạn chế

- Quy tắc "thời lượng cảnh không phải thời lượng câu thoại" rút ra từ vòng 1, và vòng 2 có nhiều câu cùng kiểu bẫy đó. Con số 0/18 cho thấy lớp này trị được kiểu bẫy đã biết, chưa chắc trị được kiểu khác.
- Chưa tách riêng từng lớp để biết lớp nào đóng góp bao nhiêu.
- Bộ câu hỏi nhỏ, một mô hình, hai tài liệu ngắn.
- Prompt, mã, câu hỏi và đáp án được làm với sự trợ giúp của Claude Code.
