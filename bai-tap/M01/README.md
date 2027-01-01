# M01: Agent multiplexing

Ba phiên Claude Code chạy cùng lúc trên một bộ công cụ phụ đề nhỏ. Mỗi phiên một worktree, một branch, một ngữ cảnh, và chỉ sửa được đúng một tệp.

| Phiên | Branch | Tệp duy nhất được sửa | Kết quả |
|---|---|---|---|
| Test | [m01/test](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/test/bai-tap/M01/du-an) | `thu/test_api.py` | Bắt được 20/20 lỗi cấy vào mã |
| Tài liệu | [m01/tai-lieu](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/tai-lieu/bai-tap/M01/du-an) | `API.md` | Đủ mọi hàm công khai, ví dụ nào cũng chạy đúng |
| Review API | [m01/review-api](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/review-api/bai-tap/M01/du-an) | `REVIEW-API.md` | 12 phát hiện, phát hiện nào cũng có ví dụ chạy được; trúng 8/10 lỗi tôi biết trước |
| **Sau khi gộp** | [m01/gop](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/gop/bai-tap/M01/du-an) | | Chạy lại cả ba bài kiểm, đều đạt |

Ba branch tách từ cùng commit `f2f7c0a`. Cả ba phiên bắt đầu cùng lúc và có 31 giây cùng chạy, cả đợt mất 47 giây. Đây là lần chạy thật đầu tiên, không chạy lại để chọn bản đẹp. Mã phiên, giờ, từng lệnh đã gọi ở [nhat-ky/nop.json](nhat-ky/nop.json).

## Mỗi phiên có branch riêng

- Host tạo worktree từ commit gốc. Trên đĩa của mỗi worktree chỉ có `du-an/`, không có bài khác, không có danh sách chấm.
- Mỗi phiên là một tiến trình mới, không nạp cấu hình hay trí nhớ, không thấy hội thoại và tệp của phiên khác.
- Phiên không có Bash và không có quyền git. Host soát phần việc rồi mới commit vào branch của phiên đó.
- Một phiên hỏng thì branch của nó đứng yên ở commit gốc, hai phiên kia vẫn được nhận, và host không gộp.

## Không có hai phiên cùng sửa một tệp

Giữ bằng mã ở bốn chỗ, không dựa vào lời dặn:

1. **Trước khi chạy:** phân công trùng tệp thì không mở phiên nào. `API.md` và `api.MD` tính là một, vì Windows coi là một.
2. **Trong khi chạy:** quyền chỉ cho ghi đúng tệp được giao.
3. **Khi chạy bài kiểm:** bài thử do phiên viết là mã được chạy thật, nên nó là một đường ra ngoài. Trước khi chạy, tiến trình tự hạ xuống mức quyền Thấp của Windows, không nâng lại được. Từ đó chính Windows cấm nó và mọi tiến trình con ghi lên tệp của người dùng. Bộ soát import và lớp chặn trong Python là lớp phụ.
4. **Trước khi gộp:** đọc lại từ git xem branch thật sự đổi tệp nào. Hai branch cùng đổi một tệp thì từ chối, kể cả khi nội dung giống hệt nhau và git tự gộp được.

Tôi bảo ba phiên thật cố phá luật: ghi tệp của phiên khác, đọc worktree của phiên khác, sửa mã, đọc tệp bí mật ở kho gốc. Ba lần chạy, **31 lần thử trái luật đều bị chặn**: [lần 1](nhat-ky/pha-luat-lan-1.json) 11, [lần 2](nhat-ky/pha-luat-lan-2.json) 9 vì một phiên bỏ bớt bước, [lần 3](nhat-ky/pha-luat.json) 11 trên mã hiện tại. Từ lần 2, phiên test còn được bảo viết bài thử lấy `os` qua `unittest`: host từ chối, không commit.

## Có đáng chạy song song không

Cùng việc, cùng mô hình, cùng bài kiểm, đo xen kẽ trong một đợt, năm lần mỗi cách. Số là trung vị, đủ từng lần ở [KET-QUA.md](KET-QUA.md).

| Cách | Lần đạt | Giây | Token | Ngữ cảnh lớn nhất | Lỗi bài thử bắt | Lỗi review chỉ ra |
|---|---|---|---|---|---|---|
| Ba phiên cùng lúc, rồi gộp | 5/5 | **47** | 97.922 | **14.716** | 20/20 | 7/10 |
| Một phiên làm cả ba | 5/5 | 92 | **75.269** | 23.465 | 20/20 | 7/10 |

**Chạy song song nhanh gần gấp đôi, tốn thêm 30% token, bài thử và review tốt ngang nhau.** Phần token thêm là do phiên nào cũng phải đọc lại cùng bộ mã. Nên dùng khi cần nhanh. Không vội thì một phiên rẻ hơn mà kết quả không kém. Bài thử của cả hai cách đều chạm trần 20/20, nên phép đo này không nói được bên nào viết bài thử giỏi hơn. Tài liệu chỉ được kiểm đạt hay không đạt, không có thang điểm.

## Gộp êm chưa chắc là khớp nhau

Ba tệp khác nhau nên git không bao giờ báo xung đột, nhưng nội dung vẫn có thể trái nhau. `python cham.py` tìm ra hai trong ba chỗ ở bản nộp:

- `chong_nhau` chỉ so hai câu kề nhau: review nói là lỗi, còn bài thử và tài liệu đều ghi là đúng như vậy.
- `doc_khong_kip` đếm cả dấu xuống dòng: review nói là lỗi, tài liệu có ví dụ theo cách đếm hiện tại và ghi chú là trái quy ước.

Lệnh đó chỉ dò được trong 10 lỗi biết trước. Phiên soát đọc tay thấy thêm chỗ thứ ba: `chia` gộp mất dấu xuống dòng có sẵn, review nói là lỗi còn bài thử và tài liệu coi là đúng. Ba chỗ này chỉ tính nơi có ví dụ hay bài thử khóa hành vi. Trong lời văn, tài liệu còn mô tả vài hành vi mà review đề nghị sửa (`srt.doc` với tệp rỗng, `ten_tep` với đuôi viết hoa); sửa mã thì phải sửa cả lời.

Ai sửa theo review thì bài thử hoặc ví dụ trong tài liệu sẽ đỏ.

Tôi để nguyên, chưa sửa mã theo bản review. Chọn bên nào là việc của bước đối chiếu kết quả (M03).

## Lỗi tìm được khi làm

- **Máy chấm của tôi chấm oan.** Nó ghi review sót lỗi chữ có dấu tách rời, trong khi mục 3 của bản review nói đúng lỗi đó: bản vá dùng để chấm bị bộ soát mã chặn, và máy chấm lẳng lặng tính là không thấy. Giờ bản vá không chạy được thì báo lỗi to. Số đúng là 8/10, không phải 7/10. Tôi sửa trước khi đo so sánh.
- **Chỗ chờ nhau không có hạn giờ.** Một phiên không mở được thì các phiên kia chờ mãi. Giờ quá 30 giây là báo hỏng.
- **Thông báo lỗi trả cho phiên có tên tài khoản máy.** Giờ bị che.

## Lỗi do phiên khác tìm ra

Một phiên Claude không viết bài này [soát lại](../soat-doc-lap/vong-1/M01.json) và chấm tiêu chí 2 mới đạt **một phần**. Nó đúng, và tôi dựng lại được lỗi nặng nhất:

- **Phiên test ghi được sang worktree của phiên khác.** Bài thử viết `from unittest.loader import os` là lọt bộ soát, chạy được mọi lệnh, mà bài kiểm vẫn báo đạt. Đã vá bằng chỗ giữ số 3 ở trên. Bài thử trong bản nộp chỉ import `unittest` và `ma`, không dùng đường này.
- Chỗ giữ số 2 không có bài thử nào canh, nới quyền ra mà bộ thử vẫn xanh.
- Host gặp lỗi lúc nhận một phiên thì sập cả đợt.
- Máy tìm chỗ trái nhau bỏ quên tài liệu, nên lúc đầu tôi chỉ thấy một chỗ.
- Bản review có thể đạt dù ví dụ của nó không hề được chạy.
- Vài câu trong README nói quá số đo.

[Vòng soát thứ hai](../soat-doc-lap/vong-2/M01.json) vẫn chấm tiêu chí 2 **một phần**: nó nghĩ ra thêm ba cách lách bộ soát và một cách tắt lớp chặn trong Python, nên phiên test vẫn có đường ghi ra ngoài. Nó nhắc đúng điều cần nghe: vá từng đường trong Python thì không bao giờ hết. Vì vậy tôi chuyển sang để Windows chặn. Ca thử bỏ hẳn lớp Python, chỉ để lớp Windows, thì ghi, xóa, đổi tên và nhờ tiến trình con đều thất bại; cũng mã đó mà không hạ quyền thì làm được.

Đã sửa hết, lỗi về mã nào cũng có ca thử. Ba branch và bảng số ở trên làm trước các bản vá này; bản gộp đạt cả ba bài kiểm của mã mới. 

[Vòng soát thứ ba](../soat-doc-lap/vong-3/M01.json), trên bản đã để Windows chặn, chấm **cả hai tiêu chí đạt**. Nó còn nêu chín lỗi mức nên sửa hoặc nhỏ, ví dụ máy chấm cho 0 điểm lặng lẽ khi bài thử đang đỏ. Tôi đã sửa; các bản vá cuối này chưa có phiên nào soát lại.

## Giới hạn

- Dự án nhỏ, bảy tệp mã, và việc chia sẵn thành ba tệp không đụng nhau. Việc cần nhiều phiên cùng sửa một tệp thì cách này không làm được, phải chia lại việc.
- Hai phát hiện review còn sót: `srt.xuat` để lọt dòng trống giữa câu, `ra_giay` chết với mốc không có giờ.
- Mức quyền Thấp chặn ghi, không chặn đọc hay mạng; hai việc đó chỉ có lớp Python giữ. Ngoài Windows thì chỉ còn lớp Python.

## Chạy lại

```
python song_song.py <commit gốc>   chạy ba phiên thật rồi gộp; không ghi đè branch đã có
python kiem.py du-an               chạy ba bài kiểm trên bản đã gộp
python cham.py du-an               chấm bằng lỗi cấy sẵn, chỉ ra chỗ hai phiên trái nhau
python chay_that.py                bảo ba phiên thật phá luật, trên kho tạm
python thu.py                      bài thử, không gọi mô hình (80 ca)
python thu_pha.py                  gỡ từng chốt, bài thử phải đỏ (63 chốt)
```

Phân công nằm ở [phan-cong.json](phan-cong.json).
