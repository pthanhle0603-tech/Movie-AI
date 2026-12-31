# Soát độc lập A01 đến A08

Phiên viết mã không tự chấm mình. [soat.py](soat.py) mở một phiên Claude Code mới cho từng bài:

- Phiên đó dùng mô hình khác (Sonnet 5.6), không thấy hội thoại lúc viết, lịch sử git hay kết quả soát trước.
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

```
python thu_vong_1.py b78218f          # trên mã lúc đưa đi soát
python thu_vong_1.py                  # trên mã đang có
python soat.py 3 A01                  # mở một phiên soát mới, cần Claude Code
```

**Giới hạn:** người soát cũng là AI, cùng hãng với phiên viết. Nó bắt được nhiều lỗi nhưng không thay được người đọc.
