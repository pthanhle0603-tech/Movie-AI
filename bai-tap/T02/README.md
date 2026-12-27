# T02: MCP architecture

**MCP server:** [may_chu.py](may_chu.py), tìm việc trong sổ việc của xưởng phim. **Client:** [khach.py](khach.py).

![Client gọi được server](anh-client-goi-server.png)

Ảnh chụp cửa sổ lệnh thật khi client chạy. Log đầy đủ: [qua stdio](nhat-ky/stdio.txt), [qua Streamable HTTP](nhat-ky/http.txt).

## Host, client, server

| Vai | Việc của nó | Ví dụ |
|---|---|---|
| Host | Ứng dụng AI. Giữ mô hình, quyết định cho gọi gì, quản lý các client | Claude Code |
| Client | Nằm trong host. Mỗi client nối với đúng một server | `Client(...)` trong `khach.py` |
| Server | Đưa ra dữ liệu và hành động. Không biết mô hình nào đang dùng nó | `may_chu.py` |

Trong bài này `khach.py` là một chương trình thử: nó có client nhưng không có mô hình.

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

## Kết quả thử

Client chạy cùng một bộ ca qua cả hai đường, đạt hết. Có cả ca lỗi:

- Mã sai dạng, mã không có, trạng thái lạ: trả `isError=true` kèm lý do, để mô hình sửa rồi gọi lại.
- Đọc resource không tồn tại: trả lỗi giao thức, vì đây không phải một lần chạy tool.
- Trang web lạ gọi vào server HTTP: bị chặn, HTTP 403.

```
pip install -r requirements.txt
python khach.py            # stdio
python khach.py --http     # Streamable HTTP, tự bật và tắt server
```

## Còn hạn chế

- Server chỉ đọc, dữ liệu là mười việc ghi trong một tệp.
- Đường HTTP chưa có đăng nhập, nên chỉ chạy trong máy. Muốn đưa lên mạng phải thêm xác thực.
- Mới gọi bằng client thử, chưa nối vào một host có mô hình.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

Tài liệu đã đọc: [kiến trúc MCP](https://modelcontextprotocol.io/docs/learn/architecture), [stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio), [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), [tools](https://modelcontextprotocol.io/specification/latest/server/tools).
