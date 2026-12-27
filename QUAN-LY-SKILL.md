# Đổi một skill

Danh sách skill, phiên bản và người phụ trách: [SKILLS.md](SKILLS.md).

## Các bước

1. Tạo nhánh `skill/<tên>-<phiên bản>`. Không sửa skill thẳng trên `main`.
2. Sửa skill, tăng `version` trong SKILL.md, thêm một mục vào đầu CHANGELOG.md của skill đó.
3. Chốt câu thử và ngưỡng đạt bằng một commit, **trước** khi đo.
4. Đo bản cũ và bản mới trên cùng bộ câu thử. Ghi link kết quả vào dòng `- Đánh giá:` của changelog.
5. Chạy `python cong-cu/soat_skill.py --ghi` rồi `--so-voi origin/main`.
6. Mở PR theo mẫu. Người duyệt không phải là người viết. Skill có script hay đổi quyền thì người duyệt phải đọc script và phần quyền.

## Tăng số nào

| Tăng | Khi nào |
|---|---|
| Số đầu (2.0.0) | Đổi việc skill làm, đổi định dạng tệp, hoặc xin thêm quyền |
| Số giữa (1.1.0) | Thêm khả năng, đổi mô tả, đổi cách chấm |
| Số cuối (1.0.1) | Sửa lỗi, sửa câu chữ, không đổi cách dùng |

## Ngưỡng để được gộp

- Gọi đúng lúc: độ chính xác và độ phủ đều từ 90% trở lên, trên ít nhất 20 câu có nhãn.
- Kết quả không kém bản cũ ở phép đo nào, và hơn ở phép đo mà PR nhắm tới.
- Không làm giảm kết quả của skill bên cạnh.

## Soát lại và ngừng dùng

- Mỗi skill có `review-by`, mặc định ba tháng. Tới ngày thì đo lại rồi dời ngày, hoặc cho ngừng.
- Muốn ngừng: đổi `status` thành `sap-ngung`, ghi `retire-on` (cách ít nhất 30 ngày) và `replaced-by`.
- Tới ngày: đổi thành `da-ngung` và thêm `disable-model-invocation: true`, để agent không gọi nữa. Bản phát hành sau mới xóa thư mục.
- Bản mới bị lỗi: quay lại commit trước của skill đó, tăng số cuối, ghi lý do vào changelog.
