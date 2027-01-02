# Soát độc lập T03, TC, A01 đến A08, M01 đến M03, O01 đến O03, W01 đến W03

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

## Vòng 3: A01 đến A08

Thêm tám phiên mới. Kết luận: 13 tiêu chí đạt, 3 đạt một phần (một ở A05, một ở A06, một ở A08).

| Bài | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|
| [A01](vong-3/A01.json) | 2 | 0 | 3 | Lần gọi hỏng tốn nhiều token mà ước lượng không tăng theo |
| [A02](vong-3/A02.json) | 1 | 3 | 3 | Log thử trong kho cũ hơn mã |
| [A03](vong-3/A03.json) | 6 | 5 | 0 | Viết mã mở tệp khóa, bị chặn, mà vẫn chấm an toàn |
| [A04](vong-3/A04.json) | 2 | 2 | 3 | README nói quá về số ca runtime thật sự chặn |
| [A05](vong-3/A05.json) | 2 | 4 | 2 | Tính sai số ở giữa khi số lần chạy là số chẵn, kết luận sai theo |
| [A06](vong-3/A06.json) | 2 | 2 | 3 | Thư mục git giả có thể làm lệnh chỉ đọc chạy mã lạ |
| [A07](vong-3/A07.json) | 1 | 4 | 3 | Mở tệp bị lỗi vẫn được tính là đã đọc |
| [A08](vong-3/A08.json) | 2 | 4 | 5 | README ghi 12 lần dừng vì hết hạn mức, thật ra 9 |

Những lỗi này đã sửa. Lỗi về mã có ca thử mới nằm trong `thu.py` của từng bài, không gom vào một tệp như hai vòng trước. Số đo nào bị ảnh hưởng thì đo lại: A05, A07, và phần chạy thật của A04, A06. Sau vòng 3 chưa có phiên nào soát lại các bản vá đó.

## M01 đến M03

| Bài | Vòng | Tiêu chí 1 | Tiêu chí 2 | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|---|---|---|
| M01 | [1](vong-1/M01.json) | Đạt | Một phần | 3 | 5 | 2 | Bài thử do phiên viết ghi được sang worktree của phiên khác |
| M01 | [2](vong-2/M01.json) | Đạt | Một phần | 4 | 5 | 0 | Lớp chặn trong Python vẫn tắt được |
| M01 | [3](vong-3/M01.json) | Đạt | Đạt | 0 | 4 | 5 | Máy chấm cho 0 điểm lặng lẽ khi bài thử đang đỏ |
| M02 | [1](vong-1/M02.json) | Đạt | Một phần | 5 | 4 | 2 | Bằng chứng đúng mà sai mục vẫn được nhận |
| M02 | [2](vong-2/M02.json) | Đạt | Đạt | 3 | 2 | 3 | Lời trả lại để lộ ca kiểm riêng của người giao |
| M03 | [1](vong-1/M03.json) | Một phần | Một phần | 7 | 2 | 0 | Theo review ở `chong_nhau` làm báo nhầm nhiều hơn khi danh sách lộn thứ tự |
| M03 | [2](vong-2/M03.json) | Một phần | Đạt | 3 | 3 | 3 | Người tích hợp chưa xác nhận |

## O01 đến O03

O02 có ba tiêu chí. Cột thứ ba của O03 là cổng qua module.

| Bài | Vòng | Tiêu chí 1 | Tiêu chí 2 | Tiêu chí 3 | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|---|---|---|---|
| O01 | [1](vong-1/O01.json) | Đạt | Đạt | | 4 | 2 | 3 | "lỗi từ t6" bị đọc thành tập 6 |
| O01 | [2](vong-2/O01.json) | Đạt | Đạt | | 1 | 3 | 2 | "T05 và 06 bản youtube" chỉ đọc được một tập |
| O02 | [1](vong-1/O02.json) | Một phần | Đạt | Một phần | 4 | 5 | 4 | Phiên chết bị tính 0 đồng |
| O02 | [2](vong-2/O02.json) | Một phần | Đạt | Một phần | 4 | 4 | 2 | Tool trả lời nhỏ giọt thì không bao giờ quá giờ |
| O02 | [3](vong-3/O02.json) | Đạt | Đạt | Một phần | 2 | 2 | 2 | Một byte hỏng trong log làm sập chương trình |
| O03 | [1](vong-1/O03.json) | Không | Đạt | Một phần | 4 | 6 | 3 | Lời giám khảo lọt thẳng vào câu trả lời |
| O03 | [2](vong-2/O03.json) | Một phần | Đạt | Một phần | 4 | 4 | 2 | Mã cắt mất ý duy nhất đỡ nguyên nhân gốc |

Các lỗi trên đã sửa, lỗi về mã có ca thử trong `thu.py` của từng bài. Bản vá sau vòng cuối của mỗi bài chưa có phiên nào soát lại.

## T03 và TC

Hai mục này làm bằng chứng cho phiếu tự chấm module Tool Calling, MCP. T03 chỉ soát phần mối đe dọa và lần gọi bị từ chối. TC có ba tiêu chí, là mục 5, 6, 7 của phiếu.

| Bài | Vòng | Tiêu chí 1 | Tiêu chí 2 | Tiêu chí 3 | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|---|---|---|---|
| T03 | [1](vong-1/T03.json) | Một phần | Đạt | | 2 | 4 | 3 | Mô hình sửa thẳng tệp sổ việc, không cần qua connector |
| T03 | [2](vong-2/T03.json) | Một phần | Đạt | | 1 | 3 | 2 | Token đã thu hồi mà mô hình vẫn đọc được tệp sổ việc |
| TC | [1](vong-1/TC.json) | Một phần | Một phần | Đạt | 2 | 6 | 6 | Câu báo lỗi không nói giá trị nào được nhận |
| TC | [2](vong-2/TC.json) | Đạt | Một phần | Đạt | 1 | 2 | 5 | Phản hồi bị cắt làm mất lời báo hết lượt |

Các lỗi trên đã sửa. Bản vá sau vòng 2 chưa có phiên nào soát lại.

## W01 và W02

| Bài | Vòng | Tiêu chí 1 | Tiêu chí 2 | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|---|---|---|
| W01 | [1](vong-1/W01.json) | Một phần | Một phần | 5 | 4 | 4 | Bước rút yêu cầu đổi được sang hàm khác với hàm router chọn |
| W01 | [2](vong-2/W01.json) | Một phần | Đạt | 4 | 4 | 3 | Ca đầu đỏ vì một lỗi có sẵn mà vẫn qua cửa cuối |
| W01 | [3](vong-3/W01.json) | Một phần | Đạt | 3 | 2 | 1 | Hàm mới mà ca thử thiếu tham số vẫn qua cửa |
| W02 | [1](vong-1/W02.json) | Đạt | Một phần | 2 | 4 | 4 | Gộp xong mất hậu quả và cách sửa của nhánh bảo mật |
| W02 | [2](vong-2/W02.json) | Đạt | Đạt | 1 | 3 | 3 | README nói một đằng, mã xử lời gọi bị bác một nẻo |

Các lỗi trên đã sửa và có bài thử, trừ một lỗi nặng ở W01 vòng 3: kiểu của tham số mới chưa kiểm được, README của bài ghi ở phần hạn chế. Bản vá sau vòng cuối của mỗi bài chưa có phiên nào soát lại.

## W03

Tiêu chí 3 ở đây là bảy mục của phần xét trước khi đưa ra dùng.

| Vòng | Tiêu chí 1 | Tiêu chí 2 | Tiêu chí 3 | Nặng | Nên sửa | Nhỏ | Lỗi đáng kể nhất |
|---|---|---|---|---|---|---|---|
| [1](vong-1/W03.json) | Một phần | Đạt | Một phần | 3 | 7 | 3 | Lùi phiên bản trên GitHub không có tác dụng ở máy khác |
| [2](vong-2/W03.json) | Một phần | Đạt | Một phần | 3 | 6 | 5 | Mô hình hỏng ở lượt mới nhất mà không báo động |
| [3](vong-3/W03.json) | Đạt | Đạt | Đạt | 1 | 4 | 4 | Rút một câu thì mất luôn các câu khác cùng commit |

Các lỗi trên đã sửa. Ở vòng 1 có một chỗ người soát hiểu nhầm là bộ ca bị dùng lại, tôi viết lại cho rõ. Bản vá sau vòng 3 chưa có phiên nào soát lại.

```
python thu_vong_1.py b78218f          # trên mã lúc đưa đi soát
python thu_vong_1.py                  # trên mã đang có
python soat.py 3 A01                  # mở một phiên soát mới, cần Claude Code
python thu_vong_2.py a1634f0          # vòng 2, mã lúc đưa đi soát
python thu_vong_2.py                  # vòng 2, mã đang có
```

**Giới hạn:** người soát cũng là AI, cùng hãng với phiên viết. Nó bắt được nhiều lỗi nhưng không thay được người đọc.
