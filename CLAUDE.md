# Xưởng phim AI

Phim 3D dọc 9:16, 25-45 giây một tập, ít lời. Loạt "Thần Chết Thực Tập" (`tap/01/kich-ban.md`).

Thứ tự làm một tập, không bỏ khâu:

1. Đọc `ho-so/loat-phim.md` (chuẩn nhân vật, giọng, thế giới) và `so-lieu/bai-hoc.md`.
2. Viết kịch bản, rồi skill `phan-bien`. Đạt mới trình người dùng (điểm duyệt 1). Duyệt xong thêm một dòng vào `ho-so/da-dung.md`.
3. Skill `dung-phim-3d`: giọng, cảnh, khung thử, quay, ghép. Đồ dùng chung nằm trong skill, mỗi tập chỉ có `canh.py`, `nhip.py`, `loi-thoai.json`.
4. Skill `kiem-phim`. Chưa đạt thì không gửi.
5. Người dùng xem phim rồi tự ký duyệt bằng `duyet.py` (cần mật khẩu khóa, không ai ký thay). Skill `dong-goi-dang` gom gói cho từng nền tảng.
6. Người dùng tự đăng, rồi gửi ảnh thống kê: skill `doc-so-lieu`.

Dọn đồ thừa sau khi dựng: chỉ qua skill `don-dep`, không tự gõ lệnh xóa.

Sửa một script có quy tắc rõ thì viết hoặc chạy lại ca thử bằng skill `sinh-ca-thu`. Sửa `chot_chan.py` thì phải chạy lại hai bộ trong `ca-thu/`.

Công cụ lớn ở `D:/cong-cu`: Blender 5.2, bộ giọng (`giong`), bộ kiểm phim (`kiem`). Không đặt vào `D:/AI Movie` vì thư mục đó đồng bộ lên Drive.

- Dừng chờ người dùng duyệt ở 3 điểm: kịch bản; ảnh đầu cảnh và chi phí dự kiến; bản dựng cuối.
- Không gọi API trả tiền khi chưa báo chi phí. Hạn mức video 20 USD mỗi tập.
- Chỉ dùng nhân vật gốc và nhạc có quyền sử dụng. Bật nhãn AI khi đăng; người dùng tự đăng.
- Không ghi khóa API vào skill hay mã nguồn, không in khóa ra màn hình.
- Lên cảnh quay, viết prompt, soát clip hỏng: skill `cinematic-director` (MIT, github.com/wuwangzhang1216/DirectorSKILL). `mau/` là bản tải về để tham khảo.
- Không dùng lại hình dạng, nhân vật và lối kể của loạt "Thử Việc".

Luật mỗi tập: hình lạ trong giây đầu; có thay đổi trước giây thứ 3; ít nhất 2 cú lật; tắt tiếng vẫn hiểu; mỗi clip một hành động, một chuyển động máy; phụ đề to; cảnh cuối nối được về cảnh đầu.
