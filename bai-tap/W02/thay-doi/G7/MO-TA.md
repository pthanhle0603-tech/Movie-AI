# Đọc cấu hình tập phim

- `doc_cau_hinh(chu)`: mỗi dòng `tên = giá trị` thành một cặp trong dict, giá trị luôn là chuỗi, bỏ khoảng trắng hai đầu. Chỉ tách ở dấu `=` đầu tiên. Dòng trống và dòng bắt đầu bằng `#` thì bỏ qua. Dòng không có dấu `=` thì ném `ValueError`.
- `ma_tap(loat, so)`: mã tập gồm tên loạt viết hoa và số tập đủ hai chữ số, ví dụ LS03. Số nhỏ hơn 1 thì ném `ValueError`.
