# T02: MCP architecture

**MCP server:** [may_chu.py](may_chu.py), tìm việc trong sổ việc của xưởng phim. **Client:** [khach.py](khach.py).

![Client gọi được server](anh-client-goi-server.png)

Ảnh chụp cửa sổ lệnh thật khi client chạy. Log đầy đủ: [qua stdio](nhat-ky/stdio.txt), [qua Streamable HTTP](nhat-ky/http.txt), [Claude Code gọi server](nhat-ky/claude.txt).

## Host, client, server

| Vai | Việc của nó | Ví dụ |
|---|---|---|
| Host | Ứng dụng AI. Giữ mô hình, quyết định cho gọi gì, quản lý các client | Claude Code |
| Client | Nằm trong host. Mỗi client nối với đúng một server | `Client(...)` trong `khach.py` |
| Server | Đưa ra dữ liệu và hành động. Không biết mô hình nào đang dùng nó | `may_chu.py` |

`khach.py` là chương trình thử: nó có client nhưng không có mô hình. `chay_claude.py` nối server vào một host thật có mô hình (Claude Code với Haiku 5.5).

## Tools, resources, prompts

Khác nhau ở chỗ **ai quyết định dùng**.

| | Ai quyết định | Để làm gì | Trong server này |
|---|---|---|---|
| Tools | Mô hình | Chạy một hành động có tham số | `tim_viec`, `xem_viec` |
| Resources | Ứng dụng | Đọc dữ liệu theo địa chỉ để đưa vào ngữ cảnh | `viec://so-viec`, `viec://tap/{so}` |
| Prompts | Người dùng | Chọn một mẫu yêu cầu viết sẵn | `bao_cao_tap` |

Cùng một sổ việc: mô hình cần tìm "miệng" thì gọi tool `tim_viec`; ứng dụng muốn đính kèm mọi việc của tập 1 thì đọc resource `viec://tap/1`; người dùng muốn báo cáo thì chọn prompt `bao_cao_tap`.

## stdio hay Streamable HTTP

| | stdio | Streamable HTTP |
|---|---|---|
| Ai bật server | Client bật, server là tiến trình con | Server tự chạy riêng |
| Số client | Thường một | Nhiều |
| Đường đi | stdin và stdout | Gửi POST tới một địa chỉ, trả JSON hoặc luồng SSE |
| Phải lo thêm | stdout chỉ được có tin MCP, log ghi ra stderr | Kiểm tra `Origin`, xác thực; chạy trong máy thì chỉ nghe ở `127.0.0.1` |

- **Dùng stdio** khi công cụ chạy trên chính máy người dùng và chỉ người đó dùng. Sổ việc này là trường hợp đó.
- **Dùng Streamable HTTP** khi server ở máy khác, hoặc nhiều người cùng dùng.

## Lỗi trả về để mô hình tự sửa

Tool lỗi thì `isError=true`, nội dung là JSON, mỗi trường sai một dòng. Ví dụ gọi `tim_viec` với `trang_thai: "xoa"` và `gioi_han: 99`:

```json
{
  "loi": [
    {"truong": "trang_thai", "loai": "gia_tri_la", "da_nhan": "xoa", "can": "một trong: mo, dang-lam, cho-duyet, xong; hoặc bỏ trống"},
    {"truong": "gioi_han", "loai": "ngoai_khoang", "da_nhan": 99, "can": "số nguyên từ 1 tới 10"}
  ],
  "goi_lai": true,
  "lam_tiep": "Chưa chạy. Chỉ sửa các trường nêu trong loi, giữ nguyên trường khác, rồi gọi lại. ..."
}
```

| `loai` | Khi nào | `goi_lai` |
|---|---|---|
| `thieu`, `sai_kieu`, `sai_dang`, `gia_tri_la`, `ngoai_khoang`, `truong_la` | Tham số không đúng schema | có |
| `cong_cu_la` | Gọi tool không tồn tại | có |
| `khong_ton_tai` | Mã đúng dạng nhưng sổ không có | không, tìm bằng `tim_viec` hoặc hỏi lại |
| `cong_cu_hong` | Server hỏng. Chi tiết chỉ nằm trong log của server | không, báo người dùng |

**Sửa theo góp ý của T01:** bản đầu trả nguyên câu lỗi của thư viện, kiểu `1 validation error for xem_viecArguments ma String should match pattern...`. Bản đầu cũng lặng lẽ bỏ qua trường lạ, giờ thì báo.

## Kết quả thử

Client chạy cùng một bộ ca qua cả hai đường, đạt hết: 19 ca qua stdio, 20 ca qua Streamable HTTP. Ca lỗi nào cũng kiểm đúng tập trường sai và đúng loại.

- Chín ca gọi tool sai, có ca sai ba trường cùng lúc.
- Đọc resource không tồn tại: trả lỗi giao thức, vì đây không phải một lần chạy tool.
- Trang web lạ gọi vào server HTTP: bị chặn, HTTP 403.
- Server mất tệp dữ liệu: báo `cong_cu_hong`, không lộ đường dẫn ([log](nhat-ky/server-hong.txt)).

Claude Code gọi server, mỗi câu một phiên:

| Người dùng hỏi | Haiku làm gì |
|---|---|
| Việc nào nói về miệng nhân vật? | Gọi `tim_viec`, trả lời đúng hai việc |
| Gọi `xem_viec` với `ma` là "4", lỗi thì tự sửa | Nhận lỗi `ma`, `sai_dang`, tự gọi lại với `"XP-04"` |
| Xem việc XP-99 | Nhận `khong_ton_tai`, thử `tim_viec`, không thấy thì hỏi lại người dùng |

Câu thứ hai tôi yêu cầu mô hình gõ sai, vì schema đã nói rõ dạng mã nên bình thường nó không gọi sai.

```
pip install -r requirements.txt
python khach.py            # stdio
python khach.py --http     # Streamable HTTP, tự bật và tắt server
python khach.py --hong     # server mất tệp dữ liệu
python chay_claude.py <đường dẫn claude>   # nối vào Claude Code
```

## Còn hạn chế

- Server chỉ đọc, dữ liệu là mười việc ghi trong một tệp.
- Đường HTTP chưa có đăng nhập, nên chỉ chạy trong máy. Muốn đưa lên mạng phải thêm xác thực.
- Mới chạy ba phiên với một mô hình.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

Tài liệu đã đọc: [kiến trúc MCP](https://modelcontextprotocol.io/docs/learn/architecture), [stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio), [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), [tools](https://modelcontextprotocol.io/specification/latest/server/tools).
