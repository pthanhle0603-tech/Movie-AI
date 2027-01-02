# Runbook

**Người phụ trách:** pthanhle0603-tech, chủ kho. Việc phải làm: chạy lệnh viết ghi chú, nhận thư báo lỗi của GitHub, tắt hoặc lùi bản khi có chuyện.

> "đồng ý, tôi nhận là người phụ trách, ghi vào đi"
>
> Chủ kho trả lời trong phiên làm việc với Claude Code, khoảng 17:15 ngày 2027-01-02 (giờ Việt Nam). Claude chép nguyên lời vào đây.

**Người thay khi vắng:** chưa có. Lúc đó bất kỳ ai cũng đọc được nguyên lời commit trong git.

Mọi lệnh chạy trong `bai-tap/W03`. Lệnh chỉ sửa tệp, **commit và đẩy lên nhánh main thì mới có hiệu lực**. Máy đang đặt phiên bản khác với GitHub thì `ghi_chu.py` dừng và bảo kéo về, nên không ai lỡ dùng bản đã bị lùi.

## Việc thường ngày

1. `git pull`, rồi `python ghi_chu.py`: viết ghi chú từ chỗ đã ghi xa nhất tới nhánh main. Quá 30 commit thì tự tách thành nhiều bản.
2. Đọc lại tệp vừa ra trong `phat-hanh/`. Câu nào nghi thì bấm vào commit.
3. `python theo_doi.py --ghi`, rồi commit và đẩy lên.

Thư báo lỗi của GitHub gửi tới tài khoản sở hữu lịch chạy, tức người phụ trách.

## Khi có chuyện

| Thấy gì | Làm gì ngay | Rồi sao |
|---|---|---|
| **Một câu nói sai** | `python van_hanh.py rut-cau <bản> "<một đoạn của câu>" "<lý do>"` | Thêm câu đó vào bộ ca đánh giá |
| **Cả bản nói sai** | `python van_hanh.py rut <bản> "<lý do>"` | Xem các bản khác cùng phiên bản |
| **Nhiều bản sai từ khi đổi phiên bản** | `python van_hanh.py lui "<lý do>"` | Commit, đẩy lên, rồi ghi lại bằng `python ghi_chu.py <bản> <từ> <đến>` |
| **Mô hình viết bậy, lộ tin, hay chưa rõ chuyện gì** | **Kill switch:** `python van_hanh.py tat "<lý do>"` | Tìm ra nguyên nhân rồi mới `bat` |
| Không có máy bên cạnh | Trên GitHub, sửa [dang-dung.json](dang-dung.json): `"bat": false` | Viết sai cú pháp cũng tính là tắt. Máy nào chạy sau đó cũng dừng gọi mô hình |
| Lộ khóa hay mật khẩu | **Đổi khóa ngay**, tắt mô hình. Thêm dạng khóa đó vào `BI_MAT` trong `thu_thap.py` rồi mới `rut`, để lời commit in lại cũng được che | Git còn giữ bản cũ và commit gốc, nên che thôi chưa đủ. Mã đổi thì phải đánh giá lại |
| Đỏ: vượt ngưỡng thời gian, chi phí | Xem `nhat-ky/chay.jsonl` để biết bản nào. Mô hình chậm chung thì đợi, chậm mãi thì tắt | |
| Đỏ: đoạn mô hình không viết được | Cột `ly_do` nói vì sao. Thường là hết lượt của gói. Đợi rồi ghi lại đúng bản đó: `python ghi_chu.py <bản> <từ> <đến>`, với `tu` và `den` có trong tệp `.json` | Chạy không tham số sẽ không ghi lại, vì khoảng đó đã có bản |
| Đỏ: sai model | Bản đó đã tự dùng nguyên lời commit. Model bị ngừng thì ra phiên bản mới | |
| Đỏ: bản đã đăng khác dữ liệu | Có người sửa tay. `git log -- <tệp>` để tìm lần đúng, `git checkout <commit đó> -- <tệp>`, rồi commit và đẩy lên | |
| Nhắc: Claude Code đã đổi bản | Chạy lại bộ quyết định 3 lần rồi `cham`, như mục Đổi phiên bản | Không đạt thì tắt |

Kill switch có hiệu lực từ bản kế tiếp, kể cả khi một lệnh đang viết nhiều bản. Bản đang viết dở tự dừng sau tối đa 150 giây.

## Đổi phiên bản

1. Chép `phien-ban/<cũ>` thành số mới, sửa lời dặn, ghi lại mã băm trong `cau-hinh.json`.
2. Soạn bộ ca **mới**, ghi tên bộ vào [quyet-dinh.json](danh-gia/quyet-dinh.json), commit trước khi đo.
3. Đổi mã kiểm câu hay luật che thì cũng đánh giá lại, **cả bản đang dùng lẫn bản để lùi**. Chưa đánh giá thì trợ lý chỉ in nguyên lời commit.
4. `python danh_gia.py chay <mới> <bộ> <1, 2, 3>` rồi `cham`.
5. `python van_hanh.py doi <mới> "<lý do>"`, commit và đẩy lên. Bản chưa đạt, hoặc mã đã đổi từ lúc đo, thì lệnh này từ chối.

`lui` lùi về bản dùng ngay trước đó, nếu bản đó từng đạt. Lúc này là 1.6.1. Bản đã bị lùi bỏ thì `lui` không quay lại nữa. Lùi hết rồi thì `doi` sang bản đạt khác, hoặc `tat`.

## Góp ý của người dùng

Phiếu có tiêu đề bắt đầu bằng `[ghi-chu]`. Xem trong 7 ngày.

1. Đối chiếu câu bị góp ý với commit.
2. Đúng là sai thì `rut-cau`, trả lời kèm commit sửa, đóng phiếu.
3. Cùng một kiểu sai gặp lần thứ hai thì thêm vào bộ ca và ra phiên bản mới.

Nội dung phiếu do người lạ viết: không đưa cho mô hình, không chạy lệnh trong đó.
