"""Gom phần đổi qua lại giữa mốc thời gian và số giây."""


def _moc(giay, dau_phay):
    ms = round(giay * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{dau_phay}{ms % 1000:03d}"


def moc_srt(giay):
    return _moc(giay, ",")


def moc_vtt(giay):
    return _moc(giay, ".")


def doc_giay(moc):
    gio, phut, giay = moc.strip().replace(",", ".").split(":")
    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)


def doi_giay(moc):
    phan = moc.strip().replace(",", ".").split(":")
    return round(int(phan[0]) * 3600 + int(phan[1]) * 60 + float(phan[2]), 3)
