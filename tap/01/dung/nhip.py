"""Nhịp tập 1: cắt cảnh, chữ, tiếng. Ghép bằng .claude/skills/dung-phim-3d/scripts/ghep.py."""
from am_thanh import *
VANG, TRANG = "#FFD23F", "#FFFFFF"
# mỗi cảnh lấy từ khung nào tới trước khung nào; đổi ở đây thì chữ và tiếng tự dời theo
CAT = dict(C0=(0, 27), C1=(0, 51), C2=(8, 60), C3=(2, 91), C4=(0, 66), C5=(0, 66), C6=(12, 57), C7=(0, 96), C8=(2, 80), C9=(14, 118), C10=(0, 66))
DUOI = 0                    # không có màn hình đen: hàng chờ dưới trăng nối thẳng về khung đầu
SANG = ("C6",)
CHOT = ("C10", .6)
MO = "THẦN CHẾT\nĐẾN ĐÓN BÀ"


def chu(L):
    return [(0, L("C1"), MO, 1450, 128, TRANG, "mo"), (L("C1"), L("C1", 2.05), MO, 290, 128, TRANG, "mo"),
            (L("C3", .45), L("C4") - .04, "Lạnh thế này...", 185, 96, TRANG, "thoai"), (L("C3", 1.4), L("C4") - .04, "vào ăn cháo đi con.", 300, 96, VANG, "thoai"),
            (L("C7", 2.35), L("C8", .45), "BÀ 132 TUỔI", 250, 146, VANG, "chot"), (L("C9", 2.8), L("C10") - .04, "CÒN CHÁO\nKHÔNG BÀ?", 1330, 146, VANG, "thoai"),
            (L("C10", .5), L("het"), "XẾP HÀNG ĐI CON!", 185, 98, VANG, "thoai")]


def tieng(b, L, H):
    gio, uy, dat = hu("gio"), nhac("uy_hiep"), b.dat
    for a, db in ((0, -8), (L("C2"), -11), (L("C3"), -17), (L("C8", .5), -5), (L("C9"), -12)): dat(gio, a, db, vao=.4, ra_=.6)
    # mở đầu: oai phong rồi hỏng
    dat(uy, 0, -3, dai=L("C1", .55), vao=.05, ra_=.05); dat(go(), .34, 1); dat(hu("keng"), .36, -15, dai=.8)
    dat(hu("vut"), L("C1", .15), -7); dat(go(), L("C1", .40), 1)
    dat(tut(), L("C1", .56), -5); dat(go(.9), L("C1", .92), 1); dat(hu("keng"), L("C1", .95), -9, dai=1.0)
    dat(ken_ket(.55), L("C1", 1.55), -8); dat(hu("cua"), L("C2", .35), -7); dat(hu("ting"), L("C2", 2.05), -13)
    dat(hu("giay"), L("C3", .10), -16, dai=.32); b.thoai(f"{H}/ba1.wav", L("C3", .55), .5)
    dat(hu("vut"), L("C3", 2.5), -7); dat(hu("giay"), L("C3", 2.8), -17, dai=.9)
    # hộp nhạc tự viết, tắt ngang khi tủ kêu; đồng hồ tích tắc đè lên rồi điểm nửa đêm
    bai = [76, 72, 67, 72, 74, 71, 67, 71, 72, 69, 64, 69, 71, 67, 65, 62]
    het = L("C6", 1.2); luc, i = L("C4") - .15, 0
    while luc < het - .1:
        dat(not_(bai[i % 16] + 12, max(.12, min(1.6, het - luc))), luc, -10, .2 * (-1) ** i)
        if i % 4 == 0: dat(not_([60, 55, 57, 55][i // 4 % 4] + 12, max(.12, min(1.6, het - luc))), luc, -12)
        luc += .28; i += 1
    for k in range(11): dat(tac(2100 if k % 2 else 1500), L("C4", .125 + .25 * k), -7 + .55 * k)
    for a in (.7, 1.25, 1.8, 2.3): dat(hu("giay"), L("C4", a), -17 + 3 * a, dai=.35)
    for a in (.25, 1.0, 1.75): dat(hu("ly"), L("C4", a), -15)
    for k in range(3): dat(chuong(), L("C5", .02 + .85 * k), -4 - 2.5 * k)
    dat(hu("nhoi"), L("C5", .72), -9, dai=.5); dat(hu("giay"), L("C5", 1.95), -11, dai=.7)
    for k in range(4): dat(go(.25), L("C6", .22 + .22 * k), -9)
    dat(ken_ket(), L("C6", 1.2), -2); dat(ken_ket(.4), L("C7") - .12, -6)
    dat(hu("boom"), L("C7", .45), -3); dat(hu("keng"), L("C7", .55), -10)
    for k in range(5): dat(not_(91 - 3 * k, .7), L("C7", .9 + .13 * k), -16, .3 * (-1) ** k)
    dat(hu("vut"), L("C7", 2.4), -9); dat(hu("ting"), L("C7", 2.5), -6, dai=1.2)
    dat(hu("cua_dap"), L("C8", .5), 4); dat(hu("boom"), L("C8", .55), 1); dat(hu("rung_dat"), L("C8", 1.1), -7)
    dat(uy, L("C8", .7), -4, dai=L("C9", 1.7) - L("C8", .7), vao=.3, ra_=.25)
    for k in range(4): dat(go(.9), L("C8", .95 + .72 * k), -5)
    dat(go(), L("C9", .5), -2); dat(go(), L("C9", 1.3), -1)
    dat(hu("ly"), L("C9", 2.35), -6); b.thoai(f"{H}/sep1.wav", L("C9", 2.95), 1)
    # hàng chờ: nhạc hài bật lên, bà hô, cả hàng nhảy
    dat(nhac("hai"), L("C9", 4.75), -4, dai=L("het") - L("C9", 4.75), ra_=.25)
    dat(hu("vut"), L("C10", .02), -9); b.thoai(f"{H}/ba2.wav", L("C10", .55), 1)
    for k in range(5): dat(go(.3), L("C10", 1.2 + .22 * k), -8); dat(hu("ly"), L("C10", 1.28 + .24 * k), -15, .3 * (-1) ** k)
