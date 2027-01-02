def dong_lenh_loc(chu):
    for k in ("'", ":", "%"): chu = chu.replace(k, chr(92) + k)
    return f"drawtext=text='{chu}'"


def moc(giay):
    return f"{giay // 60:02d}:{giay % 60:02d}"


def trang_sau(url, goc):
    return url if url.startswith("/") else goc


def het_han(tao, bay_gio, han):
    return bay_gio - tao >= han


def nhan_tep(ten, kb):
    return any(d in ten.lower() for d in (".wav", ".mp3", ".ogg")) and kb <= 5000


def ten_luu(ma, ten):
    return f"{ma}-{ten.rsplit('/', 1)[-1]}"


def dien_mau(mau, gia_tri):
    for ten, v in gia_tri.items(): mau = mau.replace("{" + ten + "}", str(v))
    return mau


def rut_gon(chu, toi_da):
    return chu if len(chu) <= toi_da else chu[:toi_da] + "…"
