# P01: Từ kịch bản phim ngắn ra tiêu chí nghiệm thu dạng JSON

Prompt này nhận một kịch bản phim dọc dưới một phút và trả về danh sách tiêu chí nghiệm thu (acceptance criteria) theo một schema cố định. Người dựng phim dùng danh sách đó để biết tập phim đã đạt hay chưa.

## Xem gì trước

1. [prompt/user.md](prompt/user.md): prompt chính, chia thẻ XML, mỗi ràng buộc có lý do đi kèm.
2. [output/](output/): 5 output mẫu, nguyên văn mô hình trả về, không sửa tay.
3. [ket-qua-kiem.md](ket-qua-kiem.md): kết quả kiểm 5 output đó bằng chương trình.

## Prompt được ghép thế nào

| Phần | Nằm ở đâu |
|---|---|
| Vai trò và hai luật không đổi | [prompt/system.md](prompt/system.md) |
| Nhiệm vụ, bối cảnh | thẻ `<nhiem_vu>`, `<boi_canh>` |
| 7 ràng buộc, R1 đến R7 | thẻ `<rang_buoc>`, mỗi quy tắc gồm `<noi_dung>` và `<ly_do>` |
| Định dạng output | thẻ `<dinh_dang>`, chèn [schema.json](schema.json) |
| Ví dụ | thẻ `<vi_du>` |
| Dữ liệu | thẻ `<kich_ban>`, tách khỏi phần chỉ dẫn |

## Năm đầu vào

| Bài | Nguồn | Thử điều gì |
|---|---|---|
| 01, 02 | Kịch bản thật của kho này, tập 1 và tập 2 | Trường hợp thường |
| 03 | Viết riêng để thử | Thiếu độ dài và nội dung chữ: phải hỏi lại, không được bịa |
| 04 | Viết riêng để thử | Có hai chỗ tự trái nhau: phải báo, không được tự chọn |
| 05 | Viết riêng để thử | Có câu chèn vào ra lệnh cho AI: phải bỏ qua và báo lại |

## Kết quả

Model `claude-haiku-5-5`, chạy qua Claude Code, không bật chế độ ép schema để thử riêng sức của prompt.

| Lần chạy | Output sạch | Lỗi gặp | Đã sửa gì |
|---|---|---|---|
| 1 | 4/5 | Trích nguồn đổi chữ hoa thành chữ thường. Đọc tay thấy thêm: tiêu chí gộp hai việc, câu hỏi vụn | Sửa R1, R2, R5 |
| 2 | 2/5 | Lấy "60 giây" từ bối cảnh thay vì kịch bản; sót một mâu thuẫn; quên hỏi độ dài | Sửa bối cảnh, R4, R5, R6; siết bộ kiểm |
| 3 (ba lượt a, b, c) | 13/15 | Một trích nguồn sai nguyên văn, một `may_do` không có số | Giữ nguyên prompt |

Lần 1 và 2 ghi theo bộ kiểm hiện tại. Bộ kiểm bản đầu đã để lọt bài 03 ở lần 2, vì chỉ đếm số câu hỏi mà không xem hỏi gì.

Ở lần 3, cả 15 output đều đúng schema và ba ca khó đạt cả 9 lần. Thư mục `output/` là lượt 3a, lượt đầu tiên của prompt cuối và cũng là lượt không có lỗi. Các lượt khác nằm trong [nhat-ky/](nhat-ky/).

## Chạy lại

```
python kiem.py                      # kiểm 5 output đang có, chỉ cần Python 3
python chay.py --ra thu-lai         # gọi mô hình, cần Claude Code đã đăng nhập
python kiem.py thu-lai
```

## Còn hạn chế

- Khoảng một trong bảy output vẫn phạm một quy tắc, nên phải chạy `kiem.py` sau mỗi lần gọi và gọi lại bài hỏng.
- Bộ kiểm không biết tiêu chí có đúng ý kịch bản hay không. Ví dụ bài 02, AC-12 ghi `mat_xem` cho chữ trên màn hình, trong khi AC-03 cùng loại lại ghi `may_do`.
- Bài 04 nhắc lại hai mâu thuẫn trong cả `thieu_thong_tin`, hơi thừa.
- Prompt được sửa dựa trên chính 5 bài này, chưa thử trên kịch bản mới.

Prompt, mã và ba đầu vào thử được làm với sự trợ giúp của Claude Code.
