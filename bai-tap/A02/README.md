# A02: Planning & state

**Kế hoạch và trạng thái:** lúc bị tắt ([KE-HOACH.md](nhat-ky/luc-tat/KE-HOACH.md), [ke-hoach.json](nhat-ky/luc-tat/ke-hoach.json), [tien-do.json](nhat-ky/luc-tat/tien-do.json)) và lúc xong ([KE-HOACH.md](nhat-ky/xong/KE-HOACH.md), [tien-do.json](nhat-ky/xong/tien-do.json)). **Log chạy tiếp sau khi dừng giữa chừng:** [tat-roi-chay-tiep.txt](nhat-ky/tat-roi-chay-tiep.txt).

Agent tách lại mã nhiều tệp. Trong [du-an](du-an), năm tệp chép cùng một đoạn đổi giờ. Agent gom đoạn đó về một tệp chung, giữ nguyên hành vi, CI luôn xanh.

## Lần chạy thật với Haiku 5.5

| | Chuyện gì xảy ra |
|---|---|
| Lần chạy 1 | Lập kế hoạch 6 bước, xong bước 1 và 2. Đang sửa `ma/doi.py` ở bước 3 thì tiến trình bị tắt ngang |
| Trên đĩa | Xong tới bước 2, bước 3 đang dở, đã dùng 139.554 token |
| Lần chạy 2, cùng lệnh | Trả `ma/doi.py` về điểm dừng 2, làm bước 3 tới 6. Không làm lại bước 1, 2 |
| Kết quả | CI xanh, chỉ còn tệp chung biết đổi giờ. Tổng 47 lượt, 268.492 token |

Tiến trình thứ hai không có gì trong bộ nhớ từ lần đầu. Mọi thứ nó biết đều đọc từ đĩa.

## Lưu gì

| Tệp | Nội dung | Ghi khi nào |
|---|---|---|
| `ke-hoach.json` | Mục tiêu, các bước. Có mã băm, chốt rồi không sửa | Một lần |
| `tien-do.json` | Bước đã xong, bước đang làm, mã băm từng tệp, lượt và token đã dùng | Sau mỗi lượt và mỗi bước |
| `diem-dung/N/` | Bản chép mã sau bước N | Sau mỗi bước |
| `KE-HOACH.md` | Hai tệp đầu viết lại cho người đọc | Cùng lúc với tiến độ |

- **Tắt lúc nào cũng còn một bản trọn vẹn.** Mỗi tệp ghi ra bản tạm rồi mới đổi tên đè lên. Điểm dừng được chép xong thì `tien-do.json` mới trỏ sang.
- **Bước dở thì bỏ, làm lại từ điểm dừng.** Không cố đoán xem nó đã làm được bao nhiêu.
- **Chỉ xóa phần dở của chính agent.** Nếu tệp khác bị người dùng sửa giữa chừng thì dừng và báo, không ghi đè.
- **Giới hạn chung cộng dồn.** Tắt rồi chạy lại không được cấp thêm lượt hay token.

## Giữ mục tiêu qua nhiều bước

- Mô hình nộp kế hoạch qua một tool. Thiếu tệp, thừa tệp hay sai thứ tự thì host trả lại, kèm lý do.
- Mỗi bước là một vòng lặp của [A01](../A01) với ngữ cảnh mới. Đề bài gồm mục tiêu chung, cả kế hoạch có đánh dấu, và tên hàm đang có trong tệp chung.
- Mỗi bước chỉ sửa được đúng một tệp. Host quyết định bước đã xong: CI xanh và tệp không còn tự đổi giờ.

## Kết quả thử

29/29 ca đạt ([log](nhat-ky/thu.txt)), dùng mô hình đóng thế:

- Tắt hẳn tiến trình ở chín thời điểm rồi chạy tiếp. Lần nào mã cuối cũng giống từng byte bản chạy liền, và không làm lại bước đã xong.
- Tắt bốn lần liền trong một việc.
- Người dùng sửa tệp khác, kế hoạch bị sửa, `tien-do.json` hỏng, mất điểm dừng: đều dừng, không đụng vào mã.

**Lỗi tìm được khi chạy thật:** ở [lần đầu](nhat-ky/lan-dau-bi-ket.txt), chạy tiếp đúng chỗ nhưng kẹt ở bước 3. Haiku viết `from thoi_gian import ...`, tool từ chối mà không nói phải viết `from ma.thoi_gian`, nên nó tưởng bị cấm. Tôi sửa câu báo lỗi, thêm một ca thử, rồi chạy lại từ đầu.

**Lỗi tìm được khi soát mã:** token của bước bị tắt ngang không được tính vào giới hạn chung. Giờ lưu sau từng lượt.

```
pip install -r ../T02/requirements.txt
python thu.py                 # 29 ca, không gọi mô hình
python tach_lai.py <thư mục>  # Haiku thật, cần Claude Code. Tắt lúc nào cũng được, gõ lại lệnh này để chạy tiếp
python chay_tat.py            # chạy, tự tắt ngang ở bước 3, rồi chạy tiếp
```

## Còn hạn chế

- Tắt trong lúc lập kế hoạch thì phải lập lại từ đầu, và token của phần đó không được tính.
- Lượt đang chờ mô hình trả lời lúc bị tắt cũng không được tính.
- Kế hoạch chốt rồi không tự đổi. Giữa chừng thấy kế hoạch sai thì phải bắt đầu lại.
- Không chặn hai tiến trình cùng chạy trên một thư mục.
- Lần chạy thật bị tắt mới làm trọn vẹn một lần, với một mô hình, trên một dự án nhỏ.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.
