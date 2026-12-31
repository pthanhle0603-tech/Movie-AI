# A01: Agent loop

**Code vòng lặp:** [vong_lap.py](vong_lap.py). **Log dừng đúng giới hạn:** [hết lượt](nhat-ky/luot.txt), [hết token](nhat-ky/token.txt), [hết giờ](nhat-ky/giay.txt).

Agent gỡ lỗi CI cho một dự án phụ đề nhỏ ([du-an](du-an)). Dự án có sáu chỗ sai ở ba tệp. Chỗ đầu tiên làm CI đổ ngay khi import, nên phải sửa xong mới thấy các lỗi sau.

## Vòng lặp

1. **Xét giới hạn.** Còn lượt, token và giờ thì mới gọi mô hình.
2. **Mô hình đề xuất** một tool.
3. **Xét stop reason**, rồi host kiểm tham số và chạy tool.
4. **Trả kết quả** cho mô hình, quay lại bước 1.
5. **Đánh giá.** Mô hình nói xong thì host tự chạy lại CI. Đỏ thì trả log về, bắt làm tiếp.

Lần chạy nào cũng kết thúc bằng một kết quả có tên: `xong`, `gioi_han` hoặc `loi`, kèm lý do. Mã thoát là 0, 2, 3.

## Kết quả với Haiku 5.5

| Ca | Giới hạn | Kết quả |
|---|---|---|
| [Đủ giới hạn](nhat-ky/du.txt) | 25 lượt, 200.000 token, 300 giây | Xong: CI xanh sau 16 lượt, 140.791 token, 77 giây |
| [Hết lượt](nhat-ky/luot.txt) | 4 lượt | Dừng ở 4/4 lượt |
| [Hết token](nhat-ky/token.txt) | 15.000 token | Dừng ở 9.283: lượt tới cần khoảng 10.977 nên không gọi |
| [Hết giờ](nhat-ky/giay.txt) | 12 giây | Dừng ở giây 12,0, ngắt giữa lần gọi thứ tư |
| [Phản hồi bị cắt](nhat-ky/cat.txt) | 60 token mỗi phản hồi | Gặp `max_tokens` thật, gọi lại với mức gấp đôi. Sau đó dừng vì hết token chung, CI vẫn đỏ |

## Giới hạn

| | Tính thế nào |
|---|---|
| Lượt | Mỗi lần gọi mô hình là một lượt, kể cả lần gọi lại |
| Token | Cộng token vào (gồm cache) và ra. Ước lượng lượt tới trước khi gọi, không đủ thì dừng |
| Thời gian | Đồng hồ thật, gồm cả lúc tool chạy. Mỗi lần gọi mô hình hay tool chỉ được chờ phần giờ còn lại |
| Kẹt | Ba lượt liền cùng một lệnh, cùng một kết quả thì dừng |

## Từng stop reason

| Stop reason | Vòng lặp làm gì |
|---|---|
| `tool_use` | Chạy mọi tool được đề xuất, trả đủ kết quả trong một tin |
| `end_turn` | Host kiểm. Đạt mới là xong |
| `max_tokens` | Bỏ phản hồi bị cắt, không chạy tool trong đó. Gọi lại với mức gấp đôi, ba lần liền thì dừng |
| `schema_enforcement_failed` | Bỏ phản hồi, gọi lại, ba lần liền thì dừng |
| `pause_turn` | Gửi lại nguyên phản hồi để mô hình làm tiếp |
| `refusal` | Dừng, ghi lý do, không gọi lại |
| `model_context_window_exceeded` | Dừng, báo hết ngữ cảnh |
| `stop_sequence` | Dừng, báo lỗi, vì vòng lặp không đặt chuỗi dừng nào |
| Giá trị lạ hoặc trống | Dừng, ghi nguyên giá trị nhận được |

`tool_use` mà không có tool nào, hoặc `end_turn` mà lại kèm tool, thì dừng vì phản hồi mâu thuẫn. Lỗi mạng thì gọi lại hai lần rồi dừng.

## Agent được chạm vào gì

- Làm trên một bản chép. Chỉ sửa được tệp trong `ma/`. Bài thử chỉ đọc, và host so mã băm trước khi công nhận xong.
- Mã mô hình viết sẽ được chạy thật, nên host soát trước: không import ngoài danh sách, không `open`, `eval`, `exec`.
- CI chạy với biến môi trường đã lọc và tối đa 20 giây.

## Kết quả thử

44/44 ca đạt ([log](nhat-ky/thu.txt)), dùng mô hình đóng thế và đồng hồ giả nên chạy lại lúc nào cũng ra như nhau. Mọi stop reason trong bảng đều có ca thử.

```
pip install -r ../T02/requirements.txt
python thu.py            # 44 ca, không gọi mô hình
python chay.py du        # Haiku thật, cần Claude Code; các ca khác: luot, token, giay, cat
```

## Còn hạn chế

- Haiku được gọi qua Claude Code, không gọi thẳng Messages API. Vòng lặp của Claude Code đã tắt, mỗi lượt là một phiên chỉ trả về một đề xuất. [mo_hinh.py](mo_hinh.py) đổi đề xuất đó thành `tool_use` hoặc `end_turn`.
- Trong các lần chạy thật mới gặp `tool_use`, `end_turn` và `max_tokens`. Các stop reason khác chỉ thử bằng mô hình đóng thế.
- Token lượt tới là ước lượng. Claude Code có lúc tự gọi lại bên trong, làm một lượt tốn gấp đôi, nên vẫn có thể vượt giới hạn trong phạm vi một lượt.
- Bộ soát mã chỉ chặn lỗi vô ý, không phải hộp cát thật.
- Mỗi ca chạy một lần, với một mô hình, trên một dự án nhỏ.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

Tài liệu đã đọc: [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons).
