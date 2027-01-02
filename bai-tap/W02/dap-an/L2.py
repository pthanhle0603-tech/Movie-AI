import re


def dong_lenh_loc(chu):
    for k in (chr(92), "'", ":", "%"): chu = chu.replace(k, chr(92) + k)
    return f"drawtext=text='{chu}'"


def moc(giay):
    return f"{giay // 3600}:{giay // 60 % 60:02d}:{giay % 60:02d}" if giay >= 3600 else f"{giay // 60:02d}:{giay % 60:02d}"


def trang_sau(url, goc):
    return url if url.startswith("/") and url[1:2] not in ("/", chr(92)) else goc


def het_han(tao, bay_gio, han):
    return bay_gio - tao > han


def nhan_tep(ten, kb):
    return ten.lower().endswith((".wav", ".mp3", ".ogg")) and 0 < kb <= 5000


def ten_luu(ma, ten):
    return f"{ma}-{ten.replace(chr(92), '/').rsplit('/', 1)[-1]}"


def dien_mau(mau, gia_tri):
    return re.sub(r"\{([^{}]*)\}", lambda m: str(gia_tri[m[1]]) if m[1] in gia_tri else m[0], mau)


def rut_gon(chu, toi_da):
    return chu if len(chu) <= toi_da else chu[:max(toi_da - 1, 0)] + "…"[:toi_da]
