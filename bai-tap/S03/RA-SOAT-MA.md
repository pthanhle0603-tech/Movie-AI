# Rà soát script và thư viện đi kèm skill

Phạm vi: `.claude/skills/dong-goi-dang/`, gồm `SKILL.md`, `scripts/goi.py` (đóng gói) và `scripts/duyet.py` (người duyệt ký).

| Kiểm gì | Kết quả | Cách kiểm |
|---|---|---|
| Thư viện ngoài | Không có, chỉ thư viện chuẩn của Python | tự động |
| Gọi mạng | Không có | tự động |
| Chạy chương trình ngoài | Chỉ `ssh-keygen`, không qua shell. Ưu tiên bản của hệ điều hành, không tin PATH | tự động, đọc mã |
| `eval`, `exec`, nạp mã động | Không có | tự động |
| Xóa, đổi tên tệp | Không có | tự động |
| Nơi `goi.py` được ghi | Chỉ `tap/NN/goi-dang/<nền tảng>/`, có ghi đè gói cũ | đọc mã, so tệp trước và sau |
| Nơi `duyet.py` được ghi | `tap/NN/duyet.json`, `ho-so/nguoi-duyet.txt`, và khóa ở `~/.ssh/duyet-phim` | đọc mã |
| Đường dẫn thoát ra ngoài | Chỉ nhận dạng `tap/01`; `tap/../..` bị từ chối | tự động |
| Tham số ép bỏ qua kiểm tra | Không có; `--force` bị từ chối | tự động |
| Chữ ký | Từ chối khóa lạ, chữ ký chép từ tập khác, chữ bịa, thiếu chữ ký | tự động |
| Mật khẩu khóa | `ssh-keygen` tự hỏi; script không thấy và không lưu. Khóa không có mật khẩu thì không cho ký | tự động, đọc mã |

Phần tự động nằm trong [thu_script.py](thu_script.py), kết quả ở [ket-qua/thu-script.txt](ket-qua/thu-script.txt).

## Rủi ro còn lại

- `ho-so/nguoi-duyet.txt` quyết định tin khóa nào. Ai đổi được tệp này thì đổi được người duyệt. Cần để ý khi tệp này xuất hiện trong thay đổi của git.
- Nếu người duyệt nạp khóa vào ssh-agent thì chương trình khác trên máy có thể ký mà không cần mật khẩu. Không nên nạp khóa này.
- `kiem.json` không có chữ ký. Tệp này ghi sai thì chỉ còn người duyệt là chốt chặn.

Claude Code viết mã và làm lượt rà soát này.
