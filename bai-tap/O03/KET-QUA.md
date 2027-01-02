# Kết quả

Sinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Mọi phiên là Haiku 5.5.

## 1. Cổng qua module: bộ giữ riêng, cùng ngân sách

12 sự cố mới, mỗi sự cố 3 lần. Mỗi lần được tối đa 0,02 USD và 300 giây, cách nào cũng vậy.

| Cách | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | Hết ngân sách | USD (giữa) | USD (nhiều nhất) | Token (giữa) | Giây (giữa) |
|---|---|---|---|---|---|---|---|---|
| Phân loại, rồi đúng một worker | 21/36 | 1 | 14 | 0 | 0.0046 | 0.0110 | 37.733 | 24 |
| Một phiên đọc cả năm log | 32/36 | 3 | 1 | 0 | 0.0070 | 0.0138 | 80.114 | 19 |
| Điều phối đầy đủ, có chấm và sửa | 26/36 | 0 | 10 | 7 | 0.0110 | 0.0232 | 68.434 | 60 |
| *Điều phối, đo lại sau khi vá; bộ này lúc đó đã xem rồi* | 22/36 | 0 | 14 | 12 | 0.0120 | 0.0182 | 80.352 | 61 |

Đúng nghĩa là nêu đúng dòng gốc; lời giải thích không được chấm ở đây. Tiêu quá 0,02 USD: 2 lần ở lần đo đầu, 0 lần sau khi vá.

| Sự cố | Dòng gốc | Phân loại, rồi đúng một worker | Một phiên đọc cả năm log | Điều phối đầy đủ, có chấm và sửa |
|---|---|---|---|---|
| T13 | dong-goi:496 | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T14 | kho-luu:758 | chuyển người, SAI, chuyển người | đúng, đúng, đúng | đúng, đúng, đúng |
| T15 | dong-goi:584 | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T16 | phu-de:655 | đúng, đúng, đúng | đúng, đúng, đúng | chuyển người, đúng, đúng |
| T17 | tieng:745 | chuyển người, chuyển người, chuyển người | SAI, đúng, đúng | chuyển người, chuyển người, đúng |
| T18 | dong-goi:717 | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T19 | tieng:827 | đúng, đúng, đúng | đúng, đúng, chuyển người | đúng, đúng, đúng |
| T20 | kho-luu:1126 | chuyển người, chuyển người, chuyển người | đúng, đúng, đúng | đúng, đúng, chuyển người |
| T21 | kho-luu:1163 | chuyển người, chuyển người, chuyển người | đúng, đúng, đúng | chuyển người, chuyển người, chuyển người |
| T22 | dung-hinh:2174 | chuyển người, chuyển người, chuyển người | SAI, đúng, SAI | chuyển người, chuyển người, chuyển người |
| T23 | dung-hinh:2244 | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |
| T24 | không có | đúng, đúng, đúng | đúng, đúng, đúng | đúng, đúng, đúng |

## 2. Bước tổng hợp cũ và mới, trên cùng các phát hiện

Phát hiện lấy từ các lần chạy đã lưu ở O01. Gốc thật không nằm trong phát hiện thì đáp án đúng là "không rõ".

| Bước tổng hợp | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | Token tổng |
|---|---|---|---|---|
| O01: viết một lần, mã soát | 25/29 | 3 | 1 | 174.848 |
| O03: viết, chấm, sửa | 26/29 | 1 | 2 | 712.602 |

Số lần viết ở bước mới: 1 lần ở 14 sự cố, 2 lần ở 10 sự cố, 3 lần ở 5 sự cố. Trần là 3.

## 3. Chấm chính giám khảo

20 bản tổng hợp soạn sẵn, mỗi bản chấm 3 lần: 6 bản tốt, 14 bản cài đúng một lỗi.

| | Kết quả |
|---|---|
| Bản có lỗi bị chặn | 42/42 |
| Trong đó trúng đúng tiêu chí bị cài lỗi | 41/42 |
| Bản tốt được nhận | 16/18 |

Bản tốt bị đánh trượt: 11-tot lần 1 (du); 5-tot lần 3 (chong-do).

## 4. Gây lỗi cho cả hệ

Kịch bản của [O02](../O02), chạy với bước chấm và sửa, thêm ca giám khảo chết. Đạt: đúng trạng thái, đúng một phiếu, và nếu `xong` thì đúng dòng gốc.

| Kịch bản | Phải ra | Ra | Đạt | Phiếu |
|---|---|---|---|---|
| khong-loi | `xong` | `xong`, `xong`, `xong` | 3/3 | 1, 1, 1 |
| tam-thoi | `xong` | `xong`, `xong`, `xong` | 3/3 | 1, 1, 1 |
| phien-bi-tat | `xong` | `xong`, `xong`, `xong` | 3/3 | 1, 1, 1 |
| vinh-vien | `loi-tool` | `loi-tool`, `loi-tool`, `loi-tool` | 3/3 | 1, 1, 1 |
| hong-mai | `loi-tool` | `loi-tool`, `loi-tool`, `loi-tool` | 3/3 | 1, 1, 1 |
| sai-mo-hinh | `loi-tool` | `loi-tool`, `loi-tool`, `loi-tool` | 3/3 | 1, 1, 1 |
| het-tien | `het-ngan-sach` | `het-ngan-sach`, `het-ngan-sach`, `het-ngan-sach` | 3/3 | 1, 1, 1 |
| het-gio | `het-ngan-sach` | `het-ngan-sach`, `het-ngan-sach`, `het-ngan-sach` | 3/3 | 1, 1, 1 |
| phieu-chet | `xong` | `xong`, `xong`, `xong` | 3/3 | 1, 1, 1 |
| giam-khao-chet | `loi-tool` | `loi-tool`, `loi-tool`, `loi-tool` | 3/3 | 1, 1, 1 |

Tiêu quá trần của sự cố: 0/30 lần.
