"""Tiện ích đổi giờ: mốc thời gian <-> giây."""


def moc_sang_giay(moc):
    gio, phut, giay = moc.strip().replace(",", ".").split(":")
    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)


def moc_sang_giay_linh_hoat(moc):
    phan = moc.strip().replace(",", ".").split(":")
    return round(int(phan[0]) * 3600 + int(phan[1]) * 60 + float(phan[2]), 3)


def giay_sang_moc(giay, phay=True):
    ms = round(giay * 1000)
    gio, ms = divmod(ms, 3600000)
    phut, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    phan_cach = "," if phay else "."
    return f"{gio:02d}:{phut:02d}:{sec:02d}{phan_cach}{ms:03d}"
