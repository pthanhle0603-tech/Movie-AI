# phu_de: công cụ phụ đề của xưởng phim

Một câu phụ đề là một dict: `bat_dau` và `ket_thuc` tính bằng giây, `chu` là lời. Danh sách câu xếp theo giờ bắt đầu. Mọi hàm trả về danh sách mới, không sửa danh sách đưa vào.

## Đổi giờ

- `ra_giay(moc)`: đổi mốc "GG:PP:GG,mmm" thành số giây. Dấu phẩy hay dấu chấm trước phần nghìn giây đều được.
- `ra_moc(giay)`: đổi số giây thành mốc "GG:PP:GG,mmm", làm tròn tới nghìn giây gần nhất. Tròn lên đủ một giây thì cộng sang giây kế. Số âm thì ném `ValueError`.
- `doi_gio(cau, lech)`: dời mọi câu đi `lech` giây, `lech` âm là dời sớm hơn. Mốc nào thành âm thì lấy 0.

## Đọc và ghi

- `doc_srt(noi_dung)`: đọc nội dung tệp .srt. Câu có nhiều dòng chữ thì giữ đủ, nối bằng dấu xuống dòng. Đọc được tệp lưu từ Windows. Khối không có dòng giờ thì bỏ qua, không báo lỗi.
- `ghi_srt(cau)`: ghi thành nội dung .srt, đánh số lại từ 1. Giữa hai câu có một dòng trống. Cuối tệp có đúng một dấu xuống dòng.

## Soát

- `chong_nhau(cau)`: số thứ tự, tính từ 1, của những câu bắt đầu khi câu ngay trước chưa hết. Câu bắt đầu đúng lúc câu trước hết thì không tính là chồng.
- `doc_khong_kip(cau, toi_da=20)`: số thứ tự, tính từ 1, của những câu có nhiều hơn `toi_da` ký tự mỗi giây. Dấu cách cũng tính là ký tự.
- `khoang_lang(cau, toi_thieu=2)`: các khoảng không có lời giữa hai câu liền nhau, dài từ `toi_thieu` giây trở lên, mỗi khoảng là một cặp (từ giây, tới giây). Khoảng dài đúng bằng `toi_thieu` cũng được tính. Lúc trước câu đầu và sau câu cuối không tính.
- `tong_thoi_luong(cau)`: tổng số giây có lời trên màn hình. Hai câu chồng nhau thì đoạn chồng chỉ tính một lần.

## Sửa

- `ngat_dong(chu, toi_da=32)`: ngắt lời thành nhiều dòng, mỗi dòng không quá `toi_da` ký tự, chỉ ngắt ở dấu cách, không làm mất chữ nào. Trả về một chuỗi, các dòng nối bằng dấu xuống dòng. Một từ dài hơn `toi_da` thì để nguyên trên một dòng riêng.
- `loc_trong(cau)`: bỏ những câu không có chữ, kể cả câu chỉ có dấu cách hay xuống dòng.
- `gop_cau_ngan(cau, toi_thieu=1)`: câu ngắn hơn `toi_thieu` giây thì gộp với câu ngay sau nó: lấy giờ bắt đầu của câu ngắn, giờ kết thúc của câu sau, lời nối bằng dấu cách. Câu cuối mà ngắn thì giữ nguyên.
