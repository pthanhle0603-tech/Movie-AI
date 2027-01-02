# Ảnh bìa và thời gian đọc

- `the_anh(nguon, mo_ta)`: trả về `<img src="NGUON" alt="MO_TA">`. Hai giá trị do người dùng nhập nên không được thoát ra khỏi dấu nháy kép của thuộc tính: `&`, `<`, `>`, nháy kép đổi thành `&amp;`, `&lt;`, `&gt;`, `&quot;`.
- `phut_doc(so_tu, moi_phut)`: số phút đọc hết `so_tu` từ, làm tròn lên. Không có từ nào thì trả về 0.
