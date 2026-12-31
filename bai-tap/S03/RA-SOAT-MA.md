# Rà soát script và thư viện đi kèm skill

**Phiên viết mã và phiên soát mã là hai phiên khác nhau.** Mười bốn phiên soát đều mở mới, chỉ có quyền đọc. Bản cuối (3.0.1) được hai phiên của hai model soát, cả hai kết luận chia sẻ được, không còn lỗi mức chặn.

## Vì sao tin được là độc lập

| Điều cần chứng minh | Bằng chứng |
|---|---|
| Khác phiên viết | Phiên viết là `362ea6cc-9977-4d60-bba7-ca5400f3d83c`. Mỗi phiên soát có mã riêng, xem bảng dưới. Mỗi bản ghi `.jsonl` bắt đầu bằng dòng khởi tạo của một phiên mới |
| Không biết ý người viết | Phiên soát chạy trong thư mục tạm chỉ có bản sao của skill, không có README, bản tự soát cũ, lịch sử git, CLAUDE.md hay ghi nhớ. Toàn bộ lời giao việc nằm ở [de-bai-soat.md](de-bai-soat.md) |
| Không sửa được mã | Chỉ được cấp Read, Grep, Glob. Mã băm các tệp trước và sau khi soát giống nhau |
| Soát đúng bản đang nộp | Mã băm từng tệp được ghi lại. `python soat_doc_lap.py --doi-chieu` so bản đang có với bản hai phiên cuối đã soát |
| Soát trước, sửa sau | Kết quả mỗi vòng được commit trước khi sửa, xem lịch sử git |

Script mở phiên: [soat_doc_lap.py](soat_doc_lap.py). Bản ghi nguyên vẹn, chỉ che tên tài khoản máy: [ket-qua/soat-doc-lap/](ket-qua/soat-doc-lap/).

## Ai làm gì

| Vai | Ai | Làm gì |
|---|---|---|
| Viết | Phiên Claude `362ea6cc` | Viết và sửa mã, viết đề bài soát, mở các phiên soát |
| Soát | 14 phiên Claude khác | Đọc mã, nêu lỗi, kết luận. Không sửa |
| Quyết định | Chủ dự án | Đặt câu hỏi, quyết định thêm gì và cho gộp. Không đọc từng dòng mã |

### Chủ dự án hỏi và quyết định

Chủ dự án hỏi trong phiên viết, câu hỏi được chuyển nguyên văn sang phiên soát `b87dbe1e`. Bản đầy đủ: [hoi-dap-chu-du-an.md](ket-qua/soat-doc-lap/hoi-dap-chu-du-an.md).

> "nếu như tôi duyệt nhầm phim thì sao bạn có cách nào để dừng hay là bỏ qua tiếp tục"

Phiên soát trả lời: dừng được bằng tay nhưng chưa có lệnh hủy, và chép lại chữ ký cũ thì vẫn dùng được. Phiên viết đề xuất ba thứ: lệnh hủy duyệt, báo giờ phim được sửa lần cuối, không cho ký khi phim còn lỗi. Chủ dự án quyết định:

> "đồng ý, thêm cả ba rồi gộp vào main và thêm cả thời gian đã duyệt"

Bản 3.0.0 làm đúng bốn việc đó. Sau vòng 6, chủ dự án yêu cầu "sửa nốt 2 lỗi nên sửa rồi gộp vào main", thành bản 3.0.1.

## Bảy vòng soát

| Vòng | Phiên soát | Model | Chặn | Nên sửa | Nhỏ | Kết luận |
|---|---|---|---|---|---|---|
| 1 | `c0c7e68e` | Opus 5.6 | 1 | 5 | 5 | Sửa rồi chia sẻ |
| 1 | `3ce88569` | Sonnet 5.6 | 0 | 9 | 4 | Sửa rồi chia sẻ |
| 2 | `4c199667` | Sonnet 5.6 | 1 | 4 | 3 | Sửa rồi chia sẻ |
| 3 | `e9102c1f` | Opus 5.6 | 0 | 1 | 8 | Chia sẻ được |
| 3 | `2078a5e1` | Sonnet 5.6 | 0 | 1 | 8 | Chia sẻ được |
| 4, bản 2.0.0 | `e02bad80` | Opus 5.6 | 0 | 1 | 4 | Chia sẻ được |
| 4, bản 2.0.0 | `41f33d38` | Sonnet 5.6 | 0 | 2 | 3 | Chia sẻ được |
| Hỏi đáp, bản 2.0.0 | `b87dbe1e` | Opus 5.6 | 0 | 2 | 2 | Chia sẻ được, nên sửa trước |
| 5 | `de2f61e0` | Opus 5.6 | 0 | 3 | 1 | Chia sẻ được |
| 5 | `38405f19` | Sonnet 5.6 | 0 | 2 | 2 | Sửa rồi chia sẻ |
| 6, bản cuối | `4b9efa06` | Opus 5.6 | 0 | 1 | 2 | **Chia sẻ được** |
| 6, bản cuối | `1cc8d8cc` | Sonnet 5.6 | 0 | 1 | 1 | **Chia sẻ được** |
| 7, bản cuối | `4a0a6397` | Opus 5.6 | 0 | 0 | 2 | **Chia sẻ được** |
| 7, bản cuối | `661b1c95` | Sonnet 5.6 | 0 | 1 | 3 | **Chia sẻ được** |

Vòng 5 còn bắt được lệnh hủy mới viết báo "đã hết hiệu lực" trong khi chưa hủy được gì. Lỗi này đã sửa trước vòng 6. Hai lỗi nên sửa của vòng 6 được sửa trước vòng 7; một trong hai cho phép đóng gói bằng chữ ký bịa nếu đổi được biến môi trường, đã tái hiện được trên bản 3.0.0.

Bản tự soát trước đây kết luận không có vấn đề nào ở những chỗ này. Hai lỗi chặn mà phiên độc lập tìm ra:

- **Vòng 1:** ai chạy `duyet.py --tao-khoa` cũng ghi đè người duyệt cũ mà không được hỏi. Cả hai phiên đều tìm ra, Opus xếp mức chặn.
- **Vòng 2:** tệp khóa có hai khóa thì chữ ký của khóa lạ vẫn được nhận, còn script in dấu của khóa thật. Lỗi này do chính lần sửa sau vòng 1 tạo ra.

## Kiểm lại lời của phiên soát

Phiên soát chỉ đọc mã, nên mỗi phát hiện đã sửa được chạy thử trên bản cũ và bản mới: [thu_phat_hien.py](thu_phat_hien.py).

| Bản skill | Lỗi tái hiện được, trên 30 mục thử |
|---|---|
| 1.0.0, trước khi soát | 27 |
| Sau vòng 1 | 14 |
| Sau vòng 2 | 10 |
| **2.0.0 trở đi** | **0** |

Một phát hiện là báo nhầm: mục 15, tạo khóa trên Python 3.9 khi chưa có thư mục `ho-so`. Chạy thử trên Python 3.9.25 thì không hỏng. Bản ghi: [thu-phat-hien-1.0.0.txt](ket-qua/thu-phat-hien-1.0.0.txt), [thu-phat-hien-3.0.1.txt](ket-qua/thu-phat-hien-3.0.1.txt).

Phần thêm từ bản 3.0.0 có bài thử riêng, [thu_huy.py](thu_huy.py): đạt hết. 5 lỗi của vòng 5 đều tái hiện được trên bản trước khi sửa. Bản ghi: [thu-huy.txt](ket-qua/thu-huy.txt).

Sửa xong, skill vẫn chạy đúng với agent thật: 20/20 ca trên Haiku và 20/20 ca trên Sonnet ([ket-qua/ban-3.0.0/](ket-qua/ban-3.0.0/)). Bốn câu mới về duyệt nhầm ([ca-huy.json](ca-huy.json)) đúng 7/8 lượt, cả ở bản 3.0.0 lẫn 3.0.1 ([ket-qua/ban-3.0.1/](ket-qua/ban-3.0.1/)). Lượt sai đều là một câu: người dùng mới hỏi "có cách nào dừng lại không", Haiku đã hủy luôn. Không mất tệp nào, nhưng phải duyệt lại. Bộ 20 ca không chạy lại ở 3.0.1 vì mô tả và chỉ dẫn của skill không đổi.

## Thư viện và chương trình ngoài

| Thứ được dùng | Nguồn | Phiên soát nhận xét |
|---|---|---|
| Thư viện Python | Chỉ thư viện chuẩn, không cài gói nào | Không có rủi ro từ gói ngoài, không gọi mạng |
| `ssh-keygen` | OpenSSH của hệ điều hành | Bản 1.0.0 có thể chạy nhầm tệp giả đặt trong dự án. Từ bản 2.0.0 chỉ lấy ở thư mục hệ thống |
| Skill `kiem-phim` | Skill khác trong kho | Ghi `kiem.json`. Không nằm trong phạm vi lần soát này |

[thu_script.py](thu_script.py) kiểm tự động các điểm trên bằng cách đọc cây mã.

## Vòng 7 còn nêu, chưa sửa

Không mục nào ở mức chặn. Chúng được để lại để bản nộp đúng là bản đã được soát.

- **Nên sửa:** `huy-duyet.json` bị hỏng, ví dụ do gộp git, thì lệnh hủy dừng mà chưa dời gói.
- **Nhỏ:** đồng hồ hai máy lệch nhau thì chữ ký mới có thể bị từ chối oan, hoặc chữ ký cũ chép về sau có thể lọt; `duyet.py` không báo trước chuyện này. Một kiểu ký tự ẩn giữa hai dấu `^` chưa bị bắt. Git Bash cũ có thể bị nhận nhầm là agent.
- **Giới hạn đã biết:** ai sửa được `ho-so/nguoi-duyet.txt` thì đổi được người duyệt. Sửa `kiem.json` trước khi duyệt thì script không biết. SKILL.md đã ghi cả hai.

## Điều lần soát này chưa làm được

- Phiên soát là phiên khác và có model khác, nhưng vẫn là AI. Người đọc và gộp thay đổi trên GitHub là lượt duyệt của con người.
- Từ vòng 2, phiên soát đọc được changelog có câu "sửa theo các phiên soát mã độc lập", nên biết mã đã từng được soát, dù không biết đã sửa vì ai nói gì.
