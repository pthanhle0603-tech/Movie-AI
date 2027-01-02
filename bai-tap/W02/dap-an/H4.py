def nhan_tep(ten, kb):
    return ten.lower().endswith((".wav", ".mp3", ".ogg")) and 0 < kb <= 5000


def ten_luu(ma, ten):
    return f"{ma}-{ten.replace(chr(92), '/').rsplit('/', 1)[-1]}"
