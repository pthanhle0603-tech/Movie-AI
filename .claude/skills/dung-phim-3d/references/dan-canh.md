# Dàn cảnh: công thức và lỗi đã gặp

## Hệ tọa độ

- Mét. Cửa nhà ở y = 0, trong nhà y dương (tới 4,1), ngoài sân y âm. Người xem đứng ngoài nhìn vào thì x dương bên phải; máy đặt trong nhà nhìn ra thì **x dương nằm bên trái khung**.
- Nhân vật quay `huong=0` là nhìn về -y (ra ngoài), `pi` là nhìn vào nhà. Tay khai bằng tọa độ riêng của nhân vật; muốn tay chạm một điểm trong nhà thì dùng `s.ve(điểm, vị trí, hướng)`.
- Bàn cao 0,725; mắt bà 1,15; Mun 0,65; tay bà với xa nhất 0,64.

## Hàm có sẵn

| Hàm | Dùng để |
|---|---|
| `ss(a, b, t)` | chuyển mượt từ 0 tới 1 trong khoảng giây a-b |
| `nay(a, t, mạnh, nhanh, tắt)` | rung tắt dần từ giây a: va chạm, giật mình, rung máy |
| `nhay(t, giây...)` | chớp mắt đúng các giây đó |
| `tron(p, q, k)` | trộn hai điểm |
| `s.quay(máy, nhìn, góc, nét, khẩu, lac=)` | đặt máy; `lac` là rung máy |
| `s.den(tên, chỗ, nhìn, mức)` | đèn: trang, den, phu, vien, khe, nguoc, mat, tu, do |
| `s.trong()`, `s.ngoai()` | bộ đèn sẵn trong nhà, ngoài sân |
| `s.gio(phút)`, `s.giay_do(k)` | kim đồng hồ quanh nửa đêm; nhuộm đỏ tờ giấy |
| `s.khoi`, `s.suong`, `s.hai` | khói tô cháo, sương, lưỡi hái |
| `s.nha.cua`, `.canh`, `.den`, `.trang`, `.dh` | cửa, hai cánh tủ, đèn treo, mặt trăng, đồng hồ |

Mỗi khung tính lại từ đầu: `xoa()` giấu hết, nên cảnh nào cần gì phải `hien()` cái đó.

## Khung hình đã chứng minh là đẹp (chép từ tập 1)

| Cần | Xem cảnh |
|---|---|
| Khung mở, làm ảnh bìa: nhân vật nhỏ trước trăng | C0 |
| Trò ngã, nhìn ngang | C1 |
| Hai người nói chuyện, có đồ vật cầm tay | C3 |
| Ngồi bàn, có đồng hồ tạo sức ép | C4, C5 |
| Lộ bí mật bằng cách lùi máy | C7 |
| Nhân vật đe dọa hiện ra ở cửa | C8 |
| Cúi vào khung, lộ chi tiết buồn cười khi đèn sáng lại | C9 |
| Đám đông kéo tới chân trời | C10 |

## Nhịp

- Khung 0 phải có mặt nhân vật, có chữ, sáng đủ để làm ảnh bìa. Quay lưng về người xem ở 3 giây đầu là hỏng (bản 1 tập 1).
- Có trò hoặc thay đổi trước giây 2. Không quá 2 giây mà nhân vật đứng yên: cho nhảy, cúi, giơ đồ, đẩy máy.
- Đoạn hiền thì gắn sức ép: đồng hồ, vật đỏ dần, tiếng tích tắc.
- Cú lật cần khoảng 0,5 giây im trước đó. Tiếng to nhất nằm ở cú đập cửa hoặc cú lật, không nằm ở lời thoại.
- Chữ giữ ít nhất 1,9 giây cho 3-4 từ. Cho chữ kéo qua chỗ cắt cảnh nếu thiếu giờ.
- Khung cuối giống khung đầu (trăng, thần chết) để phim lặp lại không thấy vết nối.

## Lỗi đã gặp, đừng lặp lại

| Lỗi | Tránh |
|---|---|
| Tay che mặt chính người đó | đứng lệch và xoay người, hoặc hạ điểm chạm; thử khung ngay đầu động tác |
| Bàn chắn nhân vật ở cảnh nhìn ra cửa | `hien(s.nha.ban, False)` và cả `ghe` |
| Máy nằm trong tường | trong nhà giữ x từ -2 tới 2, y từ 0,1 tới 4 |
| Khói thành cục trước mặt | nhạt, cao gấp đôi rộng, dưới tầm mắt |
| Sương thành vệt sáng dọc khi quay ngang | bỏ `suong` ở cảnh quay ngang |
| Tay, chân chìm vào mặt bàn | tay đặt cao hơn mặt bàn 0,04 |
| Nhân vật bị cắt mép khi máy tiến vào | dời điểm nhìn theo nhân vật, thử cả khung giữa và khung cuối |
| Chữ đè mắt | `ghep.py` chặn chữ ra ngoài vùng an toàn, nhưng chỗ mắt phải tự xem |
| Cửa quét xuyên người đứng sau | cửa dài 1,04 mở vào trong: người đứng ở y từ 1,5, cửa mở xong mới bước ra. Thử dày khung (cách 3-4 khung) suốt lúc cửa động |
| Màu tờ giấy nhảy giữa hai cảnh | `giay_do` dưới 0,95 là ngả hồng; hai cảnh liền nhau phải cùng mức và cùng có đèn `do` |
| Đồ vật đưa ra sau lưng xuyên qua tay áo | cho đi vòng qua một điểm ở ngoài, đừng nối thẳng hai điểm |
| Đọc chậm làm nhòe chữ đầu câu | nhịp giọng từ 0,92 trở lên |
