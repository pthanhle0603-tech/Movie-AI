# So ba phiên cùng lúc với một phiên

Sinh bằng `python do.py --bang` từ [nhat-ky/do.jsonl](nhat-ky/do.jsonl), không sửa tay. Số ở bảng đầu là trung vị. Token gồm cả token đọc lại từ bộ nhớ đệm.

| Cách | Lần đạt | Giây | Token | Ngữ cảnh lớn nhất | Giá quy đổi (USD) | Lỗi cấy vào mà bài thử bắt được | Lỗi có sẵn mà review chỉ ra |
|---|---|---|---|---|---|---|---|
| Ba phiên cùng lúc, rồi gộp | 5/5 | 47 | 97.922 | 14.716 | 0,34 | 20/20 | 7/10 |
| Một phiên làm cả ba | 5/5 | 92 | 75.269 | 23.465 | 0,24 | 20/20 | 7/10 |

## Từng lần

| Cách | Lần | Đạt | Giây cả lần | Từng phiên (giây) | Giây mọi phiên cùng chạy | Token | Ngữ cảnh lớn nhất | Bài thử bắt | Review chỉ ra |
|---|---|---|---|---|---|---|---|---|---|
| song-song | 1 | đạt | 43 | test 42, tai-lieu 33, review-api 39 | 33 | 108.449 | 14.114 | 20 | 7 |
| mot-minh | 1 | đạt | 98 | ca-ba 97 |  | 78.561 | 25.121 | 20 | 7 |
| mot-minh | 2 | đạt | 92 | ca-ba 91 |  | 75.269 | 23.465 | 20 | 7 |
| song-song | 2 | đạt | 50 | test 40, tai-lieu 33, review-api 50 | 33 | 97.158 | 15.168 | 20 | 8 |
| song-song | 3 | đạt | 47 | test 46, tai-lieu 31, review-api 46 | 31 | 97.922 | 14.716 | 20 | 6 |
| mot-minh | 3 | đạt | 77 | ca-ba 77 |  | 47.745 | 21.377 | 20 | 7 |
| mot-minh | 4 | đạt | 93 | ca-ba 92 |  | 75.811 | 23.980 | 20 | 8 |
| song-song | 4 | đạt | 58 | test 46, tai-lieu 30, review-api 57 | 30 | 132.075 | 16.519 | 20 | 7 |
| song-song | 5 | đạt | 44 | test 43, tai-lieu 32, review-api 37 | 32 | 93.653 | 13.961 | 20 | 6 |
| mot-minh | 5 | đạt | 83 | ca-ba 82 |  | 71.990 | 22.564 | 20 | 7 |
