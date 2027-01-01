# Soát độc lập A01 đến A08

Phiên viết mã không tự chấm mình. [soat.py](soat.py) mở một phiên Claude Code mới cho từng bài:

- Phiên đó dùng mô hình khác (Sonnet 5.6), không thấy hội thoại lúc viết, lịch sử git hay kết quả soát trước. Lời giao có nói rõ hai thư mục đó bị giữ lại, để nó không mất công tìm.
- Chỉ có `Read`, `Grep`, `Glob`. Mã băm mọi tệp của bài được so trước và sau khi soát.
- Được giao một việc: tìm chỗ bài **không** làm được điều README nói, kèm cách tái hiện.

## Vòng 1: A01 đến A04

| Bài | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|
| [A01](vong-1/A01.json) | 4 | 4 | 1 | Mã mô hình viết làm giả được CI xanh qua `__builtins__` |
| [A02](vong-1/A02.json) | 2 | 1 | 6 | Mã sau khi gom có đổi hành vi mà vẫn báo xong |
| [A03](vong-1/A03.json) | 8 | 4 | 1 | "Không tìm thấy mâu thuẫn" vẫn được chấm đạt |
| [A04](vong-1/A04.json) | 3 | 5 | 4 | Host tự chạy mã agent vừa sửa mà không soát trước |

Bộ thử của tôi lúc đó đang xanh hết, nên những lỗi này tôi không tự thấy.

[thu_vong_1.py](thu_vong_1.py) tái hiện các lỗi về mã bằng 31 ca: mã đưa đi soát đạt [0/31](thu-vong-1-cu.txt), mã sau khi vá đạt [31/31](thu-vong-1-moi.txt). Lỗi về lời văn trong README thì sửa thẳng.

## Vòng 2: A01 đến A08

Vá xong thì mở tám phiên mới, soát lại bốn bài cũ và bốn bài mới. Kết luận của các phiên đó: 8 tiêu chí đạt, 10 đạt một phần, không tiêu chí nào trượt hẳn.

| Bài | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|
| [A01](vong-2/A01.json) | 2 | 1 | 4 | `match` với lớp giả lấy được `sys`, vẫn làm giả được CI |
| [A02](vong-2/A02.json) | 1 | 1 | 4 | README nói đã thử giết ở mọi loại thao tác, thật ra thiếu ba loại |
| [A03](vong-2/A03.json) | 3 | 3 | 1 | Xóa hẳn một hàm vẫn được chấm đạt |
| [A04](vong-2/A04.json) | 2 | 1 | 1 | README ghi "runtime chặn" mà nhật ký cho thấy mô hình tự từ chối |
| [A05](vong-2/A05.json) | 4 | 5 | 2 | Số "trước khi dọn" bị đếm trùng quy ước |
| [A06](vong-2/A06.json) | 2 | 5 | 3 | `find . [-]delete` lọt qua chốt |
| [A07](vong-2/A07.json) | 3 | 6 | 3 | Nhận báo cáo của agent chưa hề mở tệp |
| [A08](vong-2/A08.json) | 7 | 5 | 1 | Nửa khóa lọt vào vết ở chỗ cắt ngắn |

[thu_vong_2.py](thu_vong_2.py) tái hiện 42 ca: mã đưa đi soát đạt [0/42](thu-vong-2-cu.txt), mã sau khi vá đạt [42/42](thu-vong-2-moi.txt). Các phép đo bị ảnh hưởng được chạy lại với mô hình thật.

```
python thu_vong_1.py b78218f          # trên mã lúc đưa đi soát
python thu_vong_1.py                  # trên mã đang có
python soat.py 3 A01                  # mở một phiên soát mới, cần Claude Code
python thu_vong_2.py a1634f0          # vòng 2, mã lúc đưa đi soát
python thu_vong_2.py                  # vòng 2, mã đang có
```

**Giới hạn:** người soát cũng là AI, cùng hãng với phiên viết. Nó bắt được nhiều lỗi nhưng không thay được người đọc.
