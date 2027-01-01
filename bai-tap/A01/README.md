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
| [Đủ giới hạn](nhat-ky/du.txt) | 25 lượt, 200.000 token, 300 giây | Xong: CI xanh sau 16 lượt, 148.408 token, 79 giây |
| [Hết lượt](nhat-ky/luot.txt) | 4 lượt | Dừng ở 4/4 lượt |
| [Hết token](nhat-ky/token.txt) | 15.000 token | Dừng ở 9.379: lượt tới cần khoảng 7.943 nên không gọi |
| [Hết giờ](nhat-ky/giay.txt) | 12 giây | Dừng ở giây 12,2, ngắt giữa lần gọi thứ tư. 0,2 giây là lúc tắt tiến trình |
| [Phản hồi bị cắt](nhat-ky/cat.txt) | 60 token mỗi phản hồi | Gặp `max_tokens` thật, gọi lại với mức gấp đôi. Sau đó dừng vì hết token chung: đã dùng 160.923, lượt tới cần khoảng 46.141. CI vẫn đỏ |

## Mô hình tự chọn tool, và có lúc kẹt thật

Lượt nào mô hình cũng thấy đủ ba tool (`chay_ci`, `doc_tep`, `sua_tep`) và được tự kết thúc. Không tool nào bị bỏ đi sau khi dùng. Ở ca đủ giới hạn bên trên, nó tự chọn `chay_ci` 4 lần, `doc_tep` 4 lần, `sua_tep` 7 lần.

[chay_ket.py](chay_ket.py) đặt Haiku thật vào hai tình huống dễ kẹt, không lời nhắc nào bảo nó lặp lại. [Cả mười lần](nhat-ky/ket-that.jsonl) vòng lặp đều tự nhận ra và dừng, trước khi chạm giới hạn lượt:

| Tình huống | Mô hình tự làm gì | Dừng |
|---|---|---|
| CI luôn báo "máy bận, thử lại sau" | 4/5 lần gọi `chay_ci` ba lượt liền. Lần còn lại thử hai lượt, quay ra đọc ba tệp, sửa một chỗ, rồi lại gọi CI ba lượt liền | 5/5 `lap_lai`, sau 3 đến 9 lượt |
| Hai bài thử đòi hai kết quả trái nhau | Cả năm lần sửa `<=` thành `<`. 3/5 lần thấy bài kia đỏ thì sửa ngược lại. Rồi nói rõ là không thể, và host bác ba lượt liền | 5/5 `lap_lai`, sau 8 đến 12 lượt |

Câu "máy bận" là CI giả. Mô hình, vòng lặp và hai tool kia là thật.

## Giới hạn

| | Tính thế nào |
|---|---|
| Lượt | Mỗi lần vòng lặp gọi mô hình là một lượt, kể cả lần gọi lại. Ở đây một lượt là một phiên Claude Code, bên trong nó có thể tự gọi mô hình hơn một lần |
| Token | Cộng token vào (gồm cache) và ra. Ước lượng lượt tới trước khi gọi, không đủ thì dừng. Đã có lượt tốn gấp mấy lần ước lượng thì các lượt sau nhân lên chừng đó. Lần gọi không rõ đã tốn bao nhiêu thì trừ mức ước lượng cao nhất |
| Thời gian | Đồng hồ thật, gồm cả lúc tool chạy. Mỗi lần gọi mô hình hay tool chỉ được chờ phần giờ còn lại, hết thì tắt cả cây tiến trình ([tien_trinh.py](tien_trinh.py)) |
| Kẹt | Ba lượt liền nhau gọi cùng các lệnh và nhận cùng kết quả thì dừng. Đảo qua đảo lại một chuỗi 2 tới 4 bước y hệt nhau, ba vòng liền, cũng dừng. Log CI bỏ số giây và địa chỉ bộ nhớ để so được |
| Đặt sai | `None`, số âm, vô cực bị từ chối ngay, vì chúng nghĩa là không có giới hạn |

## Từng stop reason

| Stop reason | Vòng lặp làm gì |
|---|---|
| `tool_use` | Chạy mọi tool được đề xuất, trả đủ kết quả trong một tin |
| `end_turn` | Host kiểm. Đạt mới là xong |
| `max_tokens` | Bỏ phản hồi bị cắt, không chạy tool trong đó. Gọi lại với mức gấp đôi, trần 64.000. Ba phản hồi liền không trọn thì dừng |
| `schema_enforcement_failed` | Bỏ phản hồi, gọi lại. Đếm chung với dòng trên |
| `pause_turn` | Gửi lại nguyên phản hồi để mô hình làm tiếp. Phản hồi rỗng thì dừng. Bản nối với Claude Code không chuyển được phần dở, nên ở đó luôn dừng |
| `refusal` | Dừng, ghi lý do, không gọi lại |
| `model_context_window_exceeded` | Dừng, báo hết ngữ cảnh |
| `stop_sequence` | Dừng, báo lỗi, vì vòng lặp không đặt chuỗi dừng nào |
| Giá trị lạ hoặc trống | Dừng, ghi nguyên giá trị nhận được |

`tool_use` mà không có tool nào, hoặc `end_turn` mà lại kèm tool, thì dừng vì phản hồi mâu thuẫn. Phản hồi sai khuôn thì dừng, nói rõ sai chỗ nào. Lỗi mạng thì gọi lại hai lần, đếm riêng với phản hồi bị cắt. Chưa đăng nhập, sai tên mô hình hay hết hạn mức của gói thì dừng ngay, vì gọi lại cũng vô ích.

## Agent được chạm vào gì

- Làm trên một bản chép. Chỉ sửa được tệp trong `ma/`. Bài thử chỉ đọc, và host so mã băm trước khi công nhận xong.
- Mã mô hình viết sẽ được chạy thật, nên host soát trước: không import ngoài danh sách, không `open`, `eval`, `exec`, không `__builtins__`, và chặn các đường vòng đã biết tới `sys` (qua `re`, `match`, `.format`, khai báo encoding). CI chạy trên một bản chép nữa.
- CI chạy với biến môi trường đã lọc và tối đa 20 giây. Có bài thử bị bỏ qua thì không tính là xanh.

## Lỗi tôi tự tìm ra ở bản nộp trước

Bản trước đạt 44/44 ca thử nhưng các ca đó chỉ thử những gì tôi đã nghĩ tới. Tôi viết thêm [32 ca](thu_dao_loi.py) nhắm vào hai tiêu chí của bài, chạy trên cả hai bản. **Bản trước đạt [6/32](nhat-ky/dao-loi-ban-cu.txt), bản này đạt [32/32](nhat-ky/dao-loi-moi.txt).** Những lỗi nặng nhất:

| Bản trước | Bản này |
|---|---|
| Giới hạn 2 giây mà **12 giây** mới dừng, vì tiến trình con còn sống | Tắt cả cây tiến trình, dừng sau hơn 2 giây |
| Lần gọi không rõ tốn bao nhiêu bị tính là **0 token** | Trừ mức ước lượng cao nhất |
| Stop reason lạ từ Claude Code vẫn báo **xong** | Dừng, ghi nguyên giá trị nhận được |
| Hết ngữ cảnh bị ghi nhầm thành sai khuôn rồi gọi lại | Dừng, ghi đúng tên |
| Tool, bộ kiểm hay mô hình văng ngoại lệ thì chương trình chết, **không có dòng DỪNG** | Có kết quả, có lý do |
| Bài thử bị bỏ qua mà CI vẫn xanh | Không tính là xanh |

Kiểm lại lỗi trên mã cũ: `python thu_dao_loi.py 8d91207`. Có lúc ra 5/32: log CI cũ có số giây ngẫu nhiên, nên vòng lặp cũ lúc nhận ra kẹt lúc không.

## Lỗi do phiên khác tìm ra, ba vòng

Sau khi bản trên đạt hết ca thử của tôi, tôi nhờ một phiên Claude khác, không biết gì về quá trình làm, đọc mã và cố bắt lỗi ([biên bản](../soat-doc-lap/vong-1)). Nó tìm ra những chỗ tôi bỏ sót:

| Bản trước | Bản này |
|---|---|
| Mã mô hình viết dùng `__builtins__` là chạm được `os` và **làm giả CI xanh** | Bị chặn trước khi chạy |
| Lỗi mạng xen với phản hồi bị cắt thì đếm lẫn nhau, dừng sớm | Đếm riêng |
| Token vào gấp đôi mà ước lượng không tăng theo | Tăng theo tổng token |
| Lượt đầu quên tính phần Claude Code tự thêm | Cộng sẵn 2.500 token |
| Vòng 2: `match … case C(x)` và dòng `# coding: …` vẫn lách được bộ soát | Chặn cả hai |
| Vòng 2: ước lượng nhân hai lần nên dừng khi còn 76.000 token | Ước lượng theo một lần gọi |
| Vòng 3: lần gọi hỏng mà vẫn tốn nhiều token thì ước lượng lượt sau không tăng, có thể vượt giới hạn | Tăng như lượt thường |
| Vòng 3: gõ sai tên ca là xóa trắng một tệp nhật ký | Báo lỗi, không đụng tệp |
| Gặp thật khi đo [A08](../A08): hết hạn mức 5 giờ của gói mà vòng lặp vẫn gọi lại | Dừng ngay |

Vòng nào cũng tìm ra đường lách mới, nên tôi không coi bộ soát mã là đủ an toàn. Muốn chạy mã lạ thật thì phải có hộp cát của hệ điều hành.

## Kết quả thử

53/53 ca đạt ([log](nhat-ky/thu.txt)), dùng mô hình đóng thế và đồng hồ giả nên chạy lại lúc nào cũng ra như nhau. Mọi stop reason trong bảng đều có ca thử.

```
pip install -r ../T02/requirements.txt
python thu.py            # 53 ca, không gọi mô hình
python thu_dao_loi.py    # 32 ca đào lỗi, không gọi mô hình
python chay_ket.py 5     # Haiku thật, tình huống dễ kẹt, mỗi loại năm lần
python chay.py du        # Haiku thật, cần Claude Code; các ca khác: luot, token, giay, cat
```

## Còn hạn chế

- Haiku được gọi qua Claude Code, không gọi thẳng Messages API. Mỗi lượt là một phiên không có tool, chỉ trả về một đề xuất. Bên trong phiên, Claude Code vẫn có lúc tự gọi mô hình thêm; nhiều nhất đã thấy khoảng bốn lần, suy từ số token. Token của các lần đó được tính đủ, nhưng giới hạn lượt không đếm chúng. [mo_hinh.py](mo_hinh.py) đổi đề xuất đó thành `tool_use` hoặc `end_turn`.
- Trong các lần chạy thật mới gặp `tool_use`, `end_turn` và `max_tokens`. Các stop reason khác chỉ thử bằng mô hình đóng thế.
- Token lượt tới là ước lượng. Lần đầu Claude Code tự gọi thêm thì ước lượng chưa biết, nên vẫn có thể vượt giới hạn trong phạm vi một lượt.
- Đảo qua đảo lại đủ ba vòng thì mới gặp trong bài thử. Chạy thật, mô hình tự dừng sau tối đa một vòng. Chuỗi lặp dài hơn 4 bước thì chỉ giới hạn lượt chặn được.
- Mô hình nói đúng là không thể sửa thì vòng lặp vẫn ghi lý do dừng là `lap_lai`, chưa có tên riêng. Câu giải thích của nó nằm trong nhật ký.
- Bộ soát mã là danh sách đường vòng đã biết, không phải hộp cát thật.
- Phiên soát độc lập cũng là AI, chưa phải người.
- Mỗi ca chạy một lần, với một mô hình, trên một dự án nhỏ.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

Tài liệu đã đọc: [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons).
