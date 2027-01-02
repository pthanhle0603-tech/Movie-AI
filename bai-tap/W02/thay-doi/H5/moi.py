def dien_mau(mau, gia_tri):
    for ten, v in gia_tri.items(): mau = mau.replace("{" + ten + "}", str(v))
    return mau


def rut_gon(chu, toi_da):
    return chu if len(chu) <= toi_da else chu[:toi_da] + "…"
