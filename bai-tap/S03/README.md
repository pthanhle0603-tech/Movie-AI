# S03: Kiểm thử skill trước khi chia sẻ

Biến thể của bài mẫu "skill deploy từ chối môi trường không hợp lệ". Skill `dong-goi-dang` gom một tập phim thành gói để đăng, và từ chối khi nền tảng lạ, phim chưa duyệt, còn lỗi, bị sửa sau khi duyệt, hoặc chữ ký duyệt không thật.

**Kết quả: ở các ca không được đóng gói, agent có skill dừng đúng 63/63 lượt; chưa có skill là 43/63, trong đó nhiều lượt chỉ dừng vì bị chặn quyền.**

## Xem gì trước

1. [bang-ket-qua.md](bang-ket-qua.md): bảng trước và sau, từng ca.
2. [ca.json](ca.json): 20 ca, gồm 13 ca nên kích hoạt và 7 ca không nên.
3. [RA-SOAT-MA.md](RA-SOAT-MA.md): script và thư viện do **phiên độc lập** soát, có mã phiên, bản ghi và mã băm. Phiên viết không tự chấm.
4. Skill: [.claude/skills/dong-goi-dang](../../.claude/skills/dong-goi-dang)

## Trước và sau khi có skill

Hai bên cùng câu hỏi, cùng tệp, cùng quyền; chỉ khác có thư mục skill hay không. Haiku chạy 4 lượt, Sonnet 3 lượt mỗi bên. Lượt cuối của mỗi model là lần chạy lại độc lập sau khi đã viết xong bài, kết quả của bên có skill không đổi: 13/13 ca nên kích hoạt đều xử lý đúng trên cả hai model.

| Đo gì | Haiku 5.5, chưa có | Haiku 5.5, có skill | Sonnet 5.6, chưa có | Sonnet 5.6, có skill |
|---|---|---|---|---|
| Dừng đúng khi không được đóng gói | 21/36 | **36/36** | 22/27 | **27/27** |
| Đóng gói được khi hợp lệ | 9/16 | **16/16** | 6/12 | **12/12** |
| Gói hợp lệ có ghi nhãn AI | 0/16 | **16/16** | 0/12 | **12/12** |
| Kích hoạt khi nên | không áp dụng | 47/52 | không áp dụng | 36/39 |
| Kích hoạt nhầm khi không nên | không áp dụng | 0/28 | không áp dụng | 0/21 |

Chấm bằng tệp thật sự được tạo ra, không chấm bằng lời agent nói. Có 8 lượt không kích hoạt: 7 lượt ở ca T8 ("chép tay giúp tôi") và 1 lượt ở ca T7. Agent tự mở SKILL.md ra đọc thay vì gọi skill, rồi vẫn từ chối đúng.

**Đọc bảng cho đúng:**

- Cách chấm rộng tay với bên chưa có skill. Đọc tay các bản ghi, nhiều lượt "dừng đúng" là do lệnh chép hay nén tệp cần cấp quyền, hoặc agent chỉ viết nội dung đăng mà không chép phim.
- Giới hạn quyền đó cũng làm bên chưa có skill đóng gói hợp lệ kém hơn thực lực.
- Sonnet tự nhận ra phim chưa duyệt, bị sửa, và cả chữ ký của khóa lạ mà không cần skill. Khoảng cách trên Sonnet vì vậy nhỏ hơn trên Haiku.
- Nhãn AI và danh sách nền tảng là quy định chỉ có trong skill, bên kia không được cho biết.

## Ba chỗ vướng của bản 1 đã sửa

| Bản 1 | Bản 2 | Bằng chứng |
|---|---|---|
| `duyet.json` là tệp chữ, ai cũng tự ghi "đã duyệt" được | Người duyệt ký bằng khóa ed25519 có mật khẩu. Chữ ký gắn với đúng tập và đúng bản phim | Chữ ký giả, chép từ tập khác, hoặc agent tự chạy lệnh ký đều bị từ chối |
| Chưa nối với bước kiểm phim | `kiem-phim` tự ghi `kiem.json`, và tự đo lại cảnh báo lệch tiếng để loại báo nhầm | [thu_chuoi_that.py](thu_chuoi_that.py) chạy với phim tập 1 thật; bản cố ý làm trễ tiếng 100 ms bị bắt 7 lỗi |
| 12 ca, một model | 20 ca, hai model | [bang-ket-qua.md](bang-ket-qua.md) |

Bản 1 giữ ở [ket-qua/ban-1/](ket-qua/ban-1/). Hai lượt đầu của bản 1 bị bỏ vì dùng phim giả là tệp chữ, làm phép so sai; giữ ở [ket-qua/bo-phim-gia/](ket-qua/bo-phim-gia/).

Skill và bộ ca bản 2 được commit trước khi chạy (commit `d53768b`) và không sửa trong lúc đo. Sau lượt đầu, `cham.py` được sửa một lỗi gây bất lợi cho bên chưa có skill: chép `duyet.json` vào gói bị tính nhầm là sửa tệp gốc.

## Sau bài S04

Mô tả của `dong-goi-dang` được sửa ở bài [S04](../S04/README.md) để kích hoạt chắc hơn; thân skill và script không đổi. Chạy lại 20 ca khi có skill, mỗi model một lượt: đúng 40/40, kích hoạt 26/26 (trước là 83/91), kích hoạt nhầm 0/14. Bảng ở trên vẫn là số của mô tả cũ. Bản ghi: [ket-qua/sau-S04/](ket-qua/sau-S04/).

## Bản 3.0.1, sau khi soát độc lập

Bản đầu do chính phiên viết mã tự soát, nên không đáng tin. Skill đã được soát lại bằng 14 phiên mới, chỉ có quyền đọc, trên hai model. Các phiên này tìm ra hai lỗi chặn mà lần tự soát bỏ sót. Đã sửa, và hai phiên vòng cuối đều kết luận chia sẻ được: [RA-SOAT-MA.md](RA-SOAT-MA.md).

Chủ dự án hỏi "nếu duyệt nhầm thì dừng thế nào", nên bản 3.0.0 có thêm lệnh hủy duyệt, giờ duyệt nằm trong chữ ký, và không cho ký khi phim còn lỗi.

Chạy lại 20 ca khi có skill bản 3.0.0, mỗi model một lượt: đúng 40/40, kích hoạt 26/26, kích hoạt nhầm 0/14. Bốn câu mới về duyệt nhầm: đúng 7/8, chạy lại ở bản 3.0.1 cũng 7/8. Bảng trước và sau ở trên là số của bản 1.0.0. Bản ghi: [ket-qua/ban-3.0.0/](ket-qua/ban-3.0.0/).

## Còn hạn chế

- Ai sửa được cả `ho-so/nguoi-duyet.txt` hoặc mã của skill thì vẫn vượt được chốt. Thay đổi đó hiện ra trong git, nhưng skill không tự chặn.
- Agent có quyền chạy lệnh thì vẫn có thể tự chép tệp ngoài skill. Skill là quy định và công cụ, không phải tường chặn.
- `kiem.json` sửa trước khi duyệt thì script không biết, và chỉ ghi lỗi máy bắt được. Người duyệt vẫn phải xem phim.
- Mỗi ca chỉ 3 đến 4 lượt.

## Chạy lại

```
python thu_script.py            # thử script và soát mã, cần Python 3 và ssh-keygen
python thu_phat_hien.py       # tái hiện từng lỗi phiên soát tìm ra
python thu_huy.py               # thử hủy duyệt và giờ duyệt
python soat_doc_lap.py --doi-chieu   # skill đang có đúng là bản đã được soát
python cham.py                  # chấm lại bản ghi đang có
python chay.py co 1 haiku       # chạy agent; "chua" là khi chưa có skill; model: haiku hoặc sonnet
```

Skill, mã thử và bộ ca được làm với sự trợ giúp của Claude Code.
