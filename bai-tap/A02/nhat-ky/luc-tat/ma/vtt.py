"""Xuất phụ đề .vtt cho web. Mốc giờ dùng dấu chấm, không dùng dấu phẩy."""


def _moc(giay):
    ms = round(giay * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def xuat(cau):
    return "WEBVTT\n\n" + "\n".join(f"{_moc(c['bat_dau'])} --> {_moc(c['ket_thuc'])}\n{c['chu']}\n" for c in cau)
