# Mẫu câu thông báo

- `dien_mau(mau, gia_tri)`: thay mỗi chỗ `{ten}` trong `mau` bằng `gia_tri["ten"]`. Chỗ không có trong `gia_tri` thì giữ nguyên. Giá trị được chèn nguyên văn: nếu trong giá trị có chữ trông như `{ten}` thì không thay tiếp.
- `rut_gon(chu, toi_da)`: `chu` dài quá `toi_da` ký tự thì cắt bớt và thêm dấu `…` ở cuối, tổng cộng không quá `toi_da` ký tự. Không quá thì giữ nguyên.
