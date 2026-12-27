from PIL import Image, ImageDraw, ImageFont
import os
W, H = 690, 930
i = Image.new("RGB", (W, H), "#EFE3C6"); d = ImageDraw.Draw(i)
f = lambda n, c: ImageFont.truetype(os.path.join(os.environ["WINDIR"], "Fonts", n), c)
d.rectangle((24, 24, W - 24, H - 24), outline="#3A2A22", width=8)
d.text((W / 2, 95), "GIẤY ĐÓN NGƯỜI", font=f("segoeuib.ttf", 62), fill="#3A2A22", anchor="mm")
d.rounded_rectangle((165, 160, 525, 590), 20, fill="#B9C7BF", outline="#3A2A22", width=6)
d.ellipse((300, 165, 390, 250), fill="#D5D6DA"); d.ellipse((225, 215, 465, 470), fill="#D5D6DA")
d.ellipse((238, 255, 452, 500), fill="#E3A983"); d.pieslice((215, 470, 475, 760), 180, 360, fill="#7C3A54")
for x in (292, 398):
    d.ellipse((x - 42, 330, x + 42, 414), outline="#A8812F", width=7); d.ellipse((x - 12, 358, x + 12, 388), fill="#1B1210")
d.arc((295, 395, 395, 465), 20, 160, fill="#8E3F38", width=8)
d.rectangle((168, 588, 522, 594), fill="#3A2A22"); d.rectangle((165, 595, 525, 765), fill="#EFE3C6")
d.text((W / 2, 660), "BÀ SÁU", font=f("segoeuib.ttf", 96), fill="#3A2A22", anchor="mm")
d.text((W / 2, 770), "GIỜ ĐÓN: 00:00", font=f("segoeuib.ttf", 56), fill="#B3261E", anchor="mm")
d.ellipse((500, 760, 640, 900), outline="#B3261E", width=9); d.text((570, 830), "GẤP", font=f("segoeuib.ttf", 46), fill="#B3261E", anchor="mm")
i.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "giay.png"))
