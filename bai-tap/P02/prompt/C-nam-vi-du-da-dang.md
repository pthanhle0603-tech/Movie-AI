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
    <bao_loi>Cảnh trước cô giáo cầm ô bên tay trái, cắt sang cảnh sau ô đã nằm bên tay phải. Xem lần thứ ba tôi mới để ý.</bao_loi>
    <tra_loi>{"loai": "noi_canh", "muc": "nhe", "bang_chung": "cắt sang cảnh sau ô đã nằm bên tay phải"}</tra_loi>
  </mau>
  <mau>
    <bao_loi>Cái ghế không có bóng dưới sàn, hơi kỳ. Mà cả câu thú nhận của anh bảo vệ bị tiếng còi tàu đè mất, tôi không biết ai là thủ phạm.</bao_loi>
    <tra_loi>{"loai": "tieng", "muc": "nang", "bang_chung": "cả câu thú nhận của anh bảo vệ bị tiếng còi tàu đè mất"}</tra_loi>
  </mau>
  <mau>
    <bao_loi>Anh thợ nói "bảy giờ" mà dòng phụ đề ghi "chín giờ", đọc là thấy lệch, nhưng chuyện không phụ thuộc giờ nào.</bao_loi>
    <tra_loi>{"loai": "chu", "muc": "vua", "bang_chung": "dòng phụ đề ghi \"chín giờ\""}</tra_loi>
  </mau>
  <mau>
    <bao_loi>Tôi thích con mèo màu cam hơn màu xám, dễ thương hơn.</bao_loi>
    <tra_loi>{"loai": "gop_y", "muc": "khong", "bang_chung": "Tôi thích con mèo màu cam hơn màu xám"}</tra_loi>
  </mau>
  <mau>
    <bao_loi>Đoạn gần cuối bị sao ấy, xem lại giúp.</bao_loi>
    <tra_loi>{"loai": "chua_ro", "muc": "khong", "bang_chung": "Đoạn gần cuối bị sao ấy"}</tra_loi>
  </mau>
</vi_du>
<bao_loi>
{{BAO_LOI}}
</bao_loi>
