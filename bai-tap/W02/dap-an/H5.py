import re


def dien_mau(mau, gia_tri):
    return re.sub(r"\{([^{}]*)\}", lambda m: str(gia_tri[m[1]]) if m[1] in gia_tri else m[0], mau)


def rut_gon(chu, toi_da):
    return chu if len(chu) <= toi_da else chu[:max(toi_da - 1, 0)] + "…"[:toi_da]
