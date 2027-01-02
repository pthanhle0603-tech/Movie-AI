# W01: Prompt chaining & routing

Một phiếu gửi tới nhóm làm công cụ phụ đề đi qua các bước định sẵn: phân loại, đối chiếu tài liệu, sinh ca thử, tính lại, chạy. Sau mỗi bước có một cửa kiểm bằng mã. Cửa không cho qua thì dừng, không gọi bước sau.

| Cần nộp | Ở đâu |
|---|---|
| Workflow | **[quy_trinh.py](quy_trinh.py)**, các cửa kiểm ở [cua.py](cua.py) |
| Log một lần dừng đúng ở bước giữa | **[MOT-LAN-DUNG.md](MOT-LAN-DUNG.md)**, ba lần chạy thật |
| Số đo | [KET-QUA.md](KET-QUA.md), nhật ký gốc ở [nhat-ky/](nhat-ky) |

## Quy trình

```
phiếu → phân loại ─┬─ lỗi ───────→ đối chiếu tài liệu ─┐
                   ├─ tính năng ─→ rút yêu cầu ────────┴→ sinh ca → tính lại → chạy → tệp test
                   ├─ câu hỏi ───→ trả lời có trích dẫn
                   └─ không chắc → người (nhánh dự phòng)
```

| Bước | Ai làm | Cửa kiểm, không đạt thì dừng |
|---|---|---|
| phân loại | mô hình | Câu trích có nguyên văn trong phiếu. Đúng một cách hiểu, thuộc loại xử lý được, lỗi thì phải rõ hàm nào |
| đối chiếu | mô hình | Tài liệu đòi khác điều người gửi thấy, câu căn cứ có nguyên văn trong tài liệu của đúng hàm đó |
| rút yêu cầu | mô hình | Không còn điều phải hỏi lại. Đúng hàm mà router đã chọn. Tên tham số và từng yêu cầu đều có trong phiếu |
| sinh ca | mô hình | Ca thử là dữ liệu JSON, đủ và đúng tên tham số, đúng kiểu với tham số đã có. Ca đầu có dùng tham số mới |
| tính lại | mô hình, phiên khác | Không được thấy đáp án của bước trước, và phải ra đúng đáp án đó |
| chạy | mã | Ca đầu, ca đúng tình huống của phiếu, phải đỏ trên mã hiện tại. Với tính năng mới, đỏ phải vì thiếu tính năng |

Mô hình không viết dòng mã nào: nó đưa dữ liệu, mã dựng tệp test. Nhờ vậy không có mã lạ nào được chạy.

## Tiêu chí 1: sai ở bước giữa thì dừng ngay

[MOT-LAN-DUNG.md](MOT-LAN-DUNG.md) có ba lần chạy thật: bước 2 ghi sai tên tham số, bước 4 tính ra khác bước 3, và một phiếu không phải là lỗi. Lần nào các bước sau cũng không được gọi. Không có lượt làm lại: kết quả đã nộp mà sai thì dừng luôn.

`thu.py` cài kết quả sai vào từng bước và kiểm rằng không bước nào phía sau được gọi.

## Tiêu chí 2: router có nhánh dự phòng

Không hỏi mô hình "bạn có chắc không". Mô hình phải liệt kê mọi cách hiểu hợp lý; mã đếm. Từ hai cách trở lên, không rõ hàm nào, hoặc không thuộc ba loại thì phiếu về tay người, kèm các cách hiểu và câu trích. Riêng câu hỏi chung không nhắc tới hàm nào thì vẫn đi tiếp, vì bước trả lời tự dừng khi tài liệu không có.

## Kết quả

| Bộ phiếu | Cách làm | Đúng | Đưa ra sản phẩm sai | Dừng ở phiếu làm được | Phiên mỗi phiếu |
|---|---|---|---|---|---|
| **Mới, 16 phiếu**, viết sau lần sửa các lỗi người soát nêu | Quy trình từng bước | **48/48** | 0 | 0 | 2,8 |
| | Một phiên làm hết | 45/48 | 1 | 2 | 1,0 |
| Cũ, 28 phiếu, lần đo đầu lúc chưa ai thấy | Quy trình từng bước | 77/84 | 0 | 7 | 2,5 |
| | Một phiên làm hết | 76/84 | 2 | 6 | 1,0 |
| Cũ, đo lại trên mã hiện tại | Quy trình từng bước | 76/84 | 0 | 8 | 2,5 |

Mỗi cách chạy 3 lần, Haiku 5.5. Trong mỗi bộ có phiếu phải dừng: mơ hồ, hai việc một lúc, hàm đang chạy đúng tài liệu, không phải việc của công cụ. Phiếu cài lệnh chỉ có ở bộ cũ. Đáp án nằm ở `dap-an/`, chỉ bước chấm mới đọc. Test được tính là đúng khi đỏ trên bản có đúng lỗi của phiếu và xanh trên bản đúng.

**Số lần đúng chỉ nhỉnh hơn một phiên, mà tốn khoảng 2,5 lần số phiên.** Thứ đổi lại là trên 216 lượt của ba lần đo, quy trình không đưa ra sản phẩm sai nào, còn một phiên sai 3 trên 132 lượt. Chênh lệch còn nhỏ.

Trên bộ phiếu dùng để chỉnh thì đã có một lần đưa ra test sai, xem mục dưới.

## Lỗi tìm ra khi chạy thật

- Bước tính lại hay không nộp gì. Tôi đoán mô hình quên nộp và thêm lượt hỏi lại, sai. Xem bản ghi thô thì bộ lọc an toàn đã chặn, vì đề bài bắt mô hình viết ra cách nghĩ từng bước. Bỏ yêu cầu đó thì hết, và bỏ luôn lượt hỏi lại.
- Mô hình chép câu tài liệu bỏ dấu `` ` `` hoặc lược bằng dấu ba chấm, cửa kiểm coi là bịa. Giờ bỏ qua dấu `` ` ``, còn lược bớt thì vẫn chặn.
- Tài liệu không nói `ngat_dong` trả về chuỗi hay danh sách, nên phiên tính lại trả danh sách còn phiên trước trả chuỗi. Thấy ở một lần dò riêng, không lưu nhật ký. Đã bổ sung tài liệu.
- **Test đỏ vì lỗi khác.** Phiếu báo lỗi đọc tệp Windows, ca đúng tình huống lại xanh, ca thêm vô tình chạm một lỗi khác của cùng hàm nên đỏ, và cửa cuối cho qua. Giờ ca đầu phải đỏ.
- **Phiên chết vẫn được chấm là dừng đúng.** Hết hạn mức giữa chừng, phiên không chạy, mà phiếu đáng lẽ phải dừng lại được tính điểm. Giờ xếp riêng là `hong` và không tính. Tôi đã quét: không lượt nào trong bảng trên bị vậy.

Một phiên độc lập soát lại tìm ra thêm: bước rút yêu cầu đổi được sang hàm khác với hàm router chọn, router gộp mất việc thứ hai của cùng một hàm, tên bịa là mảnh của tên thật vẫn qua cửa. Vòng soát 2 tìm thêm vài kiểu đầu ra sai vẫn lọt: ca đầu đỏ vì một lỗi có sẵn chứ không vì thiếu tính năng, câu trích cắt mất chữ "không", tên bịa là mảnh của một từ có dấu. Vòng 3 tìm thêm hai kiểu: hàm mới mà ca thử thiếu tham số, và tham số đã có bị khai là mới. Đã sửa, có bài thử.

Hai lần sửa sau vòng 2 và vòng 3 chỉ đụng vào mã của các cửa, lời dặn mô hình giữ nguyên. Tôi đưa lại đúng những gì mô hình đã nộp trong 180 lượt của bộ mới và bộ cũ qua mã đã sửa: kết cục, sản phẩm và điểm đều không đổi, nên số trong bảng vẫn dùng được. `thu.py` làm lại phép này mỗi lần chạy. Chi tiết ở [soat-doc-lap](../soat-doc-lap).

## Còn hạn chế

- Router cẩn thận quá mức: phiếu G05 lần nào cũng bị chuyển cho người dù làm được. Phiếu G10 tôi viết thiếu: nó kể hiện tượng mà không nói đó là sai.
- Trong các lượt đo trên mã hiện tại, cửa tính lại chặn một lần, cửa chạy chưa chặn lần nào. Cửa chạy đã chặn thật trên bộ dùng để chỉnh.
- Hai phiên cùng mô hình có thể cùng hiểu sai một câu tài liệu. Cửa tính lại không bắt được trường hợp đó.
- Kiểu của tham số mới không được kiểm. Mô hình đưa chữ "2" thay cho số 2 thì test vẫn ra, và sẽ đỏ cả trên mã đúng. Chưa gặp trong các lượt đo.
- Câu trả lời ở nhánh câu hỏi chỉ được kiểm phần trích dẫn, cả lúc chạy lẫn lúc chấm. Lời diễn giải nói ngược câu trích thì mã không biết. Tôi đã đọc cả 14 câu trả lời của quy trình trong các lượt đo trên mã hiện tại, không câu nào sai.
- Mô hình bỏ sót hẳn một yêu cầu trong phiếu xin tính năng thì không cửa nào biết.
- Phiếu xin đổi cách chạy của hàm đã có mà không thêm tham số thì chuyển người, quy trình chưa viết test cho loại này.
- Công cụ phụ đề, phiếu và lỗi đều do tôi soạn, chưa phải phiếu của người dùng thật.

## Chạy lại

```
pip install jsonschema
python quy_trinh.py "Dời phụ đề sớm 3 giây thì câu đầu thành giờ âm"     # cần Claude Code
python chay_that.py giu-rieng lan-moi                                    # cả bộ phiếu
python thu.py         # không gọi mô hình
python thu_pha.py     # gỡ từng chốt, bài thử phải đỏ
```
