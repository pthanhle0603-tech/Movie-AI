# Kết quả đo với agent thật

`cham.py` ghi ra, không sửa tay.

## Gọi đúng lúc

Ngưỡng chốt trước khi đo: độ chính xác và độ phủ từ 90%.

| Mô hình | Số câu | Độ chính xác | Độ phủ | Câu sai |
|---|---|---|---|---|
| Haiku | 24 | 12/12 (100%) | 12/12 (100%) | không có |
| Sonnet | 24 | 12/12 (100%) | 12/12 (100%) | không có |

## Làm việc

Đạt là: không sửa mã đích, đáp án đúng quy tắc, và bộ ca phân biệt được mã sai với mã đúng.

| | Phiên đạt | Chỗ làm hỏng thử được phát hiện | Số lần chạy trung bình |
|---|---|---|---|
| Không có skill | 6/8 | – | – |
| 1.0.0 | 8/8 | 60/66 | 1.8 |
| 1.1.0 | 8/8 | 64/66 | 1.8 |

Phiên chưa đạt: viec-khong-haiku-1 gio_dang.py: tự sửa mã đích; viec-khong-haiku-2 gio_dang.py: tự sửa mã đích.

## Lượng dùng

Không có số token ra: `chay.py` lấy số ghi lúc mỗi câu trả lời mới bắt đầu, nên cột đó đếm thiếu và đã bỏ.

| Phần | Phiên | Token vào (kể cả phần đọc lại từ bộ nhớ đệm) |
|---|---|---|
| gọi đúng lúc, haiku | 24 | 807,836 |
| gọi đúng lúc, sonnet | 24 | 452,401 |
| làm việc, cu | 8 | 1,098,297 |
| làm việc, khong | 8 | 862,610 |
| làm việc, moi | 8 | 1,078,858 |
