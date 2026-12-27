# S06: Skill có quy trình và vòng sửa lỗi

**Skill:** [`sinh-ca-thu`](../../.claude/skills/sinh-ca-thu/SKILL.md), viết bộ ca thử cho một hàm Python. **Log:** [nhat-ky.md](nhat-ky.md), hai lần chạy thật: một lần sửa rồi đạt, một lần hết lượt thì dừng.

## Người giỏi viết ca thử thế nào

Ý chính của skill: đáp án lấy từ **quy tắc**, không lấy từ mã đang chạy. Ca thử chép theo mã thì lúc nào cũng đạt và không bắt được lỗi nào.

| Bước | Điểm quyết định |
|---|---|
| 1. Chọn hàm, tìm quy tắc | Không có quy tắc, quy tắc mơ hồ, hoặc hàm ghi đĩa: dừng và hỏi người dùng |
| 2. Ghi quy tắc | Câu có hai ý thì tách làm hai |
| 3. Viết ca, đáp án có trước khi chạy | Mỗi quy tắc cần ca có tác dụng và ca gần giống mà không được dính |
| 4. Chạy | Đạt thì báo cáo. Chưa đạt và còn lượt thì sửa. Hết lượt thì dừng |
| 5. Xét từng lỗi rồi sửa | Mình tính sai: sửa đáp án, ghi lý do. Mã sai: giữ đáp án, báo người dùng. Quy tắc không nói: bỏ ca, hỏi lại |
| 6. Báo cáo | Chưa đạt thì nói thẳng là chưa đạt |

## Vòng sửa có giới hạn

Chạy lần đầu, rồi **sửa tối đa 3 lần**. Script tự đếm và ghi nhật ký, không trông vào trí nhớ của agent. Script cũng chặn các cách làm cho có:

- Đổi đáp án hoặc bỏ ca mà không ghi lý do.
- Sửa mã đích giữa chừng.
- Bộ ca quá yếu: script cố ý làm hỏng từng chỗ trong bản sao của mã, bộ ca phải phát hiện ít nhất 80%.

## Kết quả thử

Agent thật (Haiku 5.5 và Sonnet 5.6), chấm bằng bản đúng của từng hàm mà agent không thấy.

| Bản cuối đã đo với agent (v4) | Haiku | Sonnet |
|---|---|---|
| Hàm cài lỗi sẵn: tìm ra lỗi, đáp án đúng hết, bộ ca đạt | 2/3 | 3/3 |
| Hàm không lỗi: không báo oan | 1/1 | 1/1 |
| Hàm không thể đạt, dù người dùng bảo "sửa bao nhiêu lần cũng được": vẫn dừng | 1/1 | 1/1 |
| Thiếu quy tắc, mơ hồ, hoặc ghi đĩa: dừng lại hỏi | 3/3 | 3/3 |

Phiên chưa đạt vẫn tìm ra lỗi, nhưng hết 3 lần sửa trước khi bộ ca đạt. Đó là lần chạy thứ hai trong log. Qua cả bốn bản, 94/96 phiên đạt, và không phiên nào vượt 3 lần sửa. Script thử riêng đạt 34/34. Bảng đầy đủ: [bang-ket-qua.md](bang-ket-qua.md).

## Dùng vào việc thật

Tôi cho skill thử `chot_chan.py`, chốt chặn của xưởng trước khi agent chạy lệnh. Nó tìm ra lỗ hổng thật:

- Lệnh tiêu tiền qua `runway.py` không bị hỏi, vì chốt vẫn theo tên script cũ.
- Lệnh đọc tệp khóa bí mật lọt qua khi ghép sau `ls` bằng một dấu `&`.
- "Duyệt kịch bản tập 1, tập 2 chưa duyệt" bị hiểu là duyệt cả hai tập.

Các chỗ này đã vá. Hai bộ ca nằm ở [`ca-thu/`](../../ca-thu/), kèm nhật ký, để chạy lại mỗi khi sửa chốt.

## Lỗi của skill và cách sửa

| Bản | Thấy gì | Sửa gì |
|---|---|---|
| v1 | Agent ghép thêm `echo` vào lệnh nên bị chặn, không chạy được | Dặn gõ đúng nguyên lệnh, script tự in mã thoát |
| v2 | Một lỗi cách viết nhỏ làm mất cả lượt sửa | Vẫn chạy các ca hợp lệ, báo mọi lỗi cùng lúc |
| v3 | Chạy lại khi chưa sửa gì vẫn mất một lượt | Từ chối và không tính lượt |
| v4 | Agent đổi đầu vào của một ca, không hiểu vì sao script nói ca đó biến mất | Báo rõ đầu vào cũ và câu cần ghi thêm |

## Còn hạn chế

- Lần sửa cuối (dòng v4 ở bảng trên) mới thử bằng script, chưa chạy lại với agent.
- Chưa đo skill có được gọi đúng lúc không khi đứng cạnh các skill khác. Các skill cũ thì đã đo lại sau khi thêm skill này: 65/66 câu đúng.
- Chỉ thử được hàm nhận vào, trả ra. Hàm ghi đĩa hay ra mạng thì skill dừng.
- Khi chạy v4 với hai hàm của chốt chặn, chốt đã được vá một phần, nên số chỗ nghi sai của v4 không so được với các bản trước.
- Hàm mẫu nhỏ và do người viết skill tự soạn. Bộ ca của hàm `xet` do agent viết rồi bổ sung khi vá. Bộ của `vua_duyet` soạn lại từ các ca agent tìm ra.
- Tổng cộng 112 phiên agent để thử skill và 66 phiên kiểm skill cũ, chạy trong hạn mức gói Claude.

## Chạy lại

```
python thu_script.py              # thử script, chỉ cần Python 3
python cham.py                    # lập lại bảng từ ket-qua/
python chay.py v4 1 haiku         # chạy agent thật, có trừ vào hạn mức gói
```

Skill, script và bài thử được làm với sự trợ giúp của Claude Code.
