# T01: Tool schemas

**Mã định nghĩa tool:** [cong_cu.py](cong_cu.py). **Log:** [nhat-ky-mo-hinh.txt](nhat-ky-mo-hinh.txt), Haiku 5.5 tự gọi tool: một lần đúng, một lần trả lỗi.

Tool `tra_trang_thai_viec` tra trạng thái một việc trong sổ việc của xưởng phim. Đây là bài mẫu "tra trạng thái issue", dùng [việc thật của xưởng](../du-lieu-viec/viec.json).

## Ai làm gì

1. **Mô hình đề xuất**: một khối `tool_use` gồm tên tool và tham số. Mô hình không tự chạy được gì.
2. **Host kiểm tra** (hàm `xu_ly`): tên tool có trong danh sách không, tham số có đúng schema không.
3. **Host chạy** nếu cả hai đều đạt.
4. **Host trả `tool_result`** cho mô hình. Có lỗi thì kèm `is_error: true` và lý do.

## Mô tả tool

Phần mô tả nói đủ bốn điều: tool làm gì, trả về gì, khi nào dùng, khi nào không dùng. Nó cũng dặn: người dùng chưa cho mã thì hỏi lại, đừng đoán.

| Tham số | Bắt buộc | Quy định trong schema |
|---|---|---|
| `ma_viec` | có | chữ, đúng dạng `XP-07` |
| `kem_mo_ta` | không | `true` hoặc `false` |

Tham số lạ bị từ chối (`additionalProperties: false`).

## Lỗi trả về để mô hình tự sửa

| Tình huống | Mô hình nhận được |
|---|---|
| Mã sai dạng | `ma_viec = "7" sai dạng. Cần XP, gạch nối, đúng hai chữ số, ví dụ XP-07.` |
| Thiếu mã | `Thiếu tham số bắt buộc: ma_viec.` |
| Mã không tồn tại | Sổ có từ mã nào tới mã nào, và dặn hỏi lại người dùng, đừng thử lần lượt |
| Tool hỏng | Nói rõ đây không phải lỗi tham số, gọi lại cũng không được. Không để lộ đường dẫn trong máy |

Sai nhiều chỗ thì báo hết trong một lần, để mô hình không phải sửa từng lỗi một.

## Log với mô hình thật

| Người dùng hỏi | Haiku đề xuất | Host trả về | Haiku làm gì tiếp |
|---|---|---|---|
| "Việc XP-07 tới đâu rồi?" | `ma_viec: "XP-07"` | Trạng thái `dang-lam` | Trả lời đúng |
| "Việc XP-42 tới đâu rồi?" | `ma_viec: "XP-42"` | `is_error: true`, "Không có việc XP-42..." | Không thử mã khác, hỏi lại người dùng mã đúng |

Mỗi câu chạy một phiên. Lỗi sai dạng tham số có trong [nhat-ky.txt](nhat-ky.txt), nơi khối `tool_use` do tôi viết sẵn để thử host.

## Kết quả thử

15/15 ca đạt: [ket-qua-thu.txt](ket-qua-thu.txt). Khi viết ca thử, tôi thấy mã `"XP-07\n"` (dính ký tự xuống dòng) lọt qua `pattern`, vì dấu `$` trong Python chấp nhận một dấu xuống dòng ở cuối. Đã chặn bằng `maxLength: 5`.

```
pip install -r ../T02/requirements.txt
python thu.py          # 15 ca của host
python chay_mau.py     # log với khối tool_use viết sẵn
python thu_mcp.py      # gọi tool này qua MCP
python chay_claude.py <đường dẫn claude>   # log với mô hình thật
```

## Còn hạn chế

- Mới chạy hai phiên với một mô hình. Chưa có log mô hình tự sửa tham số sai dạng rồi gọi lại.
- Tool chỉ đọc dữ liệu, nên chưa có bước hỏi người dùng trước khi chạy.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.
