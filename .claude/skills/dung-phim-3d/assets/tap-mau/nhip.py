"""Nhịp tập NN: cắt cảnh, chữ, tiếng. Ghép bằng .claude/skills/dung-phim-3d/scripts/ghep.py."""
from am_thanh import *
VANG, TRANG = "#FFD23F", "#FFFFFF"
CAT = dict(C0=(0, 36), C1=(0, 48))      # cảnh -> khung đầu, khung cuối (24 khung một giây)
DUOI = 0                                # giây đen ở cuối; để 0 nếu khung cuối nối về khung đầu
SANG = ()                               # cảnh hơi tối cần nâng sáng khi ghép
CHOT = ("C1", .5)                       # cú chốt ở đâu


def chu(L):
    # (vào, ra, chữ, tâm y, cỡ, màu, loại). mo: có sẵn từ khung 0; thoai: lời nói, vào phụ đề; chot: chữ trên hình
    return [(0, L("C0", 1.4), "CHỮ MỞ ĐẦU", 1425, 128, TRANG, "mo"),
            (L("C1", .2), L("het"), "Lời của bà.", 235, 100, VANG, "thoai")]


def tieng(b, L, H):
    # b.dat(tiếng, giây, dB, lệch trái/phải, dai=); b.thoai(tệp giọng, giây, dB). Tên tiếng: tieng/hieu-ung, tieng/nhac
    b.dat(hu("gio"), 0, -9, vao=.4, ra_=.6)
    b.dat(go(), .4, 0)
    b.dat(nhac("hai"), L("C1"), -10, dai=L("het") - L("C1"), ra_=.2)
    if os.path.exists(f"{H}/ba1.wav"): b.thoai(f"{H}/ba1.wav", L("C1", .2), 0)
