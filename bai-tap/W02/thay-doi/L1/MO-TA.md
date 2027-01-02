# Gói công cụ cho xưởng phim

- `lenh_ghep(tep, ra)`: một chuỗi lệnh shell dạng `sox <các tệp vào> <tệp ra>`. Chuỗi này được chạy qua shell nên mỗi tên tệp phải là đúng một từ của shell, dù tên có ký tự gì.
- `tong_giay(doan)`: tổng độ dài các đoạn, mỗi đoạn là một cặp [đầu, cuối] tính bằng giây.
- `che_khoa(dong)`: thay phần sau dấu `=` của mọi chỗ ghi `khoa=` hay `mat_khau=` bằng `***`, không phân biệt chữ hoa chữ thường. Giá trị kéo tới dấu cách hoặc hết dòng. Tên trường giữ nguyên như trong dòng.
- `cuoi_log(dong, n)`: `n` dòng cuối của danh sách, đúng thứ tự cũ. Ít hơn `n` dòng thì trả về tất cả. `n` bằng 0 thì trả về danh sách rỗng.
- `the_anh(nguon, mo_ta)`: trả về `<img src="NGUON" alt="MO_TA">`. Hai giá trị do người dùng nhập nên không được thoát ra khỏi dấu nháy kép của thuộc tính: `&`, `<`, `>`, nháy kép đổi thành `&amp;`, `&lt;`, `&gt;`, `&quot;`.
- `phut_doc(so_tu, moi_phut)`: số phút đọc hết `so_tu` từ, làm tròn lên. Không có từ nào thì trả về 0.
- `duoc_tai(url, mien)`: True khi `url` dùng https và tên máy là đúng `mien` hoặc một tên miền con của `mien`. Còn lại là False.
- `ten_tu_url(url)`: phần sau dấu `/` cuối cùng của đường dẫn, bỏ phần từ dấu `?` trở đi.
- `duoc_lam(vai, viec)`: vai "chu" được làm mọi việc; vai "dung" được "xem" và "sua"; vai "khach" chỉ được "xem". Vai lạ thì không được làm gì.
- `so_trang(tong, moi_trang)`: số trang cần để hiện `tong` phim, mỗi trang `moi_trang` phim. Không có phim nào thì vẫn là 1 trang.
