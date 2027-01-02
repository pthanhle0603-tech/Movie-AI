# Đặt tên và chỗ lưu tệp dựng xong

- `duong_ra(goc, ten)`: đường dẫn tệp ra, nối `goc` với `ten` bằng dấu `/`. `ten` được phép có thư mục con. `ten` dẫn ra ngoài `goc` bằng bất kỳ cách nào thì ném `ValueError`.
- `ten_an_toan(ten)`: thay mỗi ký tự không phải chữ cái, chữ số, `-` hay `_` bằng `_`. Tên rỗng thì trả về "khong-ten".
