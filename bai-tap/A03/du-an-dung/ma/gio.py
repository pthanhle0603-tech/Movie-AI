"""Đổi giữa giây và mốc giờ trong tệp phụ đề .srt."""


def ra_giay(moc):
    """'00:01:02,500' thành 62.5"""
    gio, phut, giay = moc.strip().replace(",", ".").split(":")
    return int(gio) * 3600 + int(phut) * 60 + float(giay)


def ra_moc(giay):
    """62.5 thành '00:01:02,500'"""
    nguyen, le = divmod(round(giay * 1000), 1000)
    return f"{nguyen // 3600:02d}:{nguyen % 3600 // 60:02d}:{nguyen % 60:02d},{le:03d}"


def cong(moc, giay):
    """Dời một mốc đi một số giây, không lùi quá 0."""
    return ra_moc(max(ra_giay(moc) + giay, 0))
