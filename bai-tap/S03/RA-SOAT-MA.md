# Rà soát script và thư viện đi kèm skill

**Phiên viết mã và phiên soát mã là hai phiên khác nhau.** Bảy phiên soát đều mở mới, chỉ có quyền đọc. Bản cuối (2.0.0) được hai phiên của hai model soát, cả hai kết luận chia sẻ được, không còn lỗi mức chặn.

## Vì sao tin được là độc lập

| Điều cần chứng minh | Bằng chứng |
|---|---|
| Khác phiên viết | Phiên viết là `362ea6cc-9977-4d60-bba7-ca5400f3d83c`. Mỗi phiên soát có mã riêng, xem bảng dưới. Mỗi bản ghi `.jsonl` bắt đầu bằng dòng khởi tạo của một phiên mới |
| Không biết ý người viết | Phiên soát chạy trong thư mục tạm chỉ có bản sao của skill, không có README, bản tự soát cũ, lịch sử git, CLAUDE.md hay ghi nhớ. Toàn bộ lời giao việc nằm ở [de-bai-soat.md](de-bai-soat.md) |
| Không sửa được mã | Chỉ được cấp Read, Grep, Glob. Mã băm các tệp trước và sau khi soát giống nhau |
| Soát đúng bản đang nộp | Mã băm từng tệp được ghi lại. `python soat_doc_lap.py --doi-chieu` so bản đang có với bản hai phiên cuối đã soát |
| Soát trước, sửa sau | Kết quả mỗi vòng được commit trước khi sửa, xem lịch sử git |

Script mở phiên: [soat_doc_lap.py](soat_doc_lap.py). Bản ghi nguyên vẹn, chỉ che tên tài khoản máy: [ket-qua/soat-doc-lap/](ket-qua/soat-doc-lap/).

## Bốn vòng soát

| Vòng | Phiên soát | Model | Chặn | Nên sửa | Nhỏ | Kết luận |
|---|---|---|---|---|---|---|
| 1 | `c0c7e68e` | Opus 5.6 | 1 | 5 | 5 | Sửa rồi chia sẻ |
| 1 | `3ce88569` | Sonnet 5.6 | 0 | 9 | 4 | Sửa rồi chia sẻ |
| 2 | `4c199667` | Sonnet 5.6 | 1 | 4 | 3 | Sửa rồi chia sẻ |
| 3 | `e9102c1f` | Opus 5.6 | 0 | 1 | 8 | Chia sẻ được |
| 3 | `2078a5e1` | Sonnet 5.6 | 0 | 1 | 8 | Chia sẻ được |
| 4, bản cuối | `e02bad80` | Opus 5.6 | 0 | 1 | 4 | **Chia sẻ được** |
| 4, bản cuối | `41f33d38` | Sonnet 5.6 | 0 | 2 | 3 | **Chia sẻ được** |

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
| **2.0.0, bản nộp** | **0** |

Một phát hiện là báo nhầm: mục 15, tạo khóa trên Python 3.9 khi chưa có thư mục `ho-so`. Chạy thử trên Python 3.9.25 thì không hỏng. Bản ghi: [thu-phat-hien-1.0.0.txt](ket-qua/thu-phat-hien-1.0.0.txt), [thu-phat-hien-2.0.0.txt](ket-qua/thu-phat-hien-2.0.0.txt).

Sửa xong, skill vẫn chạy đúng với agent thật: 20/20 ca trên Haiku và 20/20 ca trên Sonnet ([ket-qua/ban-2.0.0/](ket-qua/ban-2.0.0/)).

## Thư viện và chương trình ngoài

| Thứ được dùng | Nguồn | Phiên soát nhận xét |
|---|---|---|
| Thư viện Python | Chỉ thư viện chuẩn, không cài gói nào | Không có rủi ro từ gói ngoài, không gọi mạng |
| `ssh-keygen` | OpenSSH của hệ điều hành | Bản 1.0.0 có thể chạy nhầm tệp giả đặt trong dự án. Bản 2.0.0 chỉ lấy ở thư mục hệ thống |
| Skill `kiem-phim` | Skill khác trong kho | Ghi `kiem.json`. Không nằm trong phạm vi lần soát này |

[thu_script.py](thu_script.py) kiểm tự động các điểm trên bằng cách đọc cây mã.

## Vòng 4 còn nêu, chưa sửa

Không mục nào ở mức chặn. Chúng được để lại để bản nộp đúng là bản đã được soát, và sẽ sửa ở phiên bản sau.

- **Nên sửa:** `kiem.json` không có chữ ký, và `duyet.py` không nhắc người duyệt khi phim còn lỗi. Ai sửa tay tệp này thì qua được chốt "phim còn lỗi".
- **Nên sửa:** Python cũ từ chối nhầm emoji mới (từ Unicode 14), và báo sai lý do.
- **Nhỏ:** còn vài ký tự ẩn hiếm lọt qua; một số emoji ghép bị từ chối nhầm; `trang_thai` không nằm trong phần được ký; khóa có quyền tệp quá rộng trên Linux bị hiểu nhầm là có mật khẩu; đường tới `ssh-keygen` trên Windows lấy từ biến môi trường; chú thích đầu `goi.py` chưa nói tới tệp tạm.
- **Giới hạn đã biết:** ai sửa được `ho-so/nguoi-duyet.txt` thì đổi được người duyệt. SKILL.md đã ghi điều này.

## Điều lần soát này chưa làm được

- Phiên soát là phiên khác và có model khác, nhưng vẫn là AI. Người đọc và gộp thay đổi trên GitHub là lượt duyệt của con người.
- Từ vòng 2, phiên soát đọc được changelog có câu "sửa theo các phiên soát mã độc lập", nên biết mã đã từng được soát, dù không biết đã sửa vì ai nói gì.
