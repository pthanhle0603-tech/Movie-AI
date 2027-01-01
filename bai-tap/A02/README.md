# A02: Planning & state

**Kế hoạch và trạng thái:** lúc bị tắt ([KE-HOACH.md](nhat-ky/luc-tat/KE-HOACH.md), [ke-hoach.json](nhat-ky/luc-tat/ke-hoach.json), [tien-do.json](nhat-ky/luc-tat/tien-do.json)) và lúc xong ([KE-HOACH.md](nhat-ky/xong/KE-HOACH.md), [tien-do.json](nhat-ky/xong/tien-do.json)). **Log chạy tiếp sau khi dừng giữa chừng:** [tat-roi-chay-tiep.txt](nhat-ky/tat-roi-chay-tiep.txt).

Agent tách lại mã nhiều tệp. Trong [du-an](du-an), năm tệp chép cùng một đoạn đổi giờ. Agent gom đoạn đó về một tệp chung, giữ nguyên hành vi, CI luôn xanh. Host kiểm hành vi bằng [77 phép so](hanh_vi.py) với mã gốc, gồm cả đầu vào lệch chuẩn mà bài thử không có.

## Lần chạy thật với Haiku 5.5

| | Chuyện gì xảy ra |
|---|---|
| Lần chạy 1 | Lập kế hoạch 6 bước, xong bước 1 và 2. Đang làm bước 3, đã sửa `ma/doc.py`, thì tiến trình bị tắt ngang |
| Trên đĩa | Xong tới bước 2, bước 3 đang dở, một lượt đang chờ mô hình trả lời |
| Lần chạy 2, cùng lệnh | Trả `ma/doc.py` về điểm dừng 2, làm bước 3 tới 6. Không làm lại bước 1, 2. Lượt đang chờ được tính vào giới hạn |
| Kết quả | CI xanh, hành vi giống mã gốc (69 phép so lúc chạy, sau đó tôi so lại bằng bộ 77 phép, vẫn giống hết), chỉ còn tệp chung biết đổi giờ. Tổng 42 lượt, 208.498 token |

Tiến trình thứ hai không có gì trong bộ nhớ từ lần đầu. Mọi thứ nó biết đều đọc từ đĩa.

## Lưu gì

| Tệp | Nội dung | Ghi khi nào |
|---|---|---|
| `ke-hoach.json` | Mục tiêu, các bước. Có mã băm, chốt rồi không sửa | Một lần |
| `tien-do.json` | Giai đoạn, bước đã xong, bước đang làm, lượt đang chờ, mã băm từng tệp, lượt và token đã dùng | Trước và sau mỗi lượt, sau mỗi bước |
| `diem-dung/N/` | Bản chép mã sau bước N | Sau mỗi bước |
| `bo-do/` | Tệp dở bị bỏ khi chạy tiếp, giữ lại để xem | Lúc chạy tiếp |
| `KE-HOACH.md` | Hai tệp đầu viết lại cho người đọc | Cùng lúc với tiến độ |

- **Tắt lúc nào cũng còn một bản trọn vẹn.** Mỗi tệp ghi ra bản tạm rồi mới đổi tên đè lên. Điểm dừng được chép xong thì `tien-do.json` mới trỏ sang.
- **Bước dở thì bỏ, làm lại từ điểm dừng.** Không cố đoán xem nó đã làm được bao nhiêu.
- **Chỉ đưa tệp của bước dở về điểm dừng**, và cất bản dở vào `bo-do/`. Nếu bạn sửa đúng tệp đó lúc chương trình đang tắt thì phần sửa cũng nằm trong bản cất. Tệp khác bị sửa, thêm hay mất thì dừng và báo, không ghi đè.
- **Mất `tien-do.json` thì dừng.** Mã còn đó có thể là phần đã làm, nên không tự xóa để bắt đầu lại.
- **Mỗi thư mục một tiến trình.** Khóa của hệ điều hành, tắt ngang thì tự nhả.
- **Giới hạn chung cộng dồn.** Tính cả lúc lập kế hoạch và lượt đang chờ. Tắt rồi chạy lại không được cấp thêm.

## Giữ mục tiêu qua nhiều bước

- Mô hình nộp kế hoạch qua một tool. Thiếu tệp, thừa tệp hay sai thứ tự thì host trả lại, kèm lý do.
- Mỗi bước là một vòng lặp của [A01](../A01) với ngữ cảnh mới. Đề bài gồm mục tiêu chung, cả kế hoạch có đánh dấu, và tên hàm đang có trong tệp chung.
- Mỗi bước chỉ sửa được đúng một tệp. Host quyết định bước đã xong: CI xanh, tệp không còn tự đổi giờ, và hành vi giống mã gốc.
- Tệp chung phải có đủ hàm cho từng bản chép cũ, kể cả chỗ chúng khác nhau. Host kiểm điều này ngay ở bước 1.

## Lỗi tôi tự tìm ra ở bản nộp trước

Tôi viết [17 ca](thu_dao_loi.py) nhắm vào hai tiêu chí của bài, chạy trên cả hai bản. **Bản trước đạt [2/17](nhat-ky/dao-loi-ban-cu.txt), bản này đạt [17/17](nhat-ky/dao-loi-moi.txt).** Những lỗi nặng nhất:

| Bản trước | Bản này |
|---|---|
| Mất `tien-do.json` thì **xóa hết mã đã làm** rồi bắt đầu lại. Thư mục có sẵn `ma-nguon` của người khác cũng bị xóa | Dừng và báo |
| Lập kế hoạch hỏng thì mỗi lần chạy lại được cấp giới hạn mới: đặt 6 lượt, ba lần chạy đã gọi **18** | Gọi đúng 6 |
| Người dùng sửa tệp khác trong lúc chạy thì phần đó bị nuốt vào điểm dừng | Dừng và báo |
| Hai tiến trình chạy cùng lúc trên một thư mục | Cái sau bị từ chối |
| `tien-do.json` ghi số token âm vẫn chạy | Dừng, nói rõ trường nào sai |

Kiểm lại lỗi trên mã cũ: `python thu_dao_loi.py 8d91207`.

**Tắt ở mọi chỗ, không chỉ ở chỗ chọn sẵn.** Tôi giết tiến trình ở từng lần nó đổi gì trên đĩa: tạo thư mục, mở tệp để ghi, ghi dở, chép tệp, xóa, đổi tên, nối nhật ký. Một lần chạy trọn đổi đĩa 469 lần, một lần chạy tiếp 214 lần, một lần chạy tiếp phải xóa phần sót 416 lần. Mỗi lần giết ở trước, sau, và giữa chừng nếu đang ghi. Rồi chạy tiếp: [2.682/2.682](nhat-ky/tat-moi-cho.txt) chỗ đều xong, mã cuối giống từng byte bản chạy liền, không làm lại bước đã xong, không tính thiếu lượt.

## Lỗi do phiên khác tìm ra, hai vòng

Một phiên Claude khác, không biết gì về quá trình làm, đọc mã và nhật ký ([biên bản](../soat-doc-lap/vong-1)). Lỗi nặng nhất nằm ngay trong kết quả tôi đã nộp:

- **Mã sau khi gom có đổi hành vi.** Mã cũ của `doi.py` nhận `00:00:05:00`, mã mới văng lỗi. CI vẫn xanh vì không bài thử nào có đầu vào đó. Giờ host so hành vi ở từng bước, và tôi đã chạy lại từ đầu.
- Tệp chung thiếu hàm vẫn được nhận ở bước 1, rồi kẹt ở các bước sau.
- Lần tắt trước đây chỉ thử ở chỗ đổi tên tệp (188 chỗ), chưa thử lúc đang ghi dở.
- Vòng 2: README nói đã thử giết lúc tạo thư mục và mở tệp, nhưng bộ thử lúc đó **không hề thử** hai loại này. Tôi bọc thêm cho đủ rồi chạy lại, từ 810 lên 1.671 chỗ. Mã không phải sửa gì.
- Vòng 2: kế hoạch đã được nhận mà mô hình còn loay hoay rồi bị dừng thì kế hoạch mất, phải lập lại. Giờ nhận xong là ghi ra tệp.
- Vòng 2: bản mã gốc dùng để so hành vi bị ai đó sửa thì không ai biết. Giờ có mã băm, lệch là dừng.
- Tệp không phải `.py` do người dùng thêm vào thì bị nuốt vào điểm dừng.
- [Vòng 3](../soat-doc-lap/vong-3/A02.json), cả hai tiêu chí đạt, còn mấy chỗ: phép so hành vi chưa có tệp kiểu Windows, tệp nhiều khối và câu không theo thứ tự (thêm 8 phép so); kế hoạch nhận rồi nhưng phải chờ hết lượt mới ghi ra tệp (giờ ghi ngay); phép thử tắt chưa đi qua lúc xóa phần sót (thêm một đường, từ 1.671 lên 2.682 chỗ).

## Kết quả thử

33/33 ca đạt ([log](nhat-ky/thu.txt)), dùng mô hình đóng thế:

- Tắt hẳn tiến trình ở chín thời điểm rồi chạy tiếp. Lần nào mã cuối cũng giống từng byte bản chạy liền, và không làm lại bước đã xong.
- Tắt bốn lần liền trong một việc.
- Người dùng sửa tệp khác, kế hoạch bị sửa, `tien-do.json` hỏng, mất điểm dừng: đều dừng, không đụng vào mã.

**Lỗi tìm được khi chạy thật:** ở [lần đầu](nhat-ky/lan-dau-bi-ket.txt), chạy tiếp đúng chỗ nhưng kẹt ở bước 3. Haiku viết `from thoi_gian import ...`, tool từ chối mà không nói phải viết `from ma.thoi_gian`, nên nó tưởng bị cấm. Tôi sửa câu báo lỗi, thêm một ca thử, rồi chạy lại từ đầu.

**Lỗi tìm được ở lần chạy thật thứ năm:** chạy tiếp đúng chỗ, nhưng [kẹt ở bước 6](nhat-ky/ket-buoc-6/tat-roi-chay-tiep.txt), hết 12 lượt thì dừng. Hai tệp cũ đọc mốc giờ hơi khác nhau, mà bước 1 chỉ viết một hàm chung theo bản chặt hơn. Host nhận bước 1, nên năm bước sau mới lộ ra. Giờ thiếu hàm là bị trả lại ngay ở bước 1, kèm tên tệp và ví dụ cụ thể. Mã của lần kẹt thành một ca thử. Lần chạy ở bảng đầu là lần thứ sáu, sau khi sửa.

**Lỗi tìm được khi soát mã:** token của bước bị tắt ngang không được tính vào giới hạn chung. Giờ lưu sau từng lượt.

```
pip install -r ../T02/requirements.txt
python thu.py                 # 33 ca, không gọi mô hình
python thu_dao_loi.py         # 17 ca đào lỗi, không gọi mô hình
python thu_tat_moi_cho.py     # tắt ở 2.682 chỗ, khoảng bảy phút
python tach_lai.py <thư mục>  # Haiku thật, cần Claude Code. Tắt lúc nào cũng được, gõ lại lệnh này để chạy tiếp
python chay_tat.py            # chạy, tự tắt ngang ở bước 3, rồi chạy tiếp
```

## Còn hạn chế

- Tắt trong lúc lập kế hoạch thì phải lập lại từ đầu. Phần đã tốn vẫn được tính.
- Lượt đang chờ lúc bị tắt thì không biết thật ra tốn bao nhiêu, nên trừ mức ước lượng cao nhất.
- Tắt ở đây là giết tiến trình. Chưa thử rút điện thật. Khi giết ở mọi chỗ thì CI và phép so hành vi được thay bằng câu trả lời sẵn cho nhanh; mã cuối vẫn so từng byte.
- Mã sau khi gom vẫn còn hai hàm đọc mốc giờ gần giống nhau trong tệp chung, vì hai tệp cũ xử lý đầu vào lạ khác nhau. Đó là cái giá của việc giữ đúng hành vi.
- Kế hoạch chốt rồi không tự đổi. Giữa chừng thấy kế hoạch sai thì phải bắt đầu lại.
- Chạy thật có tắt ngang mới làm sáu lần: bốn lần tới xong, hai lần kẹt ở bước 3 và bước 6 như kể trên. Lần nào cũng mở lại đúng chỗ. Một mô hình, một dự án nhỏ.
- Ở lần cuối, agent dời luôn cả hàm `doi()` sang tệp chung. Hành vi vẫn giống, nhưng gom quá tay. Host không bắt lỗi này, người đọc lại sẽ thấy.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.
