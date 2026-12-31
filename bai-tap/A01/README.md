# A01: Agent loop

**Code vòng lặp:** [vong_lap.py](vong_lap.py). **Log dừng đúng giới hạn:** [hết lượt](nhat-ky/luot.txt), [hết token](nhat-ky/token.txt), [hết giờ](nhat-ky/giay.txt).

Agent gỡ lỗi CI cho một dự án phụ đề nhỏ ([du-an](du-an)). Dự án có sáu chỗ sai ở ba tệp. Chỗ đầu tiên làm CI đổ ngay khi import, nên phải sửa xong mới thấy các lỗi sau.

## Vòng lặp

1. **Xét giới hạn.** Còn lượt, token và giờ thì mới gọi mô hình.
2. **Mô hình đề xuất** một tool.
3. **Xét stop reason**, rồi host kiểm tham số và chạy tool.
4. **Trả kết quả** cho mô hình, quay lại bước 1.
5. **Đánh giá.** Mô hình nói xong thì host tự chạy lại CI. Đỏ thì trả log về, bắt làm tiếp.

Lần chạy nào cũng kết thúc bằng một kết quả có tên: `xong`, `gioi_han` hoặc `loi`, kèm lý do. Mã thoát là 0, 2, 3. Tool, bộ kiểm hay mô hình văng ngoại lệ cũng vậy.

## Kết quả với Haiku 5.5

| Ca | Giới hạn | Kết quả |
|---|---|---|
| [Đủ giới hạn](nhat-ky/du.txt) | 25 lượt, 200.000 token, 300 giây | Xong: CI xanh sau 16 lượt, 135.165 token, 82 giây |
| [Hết lượt](nhat-ky/luot.txt) | 4 lượt | Dừng ở 4/4 lượt |
| [Hết token](nhat-ky/token.txt) | 15.000 token | Dừng ở 9.402: lượt tới cần khoảng 7.963 nên không gọi |
| [Hết giờ](nhat-ky/giay.txt) | 12 giây | Dừng ở giây 12,2, ngắt giữa lần gọi thứ tư. 0,2 giây là lúc tắt tiến trình |
| [Phản hồi bị cắt](nhat-ky/cat.txt) | 60 token mỗi phản hồi | Gặp `max_tokens` thật, gọi lại với mức gấp đôi. Sau đó dừng vì hết token chung, CI vẫn đỏ |

## Giới hạn

| | Tính thế nào |
|---|---|
| Lượt | Mỗi lần gọi mô hình là một lượt, kể cả lần gọi lại |
| Token | Cộng token vào (gồm cache) và ra. Ước lượng lượt tới trước khi gọi, không đủ thì dừng. Lần gọi không rõ đã tốn bao nhiêu thì trừ mức ước lượng cao nhất |
| Thời gian | Đồng hồ thật, gồm cả lúc tool chạy. Mỗi lần gọi mô hình hay tool chỉ được chờ phần giờ còn lại, hết thì tắt cả cây tiến trình ([tien_trinh.py](tien_trinh.py)) |
| Kẹt | Ba lượt liền cùng một lệnh, cùng một kết quả thì dừng. Log CI bỏ số giây để so được |
| Đặt sai | `None`, số âm, vô cực bị từ chối ngay, vì chúng nghĩa là không có giới hạn |

## Từng stop reason

| Stop reason | Vòng lặp làm gì |
|---|---|
| `tool_use` | Chạy mọi tool được đề xuất, trả đủ kết quả trong một tin |
| `end_turn` | Host kiểm. Đạt mới là xong |
| `max_tokens` | Bỏ phản hồi bị cắt, không chạy tool trong đó. Gọi lại với mức gấp đôi, trần 64.000. Ba lần liền thì dừng |
| `schema_enforcement_failed` | Bỏ phản hồi, gọi lại, ba lần liền thì dừng |
| `pause_turn` | Gửi lại nguyên phản hồi để mô hình làm tiếp |
| `refusal` | Dừng, ghi lý do, không gọi lại |
| `model_context_window_exceeded` | Dừng, báo hết ngữ cảnh |
| `stop_sequence` | Dừng, báo lỗi, vì vòng lặp không đặt chuỗi dừng nào |
| Giá trị lạ hoặc trống | Dừng, ghi nguyên giá trị nhận được |

`tool_use` mà không có tool nào, hoặc `end_turn` mà lại kèm tool, thì dừng vì phản hồi mâu thuẫn. Phản hồi sai khuôn thì dừng, nói rõ sai chỗ nào. Lỗi mạng thì gọi lại hai lần. Chưa đăng nhập hay sai tên mô hình thì dừng ngay, vì gọi lại cũng vô ích.

## Agent được chạm vào gì

- Làm trên một bản chép. Chỉ sửa được tệp trong `ma/`. Bài thử chỉ đọc, và host so mã băm trước khi công nhận xong.
- Mã mô hình viết sẽ được chạy thật, nên host soát trước: không import ngoài danh sách, không `open`, `eval`, `exec`, không đi vòng tới `sys` qua `re` hay `math`.
- CI chạy với biến môi trường đã lọc và tối đa 20 giây. Có bài thử bị bỏ qua thì không tính là xanh.

## Lỗi tôi tự tìm ra ở bản nộp trước

Bản trước đạt 44/44 ca thử nhưng các ca đó chỉ thử những gì tôi đã nghĩ tới. Tôi viết thêm [32 ca](thu_dao_loi.py) nhắm vào hai tiêu chí của bài, chạy trên cả hai bản. **Bản trước đạt [6/32](nhat-ky/dao-loi-ban-cu.txt), bản này đạt [32/32](nhat-ky/dao-loi-moi.txt).** Những lỗi nặng nhất:

| Bản trước | Bản này |
|---|---|
| Giới hạn 2 giây mà **12 giây** mới dừng, vì tiến trình con còn sống | Tắt cả cây tiến trình, dừng sau 2,2 giây |
| Lần gọi không rõ tốn bao nhiêu bị tính là **0 token** | Trừ mức ước lượng cao nhất |
| Stop reason lạ từ Claude Code vẫn báo **xong** | Dừng, ghi nguyên giá trị nhận được |
| Hết ngữ cảnh bị ghi nhầm thành sai khuôn rồi gọi lại | Dừng, ghi đúng tên |
| Tool, bộ kiểm hay mô hình văng ngoại lệ thì chương trình chết, **không có dòng DỪNG** | Có kết quả, có lý do |
| Bài thử bị bỏ qua mà CI vẫn xanh | Không tính là xanh |

Kiểm lại lỗi trên mã cũ: `python thu_dao_loi.py 8d91207`. Có lúc ra 5/32: log CI cũ có số giây ngẫu nhiên, nên vòng lặp cũ lúc nhận ra kẹt lúc không.

## Kết quả thử

44/44 ca đạt ([log](nhat-ky/thu.txt)), dùng mô hình đóng thế và đồng hồ giả nên chạy lại lúc nào cũng ra như nhau. Mọi stop reason trong bảng đều có ca thử.

```
pip install -r ../T02/requirements.txt
python thu.py            # 44 ca, không gọi mô hình
python thu_dao_loi.py    # 32 ca đào lỗi, không gọi mô hình
python chay.py du        # Haiku thật, cần Claude Code; các ca khác: luot, token, giay, cat
```

## Còn hạn chế

- Haiku được gọi qua Claude Code, không gọi thẳng Messages API. Vòng lặp của Claude Code đã tắt, mỗi lượt là một phiên chỉ trả về một đề xuất. [mo_hinh.py](mo_hinh.py) đổi đề xuất đó thành `tool_use` hoặc `end_turn`.
- Trong các lần chạy thật mới gặp `tool_use`, `end_turn` và `max_tokens`. Các stop reason khác chỉ thử bằng mô hình đóng thế.
- Token lượt tới là ước lượng. Claude Code có lúc tự gọi lại bên trong, làm một lượt tốn gấp đôi, nên vẫn có thể vượt giới hạn trong phạm vi một lượt. Đã thấy một lần như vậy thì các lượt sau ước lượng cao lên theo.
- Mô hình lặp xen kẽ hai lệnh thì chưa tính là kẹt, chỉ giới hạn lượt chặn được.
- Bộ soát mã chặn được các đường vòng tôi nghĩ ra, không phải hộp cát thật.
- Ca đào lỗi do cùng một phía viết mã soạn ra, nên có thể còn lỗi chưa nghĩ tới.
- Mỗi ca chạy một lần, với một mô hình, trên một dự án nhỏ.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

Tài liệu đã đọc: [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons).
