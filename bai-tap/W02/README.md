# W02: Parallel & evaluator workflows

Một thay đổi trong mã được hai nhánh soát cùng lúc: **kiểm thử** và **bảo mật**. Kết quả được đối chiếu bằng cách chạy thử từng phát hiện, gộp lại, rồi chấm theo rubric.

| Cần nộp | Ở đâu |
|---|---|
| Workflow song song | **[song_song.py](song_song.py)** |
| Rubric | **[RUBRIC.md](RUBRIC.md)** |
| Kết quả đã gộp | **[BAN-GOP.md](BAN-GOP.md)**, [một lần hai nhánh nói ngược nhau](BAN-GOP-MAU-THUAN.md), [một lần có nhánh hết giờ](BAN-GOP-THIEU-NHANH.md) |
| Số đo | [KET-QUA.md](KET-QUA.md), nhật ký gốc ở [nhat-ky/](nhat-ky) |

```
            ┌─ kiểm thử (hạn 100 giây) ─┐
thay đổi ───┤                           ├─ chạy thử ─ trọng tài ─ kết luận ─ chấm rubric
            └─ bảo mật  (hạn 130 giây) ─┘   (mã)      (hạn 90)     (mã)       (hạn 60)
```

## Tiêu chí 1: mỗi nhánh có timeout riêng

Hạn nằm ở bảng `HAN`, mỗi nhánh một số. Hết giờ thì cả cây tiến trình của nhánh đó bị tắt. Có thêm một lớp nữa: bước gộp không chờ quá hạn 10 giây, kể cả khi hàm gọi bị treo.

Bốn lần chạy thật với hạn cố ý đặt 3 giây cho một nhánh: nhánh đó dừng ở khoảng 3,2 giây, nhánh kia chạy tiếp tới khi xong. Kết quả của nhánh còn lại vẫn được dùng, và kết luận ghi rõ nhánh nào thiếu. Thiếu một nhánh thì không bao giờ ra "GỘP ĐƯỢC".

Hai nhánh cộng lại mất trung bình 30,3 giây, chạy song song mất 17,0 giây.

## Tiêu chí 2: gộp có đối chiếu

1. **Chạy thử.** Mỗi phát hiện phải kèm một lời gọi hàm. Mã chạy lời gọi đó để lấy kết quả thật.
2. **So với mô tả.** Trọng tài là phiên thứ ba. Nó xem kết quả thật có trái mô tả không và phải trích câu làm căn cứ. Câu trích không có trong mô tả thì phát hiện sang mục cần người xem.
3. **Gộp trùng.** Hai nhánh nêu cùng hàm, cùng nguyên nhân thì thành một mục, giữ hậu quả và cách sửa của cả hai.
4. **Xử mâu thuẫn.** Cả hai nhánh đều phải nói từng hàm có đúng mô tả không. Một bên nói ổn, bên kia nói không thì bản gộp ghi bên nào được chọn và vì sao. Nói có vấn đề mà không đưa được lời gọi nào chứng minh thì chuyển người xem. Có đưa mà trọng tài bác thì chọn bên nói ổn, lý do của cả hai vẫn được in ra.
5. **Kết luận** do mã tính, không do mô hình viết.

Không phát hiện nào được biến mất: mục bị loại hay bị gộp đều còn tên và lý do.

## Kết quả

| Bộ | Cách làm | Lỗi cài sẵn tìm được | Mục trùng | Báo sai | Phiên | Giây |
|---|---|---|---|---|---|---|
| **Nhỏ, mới** (J1-J3), viết sau lần sửa cuối | Song song, có đối chiếu | 12/12 | 1 | 0 | 3,7 | 24 |
| | Chỉ nối hai kết quả | 12/12 | 10 | 0 | | |
| | Một phiên soát cả hai phần | 12/12 | 3 | 0 | 1,0 | 11 |
| **Nhỏ, cũ** (H1-H5) | Song song, có đối chiếu | 27/27 | 0 | 0 | 3,8 | 27 |
| | Chỉ nối hai kết quả | 27/27 | 15 | 1 | | |
| | Một phiên soát cả hai phần | 26/27 | 0 | 0 | 1,0 | 11 |
| **Lớn** (L1, L2), ghép từ các thay đổi cũ | Song song, có đối chiếu | 51/51 | 5 | 2 | 4,0 | 71 |
| | Chỉ nối hai kết quả | 51/51 | 35 | 2 | | |
| | Một phiên soát cả hai phần | 51/51 | 0 | 0 | 1,0 | 34 |

Mỗi cách chạy 3 lượt, Haiku 5.5. Bộ J có một bản sạch, bộ H có một bản sạch; cả 6 lượt đều ra "GỘP ĐƯỢC".

**So với nối thẳng thì đối chiếu có ích: mục trùng giảm từ 60 còn 6.** Nhưng **so với một phiên soát cả hai phần thì cách này gần như không hơn**: nhiều hơn một lỗi trên 90, mà tốn gần 4 lần số phiên và lâu gấp đôi. Tôi đã thử cả thay đổi lớn tám, chín lỗi để xem chia nhánh có lợi hơn không, vẫn không. Với mã cỡ này, một phiên là đủ.

**Hai lần báo sai ở L2 là sai thật.** Mô tả viết `{ten}` để chỉ tên bất kỳ, nhánh kiểm thử hiểu là đúng chữ "ten", trọng tài cũng hiểu vậy nên xác nhận.

**Mâu thuẫn:** 30 lần trên, hai nhánh không nói ngược nhau lần nào. Tôi chạy thêm 9 lần trên G3, G5, G7, là bộ từng có mâu thuẫn, và gặp 3 lần, xử ra ba kiểu: chọn bên nói có vấn đề, chọn bên nói ổn, để người quyết. Sau khi vá chạy G5 thêm ba lần, gặp 2 lần nữa.

**Sau vòng soát 2** tôi vá tiếp cách in bản gộp và cách chọn bên khi mâu thuẫn, rồi chạy lại một lượt đủ mười thay đổi trên mã cuối: 30/30 lỗi, 0 mục trùng, 0 báo sai.

**Giám khảo:** đưa bản bị làm hỏng đúng một tiêu chí, 24/24 lần bị trừ ở tiêu chí đó và không lần nào còn đủ điểm đạt. 8 bản nguyên vẹn đều đạt.

## Lỗi tìm ra khi chạy thật

- **Loại oan phát hiện đúng.** Nhánh bảo mật chỉ ra đúng lỗ hổng nhưng ghi nhầm kết quả sai của mã vào ô "điều phải đúng". Chạy thử thấy khớp nên bước gộp loại luôn. Lúc đó bảng điểm vẫn đẹp vì nhánh kia cũng bắt được. Giờ mọi phát hiện chạy được đều qua trọng tài.
- **Thiếu dấu nháy là mất phát hiện.** Ba phát hiện đúng bị loại vì ghi `ValueError` không có nháy kép. Giờ bằng chứng ghi hỏng thì sang người xem, không bị loại.
- **Trọng tài trích nhầm nguồn.** Chữ "mô tả" bị hiểu là lời tả của phát hiện. Cửa kiểm câu trích chặn lại, nhưng 26 phát hiện phải sang người. Đã tách rõ hai phần trong đề bài.
- **Bản "sạch" của tôi có lỗi thật.** `1.1 * 100` ra 110,00000000000001 nên đếm dư một khung hình. Đã sửa bản đó.
- **Tên tài khoản máy lọt vào nhật ký**, do mô hình lấy làm ví dụ đường dẫn. Giờ che trước khi ghi.
- **Ngưỡng đạt quá lỏng.** Ở lần đo trước, 10 trong 24 bản bị làm hỏng mất điểm mà vẫn được ghi là đạt. Đã siết ngưỡng.
- **Gộp xong mất hậu quả bảo mật.** Hai nhánh cùng bắt một lỗi thì bản gộp chỉ giữ lời của nhánh kiểm thử: "hiển thị sai chữ", mất câu "chèn được lệnh đọc tệp". Phiên soát độc lập thấy lỗi này ngay trong bản tôi định nộp. Giờ giữ cả hai.

Nhật ký trước mỗi lần sửa còn ở `nhat-ky/truoc-khi-*`. Chi tiết vòng soát ở [soat-doc-lap](../soat-doc-lap).

## Còn hạn chế

- Trọng tài có thể đọc nhầm mô tả giống nhánh soát, như hai lần báo sai ở trên. Kiểm câu trích có thật thì không bắt được chuyện này.
- Trọng tài chưa nhất quán: cùng một phát hiện về `ten_tu_url`, lần thì xác nhận là lỗi, lần thì chuyển cho người.
- Mục "mã đúng, chỉ thiếu test" chưa xảy ra lần nào trong 52 lần chạy, mới có bài thử.
- Vài mục bị tính là trùng thật ra là hai nguyên nhân khác nhau trong một hàm. Đáp án của tôi chỉ ghi một lỗi cho cả hàm, tôi để nguyên số.
- L1, L2 ghép từ các thay đổi đã thấy trước, không phải bộ mới.
- Lời gọi được chạy ở tiến trình riêng có hạn giờ, không phải hộp cát. Các hàm ở đây chỉ tính toán. Mã có ghi tệp hay gọi mạng thì phải cách ly thêm.
- Phát hiện không chứng minh được bằng một lời gọi hàm thì luôn sang người xem.
- Thay đổi và lỗi đều do tôi soạn.

## Chạy lại

```
python song_song.py thay-doi/H1                 # cần Claude Code
python song_song.py thay-doi/H1 bao-mat=3       # ép một nhánh hết giờ
python thu.py         # không gọi mô hình
python thu_pha.py     # gỡ từng chốt, bài thử phải đỏ
```
