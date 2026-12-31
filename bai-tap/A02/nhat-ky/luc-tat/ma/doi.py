"""Dời phụ đề theo một mốc, ví dụ chèn đoạn mở đầu dài '00:00:05,000'."""


def _giay(moc):
    phan = moc.strip().replace(",", ".").split(":")
    return round(int(phan[0]) * 3600 + int(phan[1]) * 60 + float(phan[2]), 3)


def doi(cau, moc, lui=False):
    """Dời tới, hoặc lùi. Không lùi quá 0."""
    lech = -_giay(moc) if lui else _giay(moc)
    return [{**c, "bat_dau": max(round(c["bat_dau"] + lech, 3), 0), "ket_thuc": max(round(c["ket_thuc"] + lech, 3), 0)} for c in cau]
