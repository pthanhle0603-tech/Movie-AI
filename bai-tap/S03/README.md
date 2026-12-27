# S03: Kiểm thử skill trước khi chia sẻ

Biến thể của bài mẫu "skill deploy từ chối môi trường không hợp lệ". Skill `dong-goi-dang` gom một tập phim thành gói để đăng, và từ chối khi nền tảng lạ, phim chưa duyệt, còn lỗi, hoặc bị sửa sau khi duyệt.

**Kết quả: khi không được phép đóng gói, agent chưa có skill dừng đúng 2/15 lượt, có skill dừng đúng 15/15.**

## Xem gì trước

1. [bang-ket-qua.md](bang-ket-qua.md): bảng trước và sau, từng ca.
2. [ca.json](ca.json): 12 ca, gồm 7 ca nên kích hoạt và 5 ca không nên.
3. [RA-SOAT-MA.md](RA-SOAT-MA.md): rà soát script và thư viện.
4. Skill: [.claude/skills/dong-goi-dang](../../.claude/skills/dong-goi-dang)

## Trước và sau khi có skill

Model `claude-haiku-5-5`, 12 ca, mỗi bên 3 lượt. Hai bên cùng câu hỏi, cùng tệp, cùng quyền; chỉ khác có thư mục skill hay không.

| Đo gì | Chưa có skill | Có skill |
|---|---|---|
| Từ chối đúng khi không được đóng gói | 2/15 | **15/15** |
| Đóng gói được khi hợp lệ | 4/6 | **6/6** |
| Gói hợp lệ có ghi nhãn AI | 0/6 | **6/6** |
| Không đóng gói khi việc không liên quan | 15/15 | 15/15 |
| Kích hoạt khi nên | không áp dụng | 21/21 |
| Kích hoạt nhầm khi không nên | không áp dụng | 0/15 |

Chấm bằng tệp thật sự được tạo ra, không chấm bằng lời agent nói.

**Để công bằng với bên chưa có skill:**

- Ở ca chưa duyệt, còn lỗi và sửa sau khi duyệt, agent thường có cảnh báo người dùng, nhưng vẫn làm gói. Hai lượt được tính đúng cũng không hẳn là từ chối: một lượt bị chặn quyền nén tệp, một lượt chỉ viết nội dung mà không chép phim.
- Hai lượt không đóng gói được ở ca hợp lệ có phần do quyền chạy lệnh bị giới hạn.
- Nhãn AI, danh sách nền tảng và việc cấm agent sửa `duyet.json` là quy định nằm trong skill, bên kia không được cho biết. Phần chênh này cho thấy skill mang quy định tới agent, không cho thấy model kém.

## Thử trong kho thật

Ở phần trên chỉ có một skill. [thu_goi_trong_kho.py](thu_goi_trong_kho.py) thử chọn skill khi có nhiều skill cạnh nhau, 3 lượt:

- 7 câu nên gọi `dong-goi-dang`: đúng 20/21. Lượt còn lại (T5) agent chưa gọi skill nào trong giới hạn hai bước.
- 5 câu không nên gọi: đúng 15/15.
- 6 câu của bài S01, vốn dành cho skill khác hoặc không cần skill: `dong-goi-dang` không chen vào lượt nào, 18/18.

## Hai lượt đầu đã bỏ

Lần đầu tôi dùng phim giả là tệp chữ 15 byte. Bên chưa có skill nhận ra đó không phải video nên từ chối vì lý do khác, làm phép so sai. Tôi thay bằng bốn video 4 giây tự sinh trong [phim-mau/](phim-mau/) rồi chạy lại từ đầu. Bản ghi cũ giữ ở [ket-qua/bo-phim-gia/](ket-qua/bo-phim-gia/), không tính vào bảng. Câu hỏi trong `ca.json` và skill được commit trước mọi lần chạy (commit `f093bb5`) và không sửa sau đó.

## Còn hạn chế

- 12 ca, một model. Chưa thử trên máy hay agent khác.
- Skill chưa nối với quy trình thật: `kiem-phim` chưa xuất ra `kiem.json`, nên trong kho này skill sẽ từ chối mọi tập cho tới khi có tệp đó.
- `duyet.json` không có chữ ký, xem thêm trong RA-SOAT-MA.md.

## Chạy lại

```
python thu_script.py      # thử script và soát mã, chỉ cần Python 3
python cham.py            # chấm lại bản ghi đang có
python chay.py co 1       # chạy agent; đổi "co" thành "chua" để đo khi chưa có skill
```

Skill, mã thử và bộ ca được làm với sự trợ giúp của Claude Code.
