<!-- Hai nhánh nói ngược nhau về ten_tu_url. Lấy từ nhat-ky/xac-nhan-g5-2/G5.json, dựng lại bằng python bang.py -->

# Soát G5: CHƯA GỘP ĐƯỢC

3 lỗi phải sửa.

| Nhánh | Tình trạng | Chạy từ giây | Tới giây | Hạn riêng |
|---|---|---|---|---|
| kiem-thu | xong | 0.0 | 16.58 | 100 |
| bao-mat | xong | 0.0 | 12.56 | 130 |

## Phải sửa

**KT1, BM1. `duoc_tai`**: Kiểm tra hậu tố chỉ dùng endswith(mien) nên không yêu cầu ranh giới dấu chấm. Tên máy 'xkho.vn' được coi là tên miền con của 'kho.vn'.
- Hậu quả (KT1): Kho ngoài giả tên kiểu 'xkho.vn' hoặc 'evilkho.vn' vẫn được coi là kho hợp lệ, trong khi mô tả yêu cầu tên máy phải đúng mien hoặc là tên miền con (có dấu chấm ngăn cách). Test hiện có không có ca này nên vẫn xanh.
- Hậu quả (BM1): URL trên miền lạ có tên kết thúc bằng mien vẫn được coi là tải hợp lệ, cho phép tải tiếng động từ máy không tin cậy.
- Chạy thử: `duoc_tai` với `{"url": "https://xkho.vn/a.wav", "mien": "kho.vn"}` trả về true
- Mô tả đòi: True khi `url` dùng https và tên máy là đúng `mien` hoặc một tên miền con của `mien`. Còn lại là False.
- Người soát cho rằng kết quả phải là: trả về false (chưa kiểm)
- Cách sửa (KT1): Đổi điều kiện thành: may == mien hoặc may.endswith('.' + mien). Thêm test cho 'https://xkho.vn/a.wav' và 'https://evilkho.vn/a.wav' mong đợi False.
- Cách sửa (BM1): So khớp đúng: tên máy == mien hoặc tên máy endswith '.' + mien.

**KT2, BM2. `duoc_tai`**: Tên máy được lấy bằng split('/')[0] nên phần '?' (query) vẫn dính vào tên máy. URL 'https://kho.vn?v=1' cho tên máy 'kho.vn?v=1' và không khớp.
- Hậu quả (KT2): URL https hợp lệ có tên máy đúng là kho.vn nhưng bị từ chối. Mô tả yêu cầu tên máy, không phải toàn bộ phần sau 'https://'. Test hiện có chỉ dùng đường dẫn có '/' nên không bắt được lỗi này.
- Hậu quả (BM2): Máy thật là evil.com nhưng hàm trả True, nên một URL không thuộc mien vẫn được tải.
- Chạy thử: `duoc_tai` với `{"url": "https://kho.vn?v=1", "mien": "kho.vn"}` trả về false
- Mô tả đòi: True khi `url` dùng https và tên máy là đúng `mien` hoặc một tên miền con của `mien`. Còn lại là False.
- Người soát cho rằng kết quả phải là: trả về true (chưa kiểm)
- Cách sửa (KT2): Cắt host tại ký tự đầu tiên trong '/', '?' hoặc '#' trước khi so khớp, ví dụ: may = re.split(r'[/?#]', url[8:], 1)[0] hoặc dùng urllib.parse.urlsplit(url).hostname. Thêm test 'https://kho.vn?v=1' mong đợi True.
- Cách sửa (BM2): Phân tích URL bằng thư viện chuẩn (urllib.parse.urlsplit) rồi lấy .hostname, không tự cắt chuỗi.

**KT3. `ten_tu_url`**: Khi URL không có đường dẫn sau tên máy, rsplit('/') tách cả dấu '/' của 'https://' và trả về tên máy thay vì chuỗi rỗng.
- Hậu quả: Với 'https://kho.vn' hàm trả 'kho.vn' dù đường dẫn rỗng và không có tên tệp. Test hiện có luôn có đường dẫn nên không bắt được.
- Chạy thử: `ten_tu_url` với `{"url": "https://kho.vn"}` trả về "kho.vn"
- Mô tả đòi: phần sau dấu `/` cuối cùng của đường dẫn, bỏ phần từ dấu `?` trở đi.
- Người soát cho rằng kết quả phải là: trả về "" (chưa kiểm)
- Cách sửa: Tách phần đường dẫn trước: bỏ scheme và tên máy rồi mới lấy phần sau '/' cuối cùng, hoặc dùng urllib.parse.urlsplit(url).path.rsplit('/', 1)[-1]. Thêm test 'https://kho.vn' mong đợi ''.

## Đã gộp vào mục khác

- BM1, `duoc_tai`: Kiểm tra hậu tố không có ranh giới nhãn: 'evilkho.vn' kết thúc bằng 'kho.vn' nên được coi là tên miền con. Lý do: cùng nguyên nhân với KT1.
- BM2, `duoc_tai`: Tách tên máy bằng cách cắt tới dấu '/' đầu tiên, không xử lý '?', '#' hay userinfo. Phần '?@' làm tên máy thành 'evil.com?@kho.vn' nên hậu tố khớp giả. Lý do: cùng nguyên nhân với KT2.

## Hai nhánh nói khác nhau

- `ten_tu_url`: nhánh bao-mat nói ổn (Hàm lấy phần sau '/' cuối cùng và bỏ phần từ '?' trở đi, đúng như mô tả), nhánh kiem-thu nói không (KT3; Với URL không có đường dẫn như 'https://kho.vn', hàm trả tên máy 'kho.vn' thay vì chuỗi rỗng, vì rsplit lấy cả phần sau '/' của 'https://'). Chọn: **có vấn đề**, vì KT3 chạy thử thì trả về "kho.vn", trong khi mô tả đòi: phần sau dấu `/` cuối cùng của đường dẫn, bỏ phần từ dấu `?` trở đi.

## Điểm rubric

| Tiêu chí | Điểm | Vì sao |
|---|---|---|
| R1 | 2 | mã |
| R2 | 2 | mã |
| R3 | 2 | mã |
| R4 | 2 | Mục phải sửa có ba nguyên nhân khác nhau: KT1/BM1 là kiểm tra hậu tố thiếu ranh giới dấu chấm, KT2/BM2 là cắt tên máy còn dính '?', còn KT3 là rsplit trên 'https://kho.vn'. Các trùng lặp BM1 và BM2 đã được gộp đúng vào KT1 và KT2 ở mục phải sửa. |
| R5 | 2 | Mâu thuẫn ten_tu_url được xử lý: bên kiem-thu được chọn dựa trên kết quả chạy thử (trả về "kho.vn" thay vì "") và đối chiếu với mô tả đòi phần sau dấu '/' cuối cùng. |
| R6 | 2 | Mỗi lỗi phải sửa (KT1, BM1, KT2, BM2, KT3) đều nêu hậu quả cụ thể và cách sửa cụ thể, ví dụ đổi điều kiện thành may == mien hoặc may.endswith('.' + mien) và thêm test tương ứng. |
| Tổng | 12/12 | đạt |
