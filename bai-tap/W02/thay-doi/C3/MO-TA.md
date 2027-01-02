# Xuất danh sách cảnh ra CSV

- `o_csv(chu)`: một ô CSV. Ô bắt đầu bằng `=`, `+`, `-` hay `@` thì thêm một dấu nháy đơn phía trước, để phần mềm bảng tính không chạy nó như công thức. Ô có dấu phẩy, dấu nháy kép hay xuống dòng thì bao bằng nháy kép, nháy kép bên trong viết thành hai.
- `hang_csv(o)`: nối các ô của một hàng bằng dấu phẩy, mỗi ô qua `o_csv`.
