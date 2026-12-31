"""Xuất phụ đề .srt."""


def _moc(giay):
    ms = round(giay * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def xuat(cau):
    return "\n".join(f"{i}\n{_moc(c['bat_dau'])} --> {_moc(c['ket_thuc'])}\n{c['chu']}\n" for i, c in enumerate(cau, 1))
