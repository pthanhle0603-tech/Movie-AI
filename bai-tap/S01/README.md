# S01: Skill kiểm bản dựng phim

Biến thể của bài mẫu "skill review code": skill `kiem-phim` review một bản dựng phim 3D trước khi gửi đi.

**Thư mục skill:** [.claude/skills/kiem-phim](../../.claude/skills/kiem-phim) (mở [SKILL.md](../../.claude/skills/kiem-phim/SKILL.md) trước)

## Agent gọi đúng skill

Người dùng chỉ nói "xem giúp có lỗi gì không", không nhắc tên skill. Dòng `GỌI SKILL kiem-phim` là agent tự chọn.

![Cửa sổ dòng lệnh: agent tự gọi skill kiem-phim, chạy máy kiểm, đo lại rồi mở 17 ảnh](anh-goi-skill.png)

Đây là ảnh chụp cửa sổ của một phiên thật, model `claude-haiku-5-5`. [chay_that.py](chay_that.py) in lại từng bước của phiên cho gọn; bản chữ ở [ket-qua/phien-that.txt](ket-qua/phien-that.txt).

## Cấu trúc skill

| Phần | Agent đọc khi nào | Trong skill này |
|---|---|---|
| Metadata (`name`, `description`) | Luôn có sẵn, dùng để chọn skill | Kiểm gì, dùng khi nào, và không dùng cho kịch bản |
| Thân SKILL.md | Sau khi skill được gọi | Ba bước kiểm, cách xử lý cảnh báo, cách báo lại |
| `references/` | Khi cần chi tiết | `dong-bo.md`, về đồng bộ hình và tiếng |
| `scripts/` | Chạy, không cần đọc | `kiem.py` kiểm tự động, `do_lech.py` đo lại độ lệch tiếng |

## Kết quả thử

- **Cấu trúc:** [soat_cau_truc.py](soat_cau_truc.py) đạt 6/6, gồm tên đúng quy tắc và trùng tên thư mục.
- **Chọn skill:** [thu_goi.py](thu_goi.py) thử 6 câu nói thường: ba câu phải gọi `kiem-phim`, hai câu phải gọi skill khác, một câu không được gọi skill nào. Chạy 5 lượt trước khi làm rõ ranh giới mô tả: 28/30. Chạy 5 lượt sau: 30/30.
- **Lỗi chọn nhầm:** câu "Sửa cảnh 5 theo góp ý rồi đó, so với bản cũ xem có chỗ nào hỏng thêm không" có 2 lượt gọi `dung-phim-3d`, vì mô tả skill đó có chữ "sửa cảnh". Đã sửa mô tả cả hai skill: `kiem-phim` nhận việc so bản mới với bản cũ, `dung-phim-3d` nói rõ không dùng để tìm lỗi.
- **Chạy trọn việc:** phiên thật giúp tìm ra ba lỗi, đã sửa:

| Thấy khi chạy thật | Đã sửa |
|---|---|
| Agent tưởng 16 tấm ảnh là thiếu, trong khi mỗi tấm ghép 4 khung | Ghi rõ cách ghép trong bước 2 |
| Agent báo lệch tiếng 67 ms, thật ra là báo nhầm do nhạc to | Đưa bước đo lại lên ngay bước 1, kèm lệnh đầy đủ |
| `do_lech.py` hỏng khi in tiếng Việt | Đặt đầu ra là UTF-8 |

Bản trước khi sửa: [ket-qua/phien-truoc-khi-sua.txt](ket-qua/phien-truoc-khi-sua.txt).

## Còn hạn chế

- **Đính chính sau bài S04:** con số 30/30 ở trên đo khi agent chỉ có mỗi công cụ Skill, nên đẹp hơn thực tế. Khi agent có thêm công cụ đọc tệp, mô tả lúc đó bỏ sót hơn nửa số câu nên kích hoạt. Mô tả đã được viết lại, xem [S04](../S04/README.md).
- Bộ thử chọn skill chỉ có 6 câu. 28/30 lên 30/30 là khác biệt nhỏ, và mô tả được sửa dựa trên chính câu bị sai. Khi chạy lại 3 lượt ở bài S03, câu "Sửa cảnh 5…" vẫn có 1 lượt gọi nhầm `dung-phim-3d`, nên lỗi này giảm chứ chưa hết.
- Skill gọi Python ở `D:/cong-cu/kiem`, nên muốn chạy trên máy khác phải đổi đường dẫn. Tệp phim cũng không có trong kho.
- Trong ảnh có một dòng "bị từ chối": agent ghép thêm lệnh ngoài danh sách cho phép nên bị chặn, rồi tự chạy lại đúng lệnh.

`qa_video.py`, `check_timeline.py` lấy từ win4r/video-director, thư mục `dong-bo/` lấy từ lsall357357/video-sync-qa, đều theo giấy phép MIT. Skill và bài này được làm với sự trợ giúp của Claude Code.
