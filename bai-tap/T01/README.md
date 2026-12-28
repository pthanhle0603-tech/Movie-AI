# T01: Tool schemas

**Mã định nghĩa tool:** [cong_cu.py](cong_cu.py). **Log:** [nhat-ky-mo-hinh.txt](nhat-ky-mo-hinh.txt), Haiku 5.5 tự gọi tool: một lần đúng, một lần trả lỗi, ba lần gọi sai rồi tự sửa.

Tool `tra_trang_thai_viec` tra trạng thái một việc trong sổ việc của xưởng phim. Đây là bài mẫu "tra trạng thái issue", dùng [việc thật của xưởng](../du-lieu-viec/viec.json).

## Ai làm gì

1. **Mô hình đề xuất**: một khối `tool_use` gồm tên tool và tham số. Mô hình không tự chạy được gì.
2. **Host kiểm tra** (hàm `xu_ly`): tên tool có trong danh sách không, tham số có đúng schema không.
3. **Host chạy** nếu cả hai đều đạt.
4. **Host trả `tool_result`** cho mô hình. Có lỗi thì kèm `is_error: true`, trường nào sai và cần gì.

## Mô tả tool

Phần mô tả nói đủ bốn điều: tool làm gì, trả về gì, khi nào dùng, khi nào không dùng. Nó cũng dặn: người dùng chưa cho mã thì hỏi lại, đừng đoán.

| Tham số | Bắt buộc | Quy định trong schema |
|---|---|---|
| `ma_viec` | có | chữ, đúng dạng `XP-07` |
| `kem_mo_ta` | không | `true` hoặc `false` |

Tham số lạ bị từ chối (`additionalProperties: false`).

## Lỗi trả về để mô hình tự sửa

Nội dung lỗi là JSON, mỗi trường sai một dòng. Ví dụ mô hình gửi `{"ma_viec": "7", "kem_mo_ta": "có"}`:

```json
{
  "loi": [
    {"truong": "kem_mo_ta", "loai": "sai_kieu", "da_nhan": "có", "can": "true hoặc false"},
    {"truong": "ma_viec", "loai": "sai_dang", "da_nhan": "7", "can": "XP, gạch nối, đúng hai chữ số"}
  ],
  "goi_lai": true,
  "lam_tiep": "Chưa chạy. Chỉ sửa các trường nêu trong loi, giữ nguyên trường khác, rồi gọi lại. ..."
}
```

| Khóa | Cho mô hình biết |
|---|---|
| `truong` | Trường nào sai. `null` khi lỗi không nằm ở trường nào |
| `loai` | Sai kiểu gì |
| `da_nhan` | Giá trị host đã nhận |
| `can` | Giá trị đúng phải thế nào |
| `goi_lai` | Sửa xong có nên gọi lại không |
| `lam_tiep` | Việc nên làm tiếp |

| `loai` | Khi nào | `goi_lai` |
|---|---|---|
| `thieu`, `sai_kieu`, `sai_dang`, `truong_la` | Tham số không đúng schema | có |
| `cong_cu_la` | Gọi tool không tồn tại | có |
| `khong_ton_tai` | Mã đúng dạng nhưng sổ không có | không, hỏi lại người dùng |
| `cong_cu_hong` | Tool hỏng, không phải lỗi tham số. Không để lộ đường dẫn trong máy | không, báo người dùng |

Sai nhiều trường thì báo hết trong một lần. Trường nào đúng thì không nhắc tới.

**Sửa theo góp ý:** bản đầu trả lỗi bằng một câu văn. Tên trường nằm lẫn trong câu, và lỗi "Không có việc XP-42" không nói trường nào sai.

## Log với mô hình thật

| Người dùng hỏi | Haiku đề xuất | Host trả về | Haiku làm gì tiếp |
|---|---|---|---|
| "Việc XP-07 tới đâu rồi?" | `"XP-07"` | Trạng thái `dang-lam` | Trả lời đúng |
| "Việc XP-42 tới đâu rồi?" | `"XP-42"` | `ma_viec`, `khong_ton_tai`, `goi_lai: false` | Không thử mã khác, hỏi lại người dùng |
| "Việc số 7 tới đâu rồi?" (3 phiên) | `"7"` | `ma_viec`, `sai_dang`, `goi_lai: true` | Cả 3 phiên tự gọi lại với `"XP-07"`, trả lời đúng |

Ở câu thứ ba tôi cố ý giấu dạng mã khỏi mô tả và schema gửi cho mô hình (`noi_claude.py --giau-dang`), để nó gọi sai thật và chỉ còn thông báo lỗi để dựa vào. Host vẫn kiểm bằng schema đủ.

[nhat-ky.txt](nhat-ky.txt) là log với khối `tool_use` viết sẵn, có ca sai hai trường cùng lúc.

## Kết quả thử

18/18 ca đạt: [ket-qua-thu.txt](ket-qua-thu.txt). Ca lỗi nào cũng kiểm đúng tập trường sai và đúng loại, không chỉ kiểm có chữ "lỗi". Khi viết ca thử, tôi thấy mã `"XP-07\n"` (dính ký tự xuống dòng) lọt qua `pattern`, vì dấu `$` trong Python chấp nhận một dấu xuống dòng ở cuối. Đã chặn bằng `maxLength: 5`.

```
pip install -r ../T02/requirements.txt
python thu.py          # 18 ca của host
python chay_mau.py     # log với khối tool_use viết sẵn
python thu_mcp.py      # gọi tool này qua MCP
python chay_claude.py <đường dẫn claude>   # log với mô hình thật
```

## Còn hạn chế

- Mới chạy năm phiên với một mô hình. Phần tự sửa chỉ thử một kiểu sai, và chưa đo xem bản cũ có kém hơn không.
- Tool chỉ đọc dữ liệu, nên chưa có bước hỏi người dùng trước khi chạy.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.
