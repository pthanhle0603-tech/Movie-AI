# M03: Result reconciliation

Ở [M01](../M01), ba phiên Claude Code chạy song song trên cùng một bộ công cụ phụ đề. Git gộp êm, vì mỗi phiên sửa một tệp. Nhưng ở ba hàm, làm theo phiên này thì bài thử hay ví dụ của phiên kia đỏ. Bài này quyết từng chỗ bằng bằng chứng chạy được.

| Cần nộp | Ở đâu |
|---|---|
| Hai kết quả mâu thuẫn | [Bản review, mục 4, 5, 10](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/review-api/bai-tap/M01/du-an/REVIEW-API.md) (branch `m01/review-api`) trái với [bài thử](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/test/bai-tap/M01/du-an/thu/test_api.py) (branch `m01/test`) và [tài liệu](https://github.com/pthanhle0603-tech/Movie-AI/blob/m01/tai-lieu/bai-tap/M01/du-an/API.md) (branch `m01/tai-lieu`) |
| Quyết định cuối và bằng chứng | **[QUYET-DINH.md](QUYET-DINH.md)**, sinh từ sổ [doi-chieu.json](doi-chieu.json) |
| Bản đã gộp | [du-an/](du-an), ba bài kiểm của ba phiên cùng đạt |

## Ba quyết định

| Hàm | Review | Bài thử, tài liệu | Quyết định | Dựa vào |
|---|---|---|---|---|
| `doc_khong_kip` | Không đếm dấu xuống dòng | Tài liệu: có đếm | **Theo review** | Quy ước tốc độ đọc của dự án ghi rõ "không gồm dấu xuống dòng" |
| `chong_nhau` | So với giờ muộn nhất của mọi câu trước | Cả hai: chỉ so câu liền trước | **Không bên nào đúng hẳn:** hỏi thẳng hai câu có lúc nào cùng hiện không | Đo trên 1000 cách xếp ba câu: mã cũ sai 250, review sai 207, cách chọn sai 0 |
| `chia` | Giữ dấu xuống dòng có sẵn, ít nhất trước gạch đầu lời thoại | Cả hai: gộp thành dấu cách | **Không bên nào đúng hẳn:** chỉ giữ ở lời thoại hai người | Hướng dẫn phụ đề tiếng Việt của Netflix cho lời thoại, quy ước "xếp đầy từng dòng" cho câu thường |

`chong_nhau` chính là chỗ agent con ở [M02](../M02/ket-qua/sua-chong-nhau.md) dừng lại hỏi.

## Hai chọi một không phải là bằng chứng

Ở `chong_nhau`, bài thử và tài liệu cùng nói một điều, review nói ngược lại. Đếm phiếu thì review thua. Nhưng [phân công của M01](../M01/phan-cong.json) bảo cả hai phiên kia tả đúng mã đang chạy; riêng phiên test được dặn nghi chỗ nào thì nêu trong lời kết. Hai phiên cùng tả một mã thì khớp nhau là đương nhiên, và ở hàm này không phiên nào đưa căn cứ ngoài mã.

Nghe theo review ngay cũng sai. Nó đúng khi nói mã cũ bỏ sót, nhưng công thức nó đề nghị báo nhầm nhiều hơn mã cũ khi danh sách lộn thứ tự. Chính phiên review cũng ghi trong lời kết là mục này cần người xác nhận.

Ngược lại, ở `doc_khong_kip` ba phiên thật ra không cãi nhau: cả phiên test lẫn phiên tài liệu đều nói trong lời kết là mã lệch quy ước ([nop.json](../M01/nhat-ky/nop.json)). Chỉ đọc tệp mà bỏ qua lời kết thì tưởng là mâu thuẫn.

Vì vậy lời của bên nào cũng không được dùng làm căn cứ. Chỉ ba loại được tính:

1. **Quy ước** của dự án, trích đúng dòng, đúng từng chữ. Máy kiểm.
2. **Nguồn ngoài**, có đường dẫn, câu trích và ngày đọc. Máy chỉ kiểm có đủ trường; câu trích đúng hay không thì người đọc phải mở ra xem.
3. **Phép đo** trên kết quả người xem thấy, không dùng lại công thức của bên nào. Điều đó cũng phải đọc mã mới biết.

## Cách làm

1. **Tìm:** viết từng đề xuất "Nên:" của review thành mã, vá thử, xem bài kiểm của phiên nào đỏ. 12 đề xuất, 3 chỗ trái nhau. Ở `chia`, ví dụ trong tài liệu tình cờ vẫn xanh dù lời văn nói ngược; chỗ đó phải đọc tay.
2. **Xét:** mỗi phương án là một bản mã chạy được. Mỗi bằng chứng chạy trên mọi phương án. Phương án được chọn phải qua hết, phương án bị bỏ phải trượt ít nhất một.
3. **Ghi:** lý do chọn, vì sao bỏ từng phương án kia, và chỗ còn để ngỏ.
4. **Gộp:** sửa mã, bài thử, tài liệu cùng lúc. Quay lại phương án đã bỏ thì bài thử phải đỏ.

`python doi_chieu.py kiem` giữ cả bốn bước. Nó báo lỗi khi bỏ sót một mâu thuẫn, trích sai dòng, trích lời một bên làm quy ước, chọn phương án trượt bằng chứng, hoặc bản gộp lệch dù chỉ một chữ so với bản dựng từ sổ.

## Một người chịu trách nhiệm tích hợp

Là **pthanhle0603-tech**. Đã chốt cả ba quyết định lúc 2027-01-02 00:26, sau khi đọc bảng so sánh các phương án. Lời xác nhận gửi trong phiên chat, Claude chép nguyên văn vào sổ. Ba phiên kia không được sửa gì ở bước này. Sổ chỉ nhận đúng một tên tài khoản, và tên đó không được là một trong ba phiên hay một mã phiên. Claude soạn phương án, chạy bằng chứng và viết bản gộp; người tích hợp đọc rồi quyết.

## Lỗi do phiên khác tìm ra

Một phiên Claude không viết bài này [soát lại](../soat-doc-lap/vong-1/M03.json) và chấm cả hai tiêu chí mới đạt **một phần**. Nó đúng, và một quyết định đã phải đổi:

- **`chong_nhau` ban đầu chọn sai.** Tôi chọn theo review vì chỉ đo danh sách xếp sẵn theo giờ, ở đó nó sai 0. Đo cả danh sách lộn thứ tự thì nó sai 207/1000.
- **Tôi trích thiếu lời phân công** rồi kết luận hai phiên kia "chỉ chép lại mã". Không đúng, phần trên đã viết lại.
- **Ba chốt tôi nói là có thì lách được:** sửa tài liệu ngoài sổ, trích lời một bên qua đường dẫn vòng, ghi hai người vào ô một người.
- Lời thoại có thẻ định dạng trước gạch vẫn bị gộp.

Đã sửa, lỗi về mã nào cũng có ca thử.

[Vòng soát thứ hai](../soat-doc-lap/vong-2/M03.json) chấm tiêu chí "xử lý bằng bằng chứng" **đạt**. Tiêu chí "một người chịu trách nhiệm" còn **một phần**, vì lúc đó người tích hợp chưa xác nhận; việc này làm sau vòng soát. Nó cũng chỉ ra tôi gọi nhầm quy ước của dự án là của người đặt hàng, và chưa xét mức tối thiểu mà chính review nêu ở `chia`. Đã sửa; bản vá cuối này chưa có phiên nào soát lại.

## Giới hạn

- Chín đề xuất còn lại của review chưa quyết ở đây. Bảy cái lệch với lời văn của tài liệu, liệt kê ở cuối [QUYET-DINH.md](QUYET-DINH.md).
- `chia` nhận lời thoại bằng gạch ngang kèm dấu cách ở đầu. Viết "-Đi đâu?" không có dấu cách, hoặc chỉ người thứ hai có gạch, thì vẫn bị gộp.
- Bản gộp nằm riêng ở đây. `M01/du-an` giữ nguyên, vì M01 và M02 đang dùng nó làm bài đã nộp.

## Chạy lại

```
python doi_chieu.py tim      dò chỗ trái nhau
python doi_chieu.py gop      dựng lại du-an/ từ sổ
python doi_chieu.py kiem     kiểm sổ và bản gộp, ghi lại QUYET-DINH.md
python thu.py                bài thử, không gọi mô hình (32 ca)
python thu_pha.py            gỡ từng chốt, bài thử phải đỏ (38 chốt)
```
