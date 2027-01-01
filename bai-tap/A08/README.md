# A08: Ghi vết và phân loại lỗi

**Vết của các lần chạy:** [vet-that](vet-that) (36 tệp). **Bảng phân loại lỗi:** [KET-QUA.md](KET-QUA.md).

[vet.py](vet.py) bọc quanh vòng lặp của [A01](../A01), không sửa vòng lặp. Mỗi lần chạy có một mã trace và một tệp cùng tên.

| Dòng trong vết | Ghi gì |
|---|---|
| Mở đầu | Việc gì, mô hình nào, giới hạn nào, mã băm của vòng lặp |
| Mỗi lần gọi mô hình | Token vào và ra, độ trễ, stop reason, nội dung trả lời |
| Mỗi lần chạy tool | Tên, tham số, độ trễ, có bị từ chối không, và lần gọi nào đã đề xuất nó |
| Mỗi lần host kiểm | Đạt hay không |
| Kết thúc | **Lý do dừng**, tổng lượt, thời gian, token, và phần token nào chỉ là ước lượng |
| Chấm ẩn | Bài thử mô hình không biết, chạy sau khi dừng. 24 lần không ép đều được chấm |

Ghi xuống đĩa ngay sau từng việc. Tiến trình chết giữa chừng thì vết vẫn còn, và thiếu dòng kết thúc nên nhận ra được. Khóa, mật khẩu và tên thư mục người dùng bị che trước khi ghi.

## Lỗi đã gặp

36 lần chạy thật với Haiku 5.5, 545 lần gọi mô hình: 24 lần làm việc bình thường, 12 lần cố ý siết giới hạn để có vết của lúc dừng sớm. [phan_loai.py](phan_loai.py) xếp loại bằng luật, không hỏi mô hình.

| Lỗi | Gặp khi làm bình thường | Gặp khi ép | Bài học |
|---|---|---|---|
| Claude Code gọi mô hình thêm lần nữa trong một lượt | **101 lần**, ở 23/24 lần chạy | 50 | Khoảng 19% token vào là do các lần gọi thêm này. Không có vết thì không biết |
| Lần gọi mô hình hỏng | 24 | 19 | **Gói Claude hết hạn mức 5 giờ giữa chừng**, 12 lần chạy bị dính. Xem dưới |
| Hết ngân sách khi chưa xong | 1 | 9 | Lần tự nhiên đó có năm lượt bị gọi thêm, ăn hết token |
| Phản hồi bị cắt | 0 | 9 | Vòng lặp bỏ đi và gọi lại với mức gấp đôi |
| Mô hình báo xong mà host kiểm chưa đạt | 1 | 0 | Host trả log lại, không tin lời mô hình |
| Bài thử xanh mà mã vẫn sai | 1, ở [đợt đo trước](nhat-ky/lan-1/KET-QUA.md) | 0 | Agent báo xong, host cũng cho qua. Chỉ bài thử ẩn thấy |

**Vết đã giúp sửa một lỗi thật.** 12 lần chạy có `goi_hong`, 9 lần dừng hẳn vì nó, 3 lần chạm giới hạn giờ hay lượt trước. Mở vết ra thấy câu "You've hit your 5-hour limit": hết hạn mức thì phải chờ hàng giờ, vậy mà vòng lặp cứ coi là lỗi tạm thời và gọi lại. Tôi sửa [mo_hinh.py](../A01/mo_hinh.py) để dừng ngay, giữ cả 12 vết đó trong kho, thêm một ca đánh giá cho đúng câu báo đó, rồi chạy bù 12 lần.

Mười hai loại còn lại trong bảng **chưa gặp thật**, tôi ghi rõ như vậy. Riêng lỗi lặp cùng một lệnh đã gặp thật ở [A05](../A05) và [A01](../A01), ngoài các lần chạy có ghi vết ở đây.

Lỗi mà mô hình, tool hay vòng lặp có báo ra nhưng không khớp luật nào thì vào loại `khong_ro`. Lỗi không ai báo ra thì luật không thấy được.

## Mỗi loại lỗi là một ca đánh giá

[ca.py](ca.py) lấy vết thật ngắn nhất của mỗi loại lỗi làm một ca. Ca chiếu lại đúng từng phản hồi mô hình đã ghi, còn tool và host chạy thật trên mã hiện tại. Hai ca phải giả: đĩa hỏng, và bài thử chạy quá giờ (rút ngắn thời gian chờ). Kết quả khác đi thì đỏ.

- 21 ca: 6 loại đã gặp thật đều có ca từ vết thật, 12 loại chưa gặp có ca viết tay, thêm 3 ca viết tay cho nhánh gọi lại và hết hạn mức.
- **Lệnh này đỏ khi** gặp loại lỗi thật mà ca vẫn là ca viết tay, khi có lỗi chưa đặt tên, hoặc khi thêm loại mới mà quên viết ca.

Tôi cố ý phá sáu chỗ, như bỏ giới hạn lặp, phân loại nhầm, host tin lời mô hình, thêm loại lỗi mà quên viết ca: cả sáu lần đều đỏ.

**Một lần bộ chấm của tôi sai:** `goi-ci` bị chấm trượt bài thử ẩn 4/4 lần. Soi ra thì bài thử ẩn đòi một hàm mà dự án đó vốn không có. Tôi sửa bộ chấm, thêm ca thử cho nó, giữ bốn vết chấm oan ở [đây](nhat-ky/cham-sai) và chạy lại bốn lần: đều đạt.

**Phiên khác soát lại** ([vòng 2](../soat-doc-lap/vong-2/A08.json), [vòng 3](../soat-doc-lap/vong-3/A08.json)) còn tìm ra: README viết 12 lần dừng vì hết hạn mức, thật ra 9; token đã đo được của lần gọi hỏng bị tính là ước lượng; bài thử quá giờ bị xếp nhầm loại; tệp vết rỗng làm hỏng cả bảng. Đã sửa, có ca thử.

```
python thu.py               # 50 ca, thử phần ghi vết và phân loại, không gọi mô hình
python ca.py                # chiếu lại 21 ca, không gọi mô hình
python bang.py              # dựng lại bảng từ vết
python chay_that.py         # chạy thật, cần Claude Code
```

## Còn hạn chế

- Ca chiếu lại kiểm được **vòng lặp** xử lý lỗi có đúng không. Nó không nói mô hình có còn mắc lỗi đó không. Muốn biết thì phải chạy lại mô hình, như ở [A03](../A03).
- "Gọi thêm lần nữa" suy ra từ số token: tổng của lượt lớn gấp đôi lần gọi cuối. Claude Code không ghi lý do.
- Số token là do Claude Code báo. Độ trễ gồm cả lúc khởi động Claude Code.
- Phần che bí mật bắt theo mẫu và theo tên biến môi trường. Mật khẩu là một từ thường, không nằm sau chữ như `password=`, thì không nhận ra.
- 24 lần chạy bình thường không cùng giới hạn: 8 lần dùng mức mặc định (25 lượt, 200.000 token), 16 lần của việc dài hơn dùng 60 lượt, 900.000 token. Cột giới hạn trong bảng ghi rõ từng lần.
- Đoạn bị che hay bị cắt thì không chiếu lại nguyên văn được. Nội dung mô hình trả lời được ghi đủ, kết quả tool chỉ ghi 400 ký tự đầu và mã băm.
- Vết là tệp trên máy, chưa có màn hình xem hay cảnh báo tự động.
- Một mô hình, hai dự án nhỏ. Mô hình khác sẽ có bảng lỗi khác.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.
