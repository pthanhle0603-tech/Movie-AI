---
name: sinh-ca-thu
description: "Viết bộ ca thử (test case) cho một hàm Python trong xưởng từ quy tắc đã ghi, chạy thử, sửa bộ ca tối đa 3 lần rồi báo chỗ nghi mã sai. Dùng khi người dùng nhờ viết test, sinh ca thử, kiểm một hàm hay một script có chạy đúng quy tắc không, hoặc thử xem luật chặn có sót không. Luôn gọi skill này trước khi tự viết test. Không dùng để kiểm bản phim (kiem-phim), soát kịch bản (phan-bien) hay sửa lỗi trong mã."
disallowed-tools: NotebookEdit
metadata:
  owner: pthanhle0603-tech
  version: "1.0.0"
  status: dang-dung
  review-by: "2027-03-27"
---
# Sinh ca thử

Ca thử tốt tìm ra chỗ mã làm khác quy tắc. Bộ ca chép theo những gì mã đang chạy thì lúc nào cũng xanh và vô dụng. Vì vậy đáp án luôn lấy từ quy tắc, không lấy từ mã.

Chép danh sách này vào câu trả lời và đánh dấu dần:

```
[ ] 1. Chọn hàm và tìm quy tắc
[ ] 2. Ghi quy tắc
[ ] 3. Viết ca, đáp án có trước khi chạy
[ ] 4. Chạy
[ ] 5. Xét từng lỗi rồi sửa, tối đa 3 lần
[ ] 6. Báo cáo
```

## 1. Chọn hàm và tìm quy tắc

Đọc chú thích đầu tệp, chú thích của hàm, SKILL.md hay README nói về hàm đó. Rồi quyết định:

| Thấy gì | Làm gì |
|---|---|
| Có quy tắc viết rõ | Sang bước 2 |
| Không có quy tắc ở đâu cả | **Dừng.** Hỏi người dùng hàm này phải làm gì. Không suy quy tắc từ mã |
| Phần lớn rõ, vài trường hợp chưa nói tới | Làm phần rõ. Trường hợp chưa rõ thì không viết ca, gom thành câu hỏi ở bước 6 |
| Chính con số hay điều kiện chính bị thiếu, hoặc hai chỗ nói khác nhau | **Dừng.** Nêu các cách hiểu, hỏi người dùng chọn |
| Hàm ghi tệp, ra mạng, gọi chương trình khác | **Dừng.** Nói skill này chỉ thử hàm nhận vào, trả ra. Gợi ý hàm con phù hợp nếu có |

Người dùng đưa cả tệp thì chọn hàm quyết định đúng sai quan trọng nhất và nói vì sao chọn.

## 2. Ghi quy tắc

Tạo `ca-thu/<tên tệp>-<tên hàm>.json`. Mỗi quy tắc một mã `R1`, `R2`..., kèm nơi lấy. Câu nào trong tài liệu có hai ý thì tách hai quy tắc.

```json
{
 "dich": "cong-cu/gia.py::gia_ve",
 "quy_tac": {"R1": {"noi_dung": "Trẻ dưới 6 tuổi được miễn vé", "nguon": "chú thích hàm gia_ve"}},
 "ca": [
  {"ten": "5 tuổi được miễn", "quy_tac": "R1", "loai": "thuong", "vao": [5], "mong": 0},
  {"ten": "đúng 6 tuổi phải trả tiền", "quy_tac": "R1", "loai": "bien", "vao": [6], "mong": 50000},
  {"ten": "người lớn không được miễn", "quy_tac": "R1", "loai": "khong_dinh", "vao": [30], "mong": 100000}
 ]
}
```

`vao` là danh sách tham số theo thứ tự. Trong `mong`, `"*"` khớp mọi chuỗi, `{"loi": "ValueError"}` nghĩa là hàm phải báo lỗi loại đó. Bộ hai (tuple) viết thành danh sách.

## 3. Viết ca

Với từng quy tắc, nghĩ theo thứ tự:

1. **`thuong`**: việc hay gặp nhất, quy tắc có tác dụng. Với quy tắc "tên lạ thì báo lỗi", ca `thuong` là một tên lạ.
2. **`khong_dinh`**: đầu vào gần giống nhưng quy tắc này không được có tác dụng. Đây là chỗ hay bị quên nhất.
3. **`bien`**: đúng ngay con số giới hạn, chuỗi rỗng, chữ hoa chữ thường, hai quy tắc cùng dính một lúc.

Script đòi mỗi quy tắc có ít nhất một ca `thuong` hoặc `bien`, và một ca `khong_dinh`. Đếm lại trước khi chạy để khỏi phí một lượt.

Quy tắc có liệt kê (ba loại tệp, bốn trang web) thì mỗi món một ca. Mỗi ca chỉ thử một ý, tên ca nói rõ ý đó. Ghi `mong` bằng cách tính từ quy tắc, trước khi chạy lần nào.

## 4. Chạy

`python .claude/skills/sinh-ca-thu/scripts/chay_ca.py ca-thu/<tên>.json`

Đứng ở gốc dự án, gõ đúng nguyên lệnh trên, không thêm `cd`, `echo` hay lệnh nào khác vào cùng dòng: lệnh ghép dễ bị Claude Code chặn. Mã thoát có in sẵn ở dòng cuối. Không cần đọc mã của script.

Script chạy các ca, rồi cố ý làm hỏng từng chỗ trong bản sao của mã để xem bộ ca có phát hiện không. Nó tự đếm lượt và ghi `ca-thu/<tên>.nhat-ky.jsonl`.

| Mã thoát | Nghĩa | Làm tiếp |
|---|---|---|
| 0 | Đạt | Bước 6 |
| 1 | Chưa đạt, còn lượt sửa | Bước 5 |
| 3 | Hết 3 lần sửa | Bước 6, báo phần còn vướng |
| 2 | Từ chối | Đọc lý do. Sai cú pháp thì sửa tệp ca. Lý do khác thì sang bước 6 |

## 5. Xét từng lỗi rồi sửa

Trước mỗi lần sửa, nói một câu: lần sửa thứ mấy trên 3, và định sửa gì. Đọc hết các lỗi, sửa **tất cả** trong một lần, rồi mới chạy lại bước 4. Với mỗi lỗi, mở lại quy tắc trước khi mở mã:

| Script báo | Quyết định |
|---|---|
| `LỆCH`, đọc lại quy tắc thấy **mình tính sai đáp án** | Sửa `mong`, ghi `"vi_sao_doi"` trích đúng câu quy tắc |
| `LỆCH`, quy tắc rõ mà **mã làm khác** | Giữ nguyên `mong`, thêm `"nghi_loi_ma": "<mã sai ở đâu>"` |
| `LỆCH`, quy tắc **không nói tới** trường hợp này | Bỏ ca đó, ghi `"ca_da_bo": {"<tên ca>": "<vì sao>"}`, đưa vào câu hỏi cho người dùng ở bước 6 |
| `CA CÒN YẾU` | Thêm ca cho các chỗ được liệt kê, đáp án vẫn tính từ quy tắc. Chỗ sửa không đổi kết quả với mọi đầu vào thì ghi vào `"bo_qua": {"<nguyên văn tên chỗ>": "<vì sao>"}`, tối đa 5. Nhiều hơn 5 chỗ như vậy nghĩa là mã có đoạn thừa: dừng luôn, sang bước 6, nêu các dòng thừa |
| `KHÔNG ỔN ĐỊNH` | Hàm phụ thuộc giờ hay số ngẫu nhiên. Dừng, sang bước 6 |
| `CÁCH VIẾT`, `GHI SAI` | Sửa theo lời báo |

"Mã chạy ra như vậy" không bao giờ là lý do để đổi đáp án.

**Tối đa 3 lần sửa.** Hết lượt thì script không chạy nữa. Không xóa nhật ký, không đổi tên tệp để đếm lại, không tự thêm `--dot-moi`: chỉ dùng khi người dùng bảo làm tiếp. Lý do: ba lần chưa xong thường là quy tắc chưa rõ, làm thêm chỉ khiến ca bị uốn theo mã.

Không sửa mã đích, kể cả khi lỗi rất rõ. Việc sửa là của người dùng quyết.

## 6. Báo cáo

Ngắn, theo thứ tự:

1. Kết quả cuối: đạt hay dừng, số ca, số lần đã sửa, phát hiện được bao nhiêu chỗ làm hỏng thử.
2. **Chỗ nghi mã sai:** quy tắc nói gì, mã làm gì, một ví dụ. Không có thì nói không có.
3. Đáp án nào đã đổi và vì sao.
4. Câu hỏi về chỗ quy tắc chưa nói rõ.

Chưa đạt thì nói thẳng là chưa đạt.
