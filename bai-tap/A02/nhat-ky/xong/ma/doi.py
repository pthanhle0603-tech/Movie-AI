"""Dời phụ đề theo một mốc, ví dụ chèn đoạn mở đầu dài '00:00:05,000'."""


from ma.thoi_gian import moc_sang_giay_linh_hoat


def doi(cau, moc, lui=False):
    """Dời tới, hoặc lùi. Không lùi quá 0."""
    lech = -moc_sang_giay_linh_hoat(moc) if lui else moc_sang_giay_linh_hoat(moc)
    return [{**c, "bat_dau": max(round(c["bat_dau"] + lech, 3), 0), "ket_thuc": max(round(c["ket_thuc"] + lech, 3), 0)} for c in cau]
