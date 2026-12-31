# A08: Ghi vết và phân loại lỗi

**Vết của các lần chạy:** [vet-that](vet-that) (24 tệp). **Bảng phân loại lỗi:** [KET-QUA.md](KET-QUA.md).

[vet.py](vet.py) bọc quanh vòng lặp của [A01](../A01), không sửa vòng lặp. Mỗi lần chạy có một mã trace và một tệp cùng tên.

| Dòng trong vết | Ghi gì |
|---|---|
| Mở đầu | Việc gì, mô hình nào, giới hạn nào, mã băm của vòng lặp |
| Mỗi lần gọi mô hình | Token vào và ra, độ trễ, stop reason, nội dung trả lời |
| Mỗi lần chạy tool | Tên, tham số, độ trễ, có bị từ chối không, và lần gọi nào đã đề xuất nó |
| Mỗi lần host kiểm | Đạt hay không |
| Kết thúc | **Lý do dừng**, tổng lượt, token, thời gian |

Ghi xuống đĩa ngay sau từng việc. Tiến trình chết giữa chừng thì vết vẫn còn, và thiếu dòng kết thúc nên nhận ra được. Khóa, mật khẩu và tên thư mục người dùng bị che trước khi ghi.

## Lỗi đã gặp

24 lần chạy thật với Haiku 5.5: 18 lần để nguyên giới hạn, 6 lần cố ý siết để có vết của lúc dừng sớm. [phan_loai.py](phan_loai.py) xếp loại bằng luật, không hỏi mô hình.

| Lỗi | Gặp khi để nguyên | Gặp khi ép | Bài học |
|---|---|---|---|
| Claude Code gọi mô hình thêm lần nữa trong một lượt | **66 lần**, ở 15/18 lần chạy | 25 | Khoảng 17% token vào là do các lần gọi thêm này. Không có vết thì không biết |
| Hết ngân sách khi chưa xong | 1 | 6 | Lần tự nhiên đó là do bốn lần gọi thêm ở trên ăn hết token |
| Bài thử xanh mà mã vẫn sai | 1 | 0 | Agent báo xong, host cũng cho qua. Chỉ bài thử ẩn thấy |
| Phản hồi bị cắt | 0 | 8 | Vòng lặp bỏ đi và gọi lại với mức gấp đôi |
| Gọi mô hình quá giờ | 0 | 2 | Ngắt đúng lúc hết giờ |

Mười hai loại khác trong bảng **chưa gặp ở 24 lần này**, tôi ghi rõ như vậy. Riêng lỗi lặp cùng một lệnh đã gặp thật ở [A05](../A05), trước khi có phần ghi vết.

Lỗi nào không khớp luật nào thì vào loại `khong_ro`, không bị bỏ qua.

## Mỗi loại lỗi là một ca đánh giá

[ca.py](ca.py) lấy vết thật ngắn nhất của mỗi loại lỗi làm một ca. Ca chiếu lại đúng từng phản hồi mô hình đã ghi, còn tool và host chạy thật trên mã hiện tại. Kết quả khác đi thì đỏ.

- 5 ca từ vết thật, 12 ca viết tay cho lỗi chưa gặp. Gặp thật rồi thì `python ca.py tao` thay bằng vết thật.
- **Gặp loại lỗi mới mà chưa có ca thì lệnh này đỏ.** Tiêu chí được giữ bằng code, không phải bằng lời hứa.

Tôi cố ý phá bốn chỗ (bỏ giới hạn lặp, phân loại nhầm, host tin lời mô hình, thêm loại lỗi mà quên viết ca): cả bốn lần đều đỏ.

```
python thu.py               # thử phần ghi vết và phân loại, không gọi mô hình
python ca.py                # chiếu lại 17 ca, không gọi mô hình
python bang.py              # dựng lại bảng từ vết
python chay_that.py         # chạy thật, cần Claude Code
```

## Còn hạn chế

- Ca chiếu lại kiểm được **vòng lặp** xử lý lỗi có đúng không. Nó không nói mô hình có còn mắc lỗi đó không. Muốn biết thì phải chạy lại mô hình, như ở [A03](../A03).
- "Gọi thêm lần nữa" suy ra từ số token: tổng của lượt lớn gấp đôi lần gọi cuối. Claude Code không ghi lý do.
- Số token là do Claude Code báo. Độ trễ gồm cả lúc khởi động Claude Code.
- Phần che bí mật bắt theo mẫu và theo tên biến môi trường. Mật khẩu là một từ thường, không nằm sau chữ như `password=`, thì không nhận ra.
- Vết là tệp trên máy, chưa có màn hình xem hay cảnh báo tự động.
- Một mô hình, hai dự án nhỏ. Mô hình khác sẽ có bảng lỗi khác.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.
