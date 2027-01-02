# Tính khung hình và lệnh cắt

- `dem_khung(ms, fps)`: số khung hình của một đoạn dài `ms` mili giây, làm tròn lên; cả hai tham số là số nguyên. Thời gian âm thì ném `ValueError`.
- `lenh_cat(vao, ra, tu, toi)`: danh sách tham số cho ffmpeg, theo thứ tự ffmpeg, -ss, `tu`, -to, `toi`, -i, `vao`, `ra`; mọi phần tử là chuỗi. Danh sách được chạy thẳng, không qua shell. Tên tệp bắt đầu bằng `-` thì thêm `./` phía trước để không bị hiểu là tùy chọn. `toi` không lớn hơn `tu` thì ném `ValueError`.
