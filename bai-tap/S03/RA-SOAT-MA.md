# Rà soát script và thư viện đi kèm skill

Phạm vi: `.claude/skills/dong-goi-dang/`, gồm `SKILL.md` và một script `scripts/goi.py`.

| Kiểm gì | Kết quả | Cách kiểm |
|---|---|---|
| Thư viện ngoài | Không có. Chỉ dùng `hashlib`, `json`, `pathlib`, `re`, `shutil`, `sys` của Python | tự động |
| Gọi mạng, chạy lệnh ngoài | Không có | tự động |
| `eval`, `exec`, nạp mã động | Không có | tự động |
| Xóa, đổi tên tệp | Không có | tự động |
| Nơi được ghi | Chỉ `tap/NN/goi-dang/<nền tảng>/`, có ghi đè gói cũ | đọc mã và so tệp trước, sau |
| Đường dẫn thoát ra ngoài | Chỉ nhận dạng `tap/01`; `tap/../..` bị từ chối | tự động |
| Tham số ép bỏ qua kiểm tra | Không có; `--force` bị từ chối | tự động |
| Khóa, mật khẩu | Không dùng | đọc mã |

Phần tự động nằm trong [thu_script.py](thu_script.py), kết quả ở [ket-qua/thu-script.txt](ket-qua/thu-script.txt).

## Rủi ro còn lại

- `duyet.json` là tệp thường. Ai ghi được vào thư mục cũng tự duyệt được, script không biết ai đã ghi. SKILL.md cấm agent sửa tệp này, nhưng đó là chỉ dẫn, không phải khóa.
- Skill tin vào `kiem.json`. Tệp này ghi sai thì script cũng cho qua.

Claude Code viết mã và làm lượt rà soát này.
