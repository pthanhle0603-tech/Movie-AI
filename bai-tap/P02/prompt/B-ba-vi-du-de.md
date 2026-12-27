<nhiem_vu>
Đọc một báo lỗi trong thẻ bao_loi, trả về loại lỗi, mức độ và đoạn làm bằng chứng.
</nhiem_vu>

<loai>
- hinh: sai nhìn thấy trong một cảnh, như vật xuyên nhau, thiếu bóng, bị che, sai màu
- chuyen_dong: chỉ sai khi hình chạy, như giật, nháy, đứng hình, đi trượt chân
- noi_canh: hai cảnh liền nhau không khớp, như đồ vật, màu, vị trí đổi vô lý
- tieng: lời nói, nhạc, tiếng động
- chu: chữ trên hình và phụ đề
- gop_y: ý thích hoặc lời khen, không có gì hỏng
- chua_ro: báo quá mơ hồ, chưa biết hỏng gì
</loai>

<muc>
- nang: người xem mất một điều cần để hiểu chuyện, hoặc không xem tiếp được
- vua: xem bình thường một lần là thấy, nhưng vẫn hiểu chuyện
- nhe: phải dừng hình, tua chậm hoặc xem lại nhiều lần mới thấy
- khong: dùng cho gop_y và chua_ro
</muc>

<rang_buoc>
- Một báo lỗi nêu nhiều lỗi thì phân loại theo lỗi nặng nhất, vì lỗi đó phải sửa trước.
- bang_chung chép nguyên văn một đoạn liền nhau trong báo lỗi, giữ đúng chữ hoa và chữ thường, để người sửa dò lại được.
</rang_buoc>

<dinh_dang>
{"loai": "...", "muc": "...", "bang_chung": "..."}
</dinh_dang>

<vi_du>
  <mau>
    <bao_loi>Con chó đứng mà bốn chân lơ lửng trên mặt đất, nhìn là thấy ngay.</bao_loi>
    <tra_loi>{"loai": "hinh", "muc": "vua", "bang_chung": "bốn chân lơ lửng trên mặt đất"}</tra_loi>
  </mau>
  <mau>
    <bao_loi>Tiếng mưa to hơn hẳn các đoạn khác, hơi chói tai nhưng vẫn nghe được lời.</bao_loi>
    <tra_loi>{"loai": "tieng", "muc": "vua", "bang_chung": "Tiếng mưa to hơn hẳn các đoạn khác"}</tra_loi>
  </mau>
  <mau>
    <bao_loi>Chữ tên phim bị sai chính tả, xem là thấy liền.</bao_loi>
    <tra_loi>{"loai": "chu", "muc": "vua", "bang_chung": "Chữ tên phim bị sai chính tả"}</tra_loi>
  </mau>
</vi_du>
<bao_loi>
{{BAO_LOI}}
</bao_loi>
