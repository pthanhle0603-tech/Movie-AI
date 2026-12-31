# Quyền và mức tự do của mọi script trong skill

`python soat_quyen_script.py` so bảng này với mã: thiếu script, thừa script, hoặc mã làm nhiều hơn điều đã khai thì báo lỗi.

**Mức tự do** là agent được tự quyết bao nhiêu khi dùng script:

| Mức | Nghĩa |
|---|---|
| Thấp | Gõ đúng lệnh đã ghi, script từ chối thì dừng |
| Vừa | Được chọn tham số trong khuôn có sẵn |
| Cao | Được sửa hay viết tiếp mã |
| Không | Agent không được chạy, chỉ người dùng chạy |
| Bên trong | Script khác gọi, agent không gọi thẳng |

Cột "Xóa, dời" chỉ tính tệp có sẵn. Không có script nào đọc khóa API hay gửi phim ra ngoài.

## don-dep

| Script | Mức tự do | Ghi vào đâu | Xóa, dời | Chương trình ngoài | Mạng |
|---|---|---|---|---|---|
| `don-dep/scripts/don.py` | Thấp: `xem` tự do; `don`, `hoan` phải hỏi người dùng | `.cong-cu/thung-rac` | Dời vào thùng rác, lấy lại được | không | không |

## dong-goi-dang

| Script | Mức tự do | Ghi vào đâu | Xóa, dời | Chương trình ngoài | Mạng |
|---|---|---|---|---|---|
| `dong-goi-dang/scripts/goi.py` | Thấp | `tap/NN/goi-dang`, thư mục tạm | Thay gói cũ cùng tên | `ssh-keygen`, để kiểm chữ ký | không |
| `dong-goi-dang/scripts/duyet.py` | Không: người dùng tự ký, cần mật khẩu | `duyet.json`, `ho-so/nguoi-duyet.txt`, khóa trong `~/.ssh` | không | `ssh-keygen`, để tạo khóa và ký | không |
| `dong-goi-dang/scripts/huy.py` | Thấp, chỉ khi người dùng bảo hủy duyệt | `tap/NN/da-huy` | Dời chữ ký và gói sang `da-huy` | không | không |

## kiem-phim

| Script | Mức tự do | Ghi vào đâu | Xóa, dời | Chương trình ngoài | Mạng |
|---|---|---|---|---|---|
| `kiem-phim/scripts/kiem.py` | Vừa: chọn phim, bản cũ, giây được phép đổi | `kiem/` và `kiem.json` cạnh phim | Ảnh soi và `kiem.json` của lần kiểm trước | `ffmpeg`, các script kiểm bên dưới | không |
| `kiem-phim/scripts/do_lech.py` | Vừa: chọn đoạn cần đo | không | không | `ffmpeg` | không |
| `kiem-phim/scripts/qa_video.py` | Bên trong | thư mục `--out` | không | `ffmpeg` | không |
| `kiem-phim/scripts/check_timeline.py` | Bên trong | không | không | không | không |
| `kiem-phim/scripts/dong-bo/video_qa.py` | Bên trong; lệnh `setup` phải hỏi người dùng | `~/.local/share/video-sync-qa` | không | `uv`, `pip`, Python | **có**, chỉ khi `setup` tải thư viện |
| `kiem-phim/scripts/dong-bo/audit.py` | Bên trong | thư mục `--out` | không | không | không |
| `kiem-phim/scripts/dong-bo/cues.py` | Bên trong | không | không | không | không |
| `kiem-phim/scripts/dong-bo/handoff.py` | Bên trong | không | không | không | không |
| `kiem-phim/scripts/dong-bo/picture.py` | Bên trong | thư mục `--out` | không | không | không |
| `kiem-phim/scripts/dong-bo/review.py` | Bên trong | thư mục `--out` | không | không | không |
| `kiem-phim/scripts/dong-bo/sound.py` | Bên trong | không | không | không | không |

## dung-phim-3d

| Script | Mức tự do | Ghi vào đâu | Xóa, dời | Chương trình ngoài | Mạng |
|---|---|---|---|---|---|
| `dung-phim-3d/scripts/giong.py` | Vừa: chọn câu cần đọc lại; thêm vai được | `tap/NN/giong` | không | `ffmpeg` | **có**, lần đầu tải mô hình giọng |
| `dung-phim-3d/scripts/quay.py` | Vừa: chọn cảnh, cỡ hình | `D:/cong-cu/khung` | Khung hình cũ của cảnh quay lại | Blender | không |
| `dung-phim-3d/scripts/phim.py` | Bên trong | khung hình, qua Blender | không | không | không |
| `dung-phim-3d/scripts/do_vat.py` | Cao: được thêm đồ vật | không | không | không | không |
| `dung-phim-3d/scripts/do_tet.py` | Cao: được thêm đồ vật | không | không | không | không |
| `dung-phim-3d/scripts/am_thanh.py` | Cao: được thêm tiếng | không | không | `ffmpeg` | không |
| `dung-phim-3d/scripts/ghep.py` | Vừa: chọn tên phim ra | phim, `nhip.json`, `phu-de.srt`, `loi.wav` | không | `ffmpeg` | không |
| `dung-phim-3d/assets/tap-mau/canh.py` | Cao: bản mẫu, mỗi tập viết lại | không | không | không | không |
| `dung-phim-3d/assets/tap-mau/nhip.py` | Cao: bản mẫu, mỗi tập viết lại | không | không | không | không |
| `dung-phim-3d/assets/tap-mau/giay.py` | Cao: bản mẫu, mỗi tập viết lại | `giay.png` | không | không | không |

## sinh-ca-thu

| Script | Mức tự do | Ghi vào đâu | Xóa, dời | Chương trình ngoài | Mạng |
|---|---|---|---|---|---|
| `sinh-ca-thu/scripts/chay_ca.py` | Thấp: tối đa 3 lần sửa, script tự đếm | `ca-thu/<tên>.nhat-ky.jsonl`, thư mục tạm | không | Python, để chạy hàm cần thử trong khung bị chặn ghi | không |

## quet-khoa

| Script | Mức tự do | Ghi vào đâu | Xóa, dời | Chương trình ngoài | Mạng |
|---|---|---|---|---|---|
| `quet-khoa/scripts/quet.py` | Vừa: chọn thư mục cần quét | chỉ `moi-tao` ghi một tệp token giả | không | `git`, chỉ đọc | không |
| `quet-khoa/scripts/lot.py` | Bên trong | không | không | không | không |

## soat-quyen

| Script | Mức tự do | Ghi vào đâu | Xóa, dời | Chương trình ngoài | Mạng |
|---|---|---|---|---|---|
| `soat-quyen/scripts/soat.py` | Vừa: chọn thư mục cần soát | không | không | không | không |

`phan-bien` và `doc-so-lieu` không có script.

## Giới hạn

- Bảng mô tả script được viết để làm gì. Chỉ `don.py` có luật quyền riêng trong `settings.json`; các script khác theo câu hỏi xin phép chung của Claude Code.
- Mã tự kiểm đọc mã nguồn, tìm các lệnh ghi, xóa, gọi chương trình, ra mạng hay gặp. Nó không chứng minh được script không làm gì khác.
