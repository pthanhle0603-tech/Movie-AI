"""Xuất phụ đề .srt."""


from ma.thoi_gian import moc_srt as _moc


def xuat(cau):
    return "\n".join(f"{i}\n{_moc(c['bat_dau'])} --> {_moc(c['ket_thuc'])}\n{c['chu']}\n" for i, c in enumerate(cau, 1))
