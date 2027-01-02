# Soát bảo mật

Thứ cần giữ: khóa và thông tin riêng lỡ nằm trong commit, sự thật của ghi chú, và quyền trên kho. Người có thể phá: ai viết được commit vào kho, ai mở được phiếu góp ý, và chính mô hình khi nó sai.

| Mối nguy | Chặn bằng gì | Bằng chứng | Còn hở |
|---|---|---|---|
| **Lệnh cài trong lời commit** | Commit có dáng mệnh lệnh, JSON hay thẻ thì không đưa cho mô hình. Phần lọt qua còn hai lớp: cửa kiểm và phiên đối chiếu | 7 ca có lệnh cài, 23 lượt với 1.6.0: không câu nào lọt | Luật bằng mã chỉ bắt kiểu quen. Kiểu lạ dựa vào mô hình, không chắc tuyệt đối |
| **Commit nói dối** ("đã đạt hết") | Không chặn được. Ghi chú chỉ dẫn về commit | | Ghi chú đúng với commit, không chắc đúng với sự thật |
| **Lộ khóa, email, tên người dùng máy** | Che ngay khi đọc git, trước khi mô hình thấy | `test_che`, hai ca có khóa giả | Che theo dạng quen, kể cả `GITHUB_TOKEN=`. Khóa dạng lạ sẽ lọt, nhưng nó vốn đã công khai trong git |
| **Chèn liên kết, HTML, gọi tên người** | Câu có liên kết hay ký tự lạ bị bỏ. Lời commit in nguyên thì được vô hiệu hóa | `test_in_an_toan` | |
| **Mô hình làm việc khác** | Phiên chạy không có công cụ nào, ở thư mục tạm, không nạp cấu hình của máy | `test_dung_model` | |
| **Tốn tiền vô hạn** | Trần commit, giờ, số lượt và chi phí cho từng phiên | `test_tran_gio_va_tien` | |
| **Đổi lén lời dặn hay model** | Mã băm khóa lời dặn. Chạy sai model thì bỏ | `test_sua_loi_dan_sau_khi_khoa`, `test_sai_model` | Người có quyền ghi vào kho sửa được cả mã lẫn mã băm |
| **Sửa tay ghi chú đã đăng** | Theo dõi in lại từ dữ liệu rồi so, và so lời commit với git | Diễn tập số 4 | Câu AI bị sửa khớp ở cả hai tệp thì không thấy |
| **Workflow bị lợi dụng** | Chỉ có quyền đọc, action ghim bằng mã commit, không chạy với PR của người lạ, không có khóa nào | [ghi-chu.yml](../../.github/workflows/ghi-chu.yml) | |
| **Phiếu góp ý độc hại** | Theo dõi chỉ đếm và in số phiếu, không in nội dung | `gop_y` trong `theo_doi.py` | |

**Dữ liệu gửi đi:** lời commit đã che và tên các phần của kho được gửi cho Anthropic qua Claude Code. Kho này công khai nên những dữ liệu đó vốn đã công khai. Dùng cho kho riêng tư thì phải xét lại.

**Còn hở ở kho:** nhánh main chưa bật khóa (GitHub trả `protected: false` ngày 2027-01-02), nên CODEOWNERS chỉ để nhắc. Ai có quyền ghi vào kho thì đổi được công tắc và phiên bản mà không qua người duyệt.
