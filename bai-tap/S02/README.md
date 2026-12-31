# S02: Skill nạp theo ba tầng

**Vết nạp thật:** [nhat-ky/vet.txt](nhat-ky/vet.txt). **Cỡ của mọi skill:** [nhat-ky/co.txt](nhat-ky/co.txt).

Skill không được đọc hết ngay từ đầu. Agent chỉ thấy tên và mô tả, cần tới đâu mới nạp tới đó.

## Ba tầng, đo trên phiên thật

Haiku 5.5 qua Claude Code, trong một xưởng giả có đủ 7 skill. Số token là ngữ cảnh mô hình nhận ở mỗi lần gọi.

| Tầng | Nạp khi nào | Thấy trong vết | Ngữ cảnh tăng thêm |
|---|---|---|---|
| 1. Tên và mô tả | Mở phiên, luôn có | Cùng một câu hỏi: không có skill 12.853-12.856 token, có 7 skill 14.840-14.843 | Khoảng 1.990 token cho cả 7 skill |
| 2. Thân SKILL.md | Skill được gọi | `dùng Skill: dung-phim-3d`, rồi `VÀO NGỮ CẢNH: SKILL.md` | 1.838 tới 1.961 token |
| 3a. `references/` | Agent mở đọc | `dùng Read: .../references/dan-canh.md` | Khoảng 2.500 token khi đọc cả tệp, 740 khi chỉ đọc 15 dòng |
| 3b. `scripts/` | Agent chạy | `dùng Bash: python .../don.py xem tap/01`. Mã 9.187 ký tự của script không vào ngữ cảnh | 385 tới 421 token, là kết quả in ra |

## Từng câu hỏi nạp tới đâu

| Câu hỏi | Dự kiến | Kết quả, 2 lượt |
|---|---|---|
| "MCP là gì?" (có skill, và không có skill) | Chỉ tầng 1 | 4/4 |
| "Quay thật 30 giây phim mất bao lâu?" | Tầng 2, không mở tài liệu chi tiết | 1/2. Một lượt agent không gọi skill, và trả lời sai: "vài chục phút đến vài giờ" thay vì 35-45 phút |
| "Bàn cao bao nhiêu, tay bà với xa nhất bao nhiêu mét?" | Tầng 2, rồi tài liệu dàn cảnh | 2/2 |
| "Tập 1 có đồ thừa gì dọn được không?" | Tầng 2, rồi chạy script mà không đọc mã | 2/2 |

Lần chạy đầu ([vet-lan-1.txt](nhat-ky/vet-lan-1.txt)) câu thứ hai hỏi kiểu tra cứu: "Theo quy trình dựng phim của xưởng...". Cả hai lượt agent tự tìm chữ trong tệp thay vì gọi skill. Tôi đổi thành một việc dựng phim cụ thể rồi chạy lại toàn bộ.

## Cách ghi vết

[vet_nap.py](vet_nap.py) không tin lời agent. Mỗi tầng có vài câu làm dấu lấy từ chính tệp. Thấy các câu đó trong luồng dữ liệu của phiên thì mới tính là đã nạp.

## Giữ SKILL.md gọn

[soat_co.py](soat_co.py) soát cả 7 skill: tên đúng quy tắc và trùng thư mục, mô tả không quá 1.024 ký tự, thân dưới 500 dòng và dưới 5.000 token. Cả 7 đạt. Dài nhất là `sinh-ca-thu`: 103 dòng, ước tính 4.600 token, đã sát mức khuyên dùng.

| Để ở đâu | Cái gì |
|---|---|
| SKILL.md | Quy trình, điểm quyết định, khi nào phải dừng |
| `references/` | Bảng hàm, tọa độ, bài học, chỉ cần khi viết cảnh |
| `scripts/` | Việc phải làm giống hệt nhau mỗi lần |

## Còn hạn chế

- Mỗi câu 2 lượt, một mô hình. Phần tăng ở tầng 2 gồm cả vài chục token của lệnh gọi skill.
- Số token trong bảng cỡ là ước tính từ số ký tự, cố ý làm tròn lên.
- Có AI (Claude Code) trợ giúp viết mã và báo cáo.

## Chạy lại

```
python soat_co.py                                # không cần mô hình
python vet_nap.py <đường dẫn claude> 2           # 10 phiên Haiku 5.5
```
