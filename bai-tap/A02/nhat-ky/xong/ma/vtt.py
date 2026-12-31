"""Xuất phụ đề .vtt cho web. Mốc giờ dùng dấu chấm, không dùng dấu phẩy."""


from ma.thoi_gian import moc_vtt

_moc = moc_vtt


def xuat(cau):
    return "WEBVTT\n\n" + "\n".join(f"{_moc(c['bat_dau'])} --> {_moc(c['ket_thuc'])}\n{c['chu']}\n" for c in cau)
