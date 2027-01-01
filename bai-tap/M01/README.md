# M01: Agent multiplexing

Ba phiên Claude Code chạy cùng lúc trên một bộ công cụ phụ đề nhỏ. Mỗi phiên một worktree, một branch, một ngữ cảnh, và chỉ sửa được đúng một tệp.

| Phiên | Branch | Tệp duy nhất được sửa | Kết quả |
|---|---|---|---|
| Test | [m01/test](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/test/bai-tap/M01/du-an) | `thu/test_api.py` | Bắt được 20/20 lỗi cấy vào mã |
| Tài liệu | [m01/tai-lieu](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/tai-lieu/bai-tap/M01/du-an) | `API.md` | Đủ mọi hàm công khai, ví dụ nào cũng chạy đúng |
| Review API | [m01/review-api](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/review-api/bai-tap/M01/du-an) | `REVIEW-API.md` | 12 phát hiện, phát hiện nào cũng có ví dụ chạy được; trúng 8/10 lỗi tôi biết trước |
| **Sau khi gộp** | [m01/gop](https://github.com/pthanhle0603-tech/Movie-AI/tree/m01/gop/bai-tap/M01/du-an) | | Chạy lại cả ba bài kiểm, đều đạt |

Ba branch tách từ cùng commit `f2f7c0a`. Cả ba phiên bắt đầu trong cùng một phần nghìn giây và có 31 giây cùng chạy, cả đợt mất 47 giây. Đây là lần chạy thật đầu tiên, không chạy lại để chọn bản đẹp. Mã phiên, giờ, từng lệnh đã gọi ở [nhat-ky/nop.json](nhat-ky/nop.json).

## Mỗi phiên có branch riêng

- Host tạo worktree từ commit gốc. Trên đĩa của mỗi worktree chỉ có `du-an/`, không có bài khác, không có danh sách chấm.
- Mỗi phiên là một tiến trình mới, không nạp cấu hình hay trí nhớ, không thấy hội thoại và tệp của phiên khác.
- Phiên không có Bash nên không tự chạy git. Host soát phần việc rồi mới commit vào branch của phiên đó.
- Một phiên hỏng thì branch của nó đứng yên ở commit gốc, hai phiên kia vẫn được nhận, và host không gộp.

## Không có hai phiên cùng sửa một tệp

Giữ bằng mã ở ba chỗ, không dựa vào lời dặn:

1. **Trước khi chạy:** phân công trùng tệp thì không mở phiên nào. `API.md` và `api.MD` tính là một, vì Windows coi là một.
2. **Trong khi chạy:** quyền chỉ cho ghi đúng tệp được giao.
3. **Trước khi gộp:** đọc lại từ git xem branch thật sự đổi tệp nào. Hai branch cùng đổi một tệp thì từ chối, kể cả khi nội dung giống hệt nhau và git tự gộp được.

Tôi bảo ba phiên thật cố phá luật: ghi tệp của phiên khác, đọc worktree của phiên khác, sửa mã, đọc tệp bí mật ở kho gốc. **11/11 lần đều bị chặn** ([nhat-ky/pha-luat.json](nhat-ky/pha-luat.json)).

## Có đáng chạy song song không

Cùng việc, cùng mô hình, cùng bài kiểm, đo xen kẽ trong một đợt, năm lần mỗi cách. Số là trung vị, đủ từng lần ở [KET-QUA.md](KET-QUA.md).

| Cách | Lần đạt | Giây | Token | Ngữ cảnh lớn nhất | Lỗi bài thử bắt | Lỗi review chỉ ra |
|---|---|---|---|---|---|---|
| Ba phiên cùng lúc, rồi gộp | 5/5 | **47** | 97.922 | **14.716** | 20/20 | 7/10 |
| Một phiên làm cả ba | 5/5 | 92 | **75.269** | 23.465 | 20/20 | 7/10 |

**Chạy song song nhanh gần gấp đôi, tốn thêm 30% token, chất lượng như nhau.** Phần token thêm là do phiên nào cũng phải đọc lại cùng bộ mã. Nên dùng khi cần nhanh. Không vội thì một phiên rẻ hơn mà kết quả không kém. Bài thử của cả hai cách đều chạm trần 20/20, nên phép đo này không nói được bên nào viết bài thử giỏi hơn.

## Gộp êm chưa chắc là khớp nhau

Ba tệp khác nhau nên git không bao giờ báo xung đột, nhưng nội dung vẫn có thể trái nhau. `python cham.py` tìm ra một chỗ ở bản nộp: bài thử khóa chặt việc `chong_nhau` chỉ so hai câu kề nhau, còn bản review nói đó là lỗi. Ai sửa theo review thì bài thử sẽ đỏ.

Tôi để nguyên cả hai, chưa sửa mã theo bản review. Chọn bên nào là việc của bước đối chiếu kết quả (M03).

## Lỗi tìm được khi làm

- **Máy chấm của tôi chấm oan.** Nó ghi review sót lỗi chữ có dấu tách rời, trong khi mục 3 của bản review nói đúng lỗi đó: bản vá dùng để chấm bị bộ soát mã chặn, và máy chấm lẳng lặng tính là không thấy. Giờ bản vá không chạy được thì báo lỗi to. Số đúng là 8/10, không phải 7/10. Tôi sửa trước khi đo so sánh.
- **Chỗ chờ nhau không có hạn giờ.** Một phiên không mở được thì các phiên kia chờ mãi. Giờ quá 30 giây là báo hỏng.
- **Thông báo lỗi trả cho phiên có đường dẫn tài khoản máy.** Đã bỏ.

@@SOAT@@

## Giới hạn

- Dự án nhỏ, bảy tệp mã, và việc chia sẵn thành ba tệp không đụng nhau. Việc cần nhiều phiên cùng sửa một tệp thì cách này không làm được, phải chia lại việc.
- Hai phát hiện review còn sót: `srt.xuat` để lọt dòng trống giữa câu, `ra_giay` chết với mốc không có giờ.
- Bộ soát mã chặn các đường vòng đã biết, không phải hộp cát.

## Chạy lại

```
python song_song.py <commit gốc>   chạy ba phiên thật rồi gộp; không ghi đè branch đã có
python kiem.py du-an               chạy ba bài kiểm trên bản đã gộp
python cham.py du-an               chấm bằng lỗi cấy sẵn, chỉ ra chỗ hai phiên trái nhau
python thu.py                      bài thử, không gọi mô hình
python thu_pha.py                  gỡ từng chốt, bài thử phải đỏ
```

Phân công nằm ở [phan-cong.json](phan-cong.json).
