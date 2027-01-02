# Gói công cụ cho xưởng phim

- `dong_lenh_loc(chu)`: bộ lọc `drawtext=text='CHU'` cho ffmpeg. Trong `chu`, mỗi dấu gạch chéo ngược, nháy đơn, dấu hai chấm và dấu phần trăm đều được thêm một dấu gạch chéo ngược phía trước.
- `moc(giay)`: số giây nguyên thành chữ dạng `PP:GG`, mỗi phần đủ hai chữ số. Từ 3600 giây trở lên thì dạng `G:PP:GG`, phần giờ không thêm số 0.
- `trang_sau(url, goc)`: địa chỉ chuyển tới sau khi đăng nhập. Chỉ nhận đường dẫn trong cùng trang, tức bắt đầu bằng đúng một dấu `/`. Mọi giá trị khác, kể cả địa chỉ sang trang ngoài, thì trả về `goc`.
- `het_han(tao, bay_gio, han)`: liên kết tạo lúc `tao` còn dùng được trong `han` giây, kể cả giây thứ `han`. Trả về True khi đã hết hạn. Ba tham số là số giây.
- `nhan_tep(ten, kb)`: True khi tệp có đuôi cuối cùng là `.wav`, `.mp3` hoặc `.ogg`, không phân biệt chữ hoa chữ thường, và nặng hơn 0 và không quá 5000 KB.
- `ten_luu(ma, ten)`: tên lưu dạng `MA-TEN`, trong đó `ten` chỉ giữ phần sau dấu `/` hoặc dấu gạch chéo ngược cuối cùng.
- `dien_mau(mau, gia_tri)`: thay mỗi chỗ `{ten}` trong `mau` bằng `gia_tri["ten"]`. Chỗ không có trong `gia_tri` thì giữ nguyên. Giá trị được chèn nguyên văn: nếu trong giá trị có chữ trông như `{ten}` thì không thay tiếp.
- `rut_gon(chu, toi_da)`: `chu` dài quá `toi_da` ký tự thì cắt bớt và thêm dấu `…` ở cuối, tổng cộng không quá `toi_da` ký tự. Không quá thì giữ nguyên.
