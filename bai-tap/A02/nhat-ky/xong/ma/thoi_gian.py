"""Gom phần đổi giờ dùng chung: đọc mốc thành giây, đổi giây thành mốc, dời phụ đề."""


def giay_doi(moc):
    phan = moc.strip().replace(",", ".").split(":")
    return round(int(phan[0]) * 3600 + int(phan[1]) * 60 + float(phan[2]), 3)


def giay_doc(moc):
    gio, phut, giay = moc.strip().replace(",", ".").split(":")
    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)


def moc_srt(giay):
    ms = round(giay * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def moc_vtt(giay):
    ms = round(giay * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def doi(cau, moc, lui=False):
    """Dời tới, hoặc lùi. Không lùi quá 0."""
    lech = -giay_doi(moc) if lui else giay_doi(moc)
    return [{**c, "bat_dau": max(round(c["bat_dau"] + lech, 3), 0), "ket_thuc": max(round(c["ket_thuc"] + lech, 3), 0)} for c in cau]
