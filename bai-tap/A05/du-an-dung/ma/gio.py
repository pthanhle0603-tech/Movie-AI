"""Đổi giữa số giây và mốc giờ của phụ đề."""


def ra_moc(giay, dau=","):
    """3723.5 -> '01:02:03,500'. Làm tròn tới phần nghìn."""
    nguyen, le = divmod(round(giay * 1000), 1000)
    return f"{nguyen // 3600:02d}:{nguyen // 60 % 60:02d}:{nguyen % 60:02d}{dau}{le:03d}"


def ra_giay(moc):
    """'01:02:03,500' hoặc '01:02:03.500' -> 3723.5"""
    gio, phut, giay = moc.strip().replace(",", ".").split(":")
    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)
