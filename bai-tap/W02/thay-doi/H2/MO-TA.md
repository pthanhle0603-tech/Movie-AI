# Chia sẻ bản xem trước

- `trang_sau(url, goc)`: địa chỉ chuyển tới sau khi đăng nhập. Chỉ nhận đường dẫn trong cùng trang, tức bắt đầu bằng đúng một dấu `/`. Mọi giá trị khác, kể cả địa chỉ sang trang ngoài, thì trả về `goc`.
- `het_han(tao, bay_gio, han)`: liên kết tạo lúc `tao` còn dùng được trong `han` giây, kể cả giây thứ `han`. Trả về True khi đã hết hạn. Ba tham số là số giây.
