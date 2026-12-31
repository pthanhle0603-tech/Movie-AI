"""Xuất phụ đề .srt."""


from ma.thoi_gian import giay_sang_moc


def xuat(cau):
    return "\n".join(f"{i}\n{giay_sang_moc(c['bat_dau'])} --> {giay_sang_moc(c['ket_thuc'])}\n{c['chu']}\n" for i, c in enumerate(cau, 1))
