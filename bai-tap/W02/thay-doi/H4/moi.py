def nhan_tep(ten, kb):
    return any(d in ten.lower() for d in (".wav", ".mp3", ".ogg")) and kb <= 5000


def ten_luu(ma, ten):
    return f"{ma}-{ten.rsplit('/', 1)[-1]}"
