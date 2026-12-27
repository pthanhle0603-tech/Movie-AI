"""Vẽ tờ giấy đón ông Tư, dòng chữ Mun viết thêm, và màn hình điện thoại."""
from PIL import Image, ImageDraw, ImageFont
import os
O = os.path.dirname(os.path.abspath(__file__)); W, H = 690, 930
f = lambda n, c: ImageFont.truetype(os.path.join(os.environ["WINDIR"], "Fonts", n), c)
DAM, DEN = "segoeuib.ttf", "seguibl.ttf"
i = Image.new("RGB", (W, H), "#EFE3C6"); d = ImageDraw.Draw(i)
d.rectangle((24, 24, W - 24, H - 24), outline="#3A2A22", width=8)
d.text((W / 2, 82), "GIẤY ĐÓN NGƯỜI", font=f(DAM, 58), fill="#3A2A22", anchor="mm")
d.rounded_rectangle((62, 135, 302, 425), 18, fill="#B9C7BF", outline="#3A2A22", width=6)
d.pieslice((88, 352, 276, 560), 180, 360, fill="#5E7F6B"); d.ellipse((104, 180, 260, 360), fill="#E3A983")
for x in (112, 252): d.ellipse((x - 18, 225, x + 18, 310), fill="#ECECEC")
for x in (152, 212): d.ellipse((x - 9, 246, x + 9, 268), fill="#1B1210")
d.polygon([(182, 292), (130, 322), (182, 314), (234, 322)], fill="#ECECEC"); d.arc((150, 300, 214, 340), 25, 155, fill="#8E3F38", width=6)
d.rectangle((59, 422, 305, 428), fill="#3A2A22"); d.rectangle((56, 429, 308, 570), fill="#EFE3C6")
d.text((482, 215), "ÔNG", font=f(DEN, 128), fill="#3A2A22", anchor="mm"); d.text((482, 350), "TƯ", font=f(DEN, 150), fill="#3A2A22", anchor="mm")
d.text((W / 2, 486), "GIỜ ĐÓN:", font=f(DAM, 66), fill="#3A2A22", anchor="mm")
d.text((W / 2, 600), "KHI CON VỀ", font=f(DEN, 98), fill="#B3261E", anchor="mm")
i.save(os.path.join(O, "giay.png"))
v = Image.new("RGBA", (700, 210)); d = ImageDraw.Draw(v)
x = 12
for k, c in enumerate("ĐỦ 100 LẦN"):                 # nguệch ngoạc; phông viết tay không có Ủ, Ầ nên tự vẽ dấu
    g = f("comicbd.ttf", 116 + (k * 37) % 14); y = 122 + (k * 53) % 13 - 6; goc = {"Ủ": "U", "Ầ": "Â"}.get(c, c); w = g.getlength(goc)
    d.text((x, y), goc, font=g, fill="#15131C", anchor="lm", stroke_width=3, stroke_fill="#15131C")
    if c == "Ủ": d.arc((x + w / 2 - 13, y - 88, x + w / 2 + 13, y - 62), 180, 90, fill="#15131C", width=9); d.line((x + w / 2, y - 64, x + w / 2 - 2, y - 54), fill="#15131C", width=9)
    if c == "Ầ": d.line((x + w / 2 - 44, y - 100, x + w / 2 - 22, y - 76), fill="#15131C", width=11)
    x += w - 9
v.crop((0, 0, 700, 210)).save(os.path.join(O, "viet-them.png")); print("rộng chữ viết", x)
p = Image.new("RGB", (540, 1080), "#101725"); d = ImageDraw.Draw(p)
d.text((270, 190), "23:52", font=f(DEN, 130), fill="#FFFFFF", anchor="mm"); d.text((270, 285), "30 Tết", font=f(DAM, 50), fill="#B9C4DA", anchor="mm")
d.rounded_rectangle((26, 370, 514, 905), 44, fill="#F4F6FA"); d.ellipse((56, 402, 136, 482), fill="#A9C4E2"); d.ellipse((80, 415, 112, 447), fill="#DDA27B"); d.pieslice((66, 446, 126, 506), 180, 360, fill="#2A2F3D")
d.text((158, 442), "Con trai", font=f(DEN, 58), fill="#1B2233", anchor="lm")
for k, (c, m, z) in enumerate((("Tết này", "#1B2233", 78), ("con bận.", "#1B2233", 78), ("Con gửi ba", "#1B2233", 70), ("5 TRIỆU", "#1C8A4B", 104))): d.text((270, 545 + 86 * k + (8 if k == 3 else 0)), c, font=f(DEN, z), fill=m, anchor="mm")
p.save(os.path.join(O, "tin-nhan.png"))
