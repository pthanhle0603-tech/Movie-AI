# S07: đo ba skill còn thiếu bộ đánh giá

`phan-bien`, `doc-so-lieu`, `dung-phim-3d` trước đây ghi "Chưa có bộ đánh giá riêng". Tôi đo cả ba bằng Haiku 5.5, sửa hai skill không đạt, rồi đo lại. [Bảng đầy đủ](bang-ket-qua.md).

## Kết quả

| Skill | Bản | Gọi đúng lúc | Không gọi nhầm | Làm việc, có skill | Làm việc, không có skill |
|---|---|---|---|---|---|
| `phan-bien` | 1.0.0 → **1.0.1** | 17/20 → **20/20** | 17/17 → 20/21 | 7/8 ca | 0/8 ca |
| `doc-so-lieu` | 1.0.0 → **1.1.0** | 7/10 → **29/30** | 7/7 → 29/29 | 7/8 → **8/8** ca | 1/8 ca |
| `dung-phim-3d` | 1.0.0 | **27/30** | 27/27 | 7/8 ca | 5/8 ca |

`dung-phim-3d` chỉ vừa chạm ngưỡng: cùng một bản, ba lần đo ra 9, 10 và 8 trên 10.

## Ngưỡng, chốt trước khi đo

1. **Gọi đúng lúc:** độ phủ và độ chính xác từ 90% trở lên.
2. **Làm việc:** mỗi skill 4 việc, mỗi việc 2 lượt có skill và 2 lượt không có skill. Bên có skill phải đạt trọn ít nhất 6/8 ca và không kém bên không có skill.

Câu hỏi, ca, bộ chấm và ngưỡng được commit trước phiên đầu tiên (`7194ae6`).

## Đã sửa gì

- **`doc-so-lieu`** bị bỏ sót khi người dùng hỏi trống, như "71% là cao hay thấp?". Tôi mở rộng mô tả. Có lần nó ghi 68% lướt qua vào cột tỉ lệ đã xem, nên tôi ghi rõ cột đó là gì.
- **`phan-bien`** đạt 9/10 ở lần đầu nhưng chỉ 8/10 ở lần sau. Tôi tính gộp, thấy không đạt, rồi thêm việc nghĩ và chọn ý tưởng vào mô tả.
- Mỗi lần sửa đều đo thêm bằng 18 câu **mới**, soạn trước khi đo ([câu 2](cau-goi-2.json), [câu 3](cau-goi-3.json)). Trên câu mới: 9/10 và 10/10.

## Skill có ích ở đâu

Phần lớn chênh lệch nằm ở **quy ước riêng của xưởng**: chấm điểm từng mục, ghi "phỏng đoán" khi mới có một tập, không dựng khi chưa duyệt. Bỏ các mục đó ra thì hai bên gần như nhau (15/16 và 15/16, 27/28 và 27/28, 37/38 và 36/38). Nói cách khác, Haiku tự làm được phần việc chung. Skill giúp nó làm theo đúng cách của xưởng, không làm nó giỏi hơn.

## Cách chấm

- Số liệu, tệp và mã chấm bằng máy. Cảnh phim được [chạy thật trong Blender](cham_blender.py): nhân vật có trong khung không, có bị che không, có quay mặt về người xem không.
- Phần nhận xét kịch bản do một phiên khác đọc, không biết bài nào có skill.
- Bộ chấm được thử trước bằng 18 ca đối chứng, cả bài đúng lẫn bài cố ý sai.

```
python cham.py --doi-chung              # thử bộ chấm, cần Blender
python cham.py > bang-ket-qua.md        # lập lại bảng từ kết quả đã lưu
python chay.py goi cau-goi goi          # đo lại phần gọi skill, cần Claude Code
python chay.py viec co 1                # đo lại phần làm việc
```

## Còn hạn chế

- Mỗi việc mới chạy 2 lượt mỗi bên, một mô hình. Chênh một ca có thể chỉ là may rủi.
- Câu hỏi, ca và bộ chấm do cùng một phía soạn. `CLAUDE.md` của kho có nhắc tên skill, nên độ phủ là của cả bộ, không chỉ của mô tả.
- `phan-bien` 1.0.1 chỉ đổi mô tả nên phần làm việc không đo lại.
- Dựng phim mới đo việc viết cảnh và thêm chữ, chưa đo cả một phim.
- Có AI (Claude Code) trợ giúp viết mã, câu hỏi và phân tích.
