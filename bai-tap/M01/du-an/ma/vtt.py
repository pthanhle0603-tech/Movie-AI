"""Xuất phụ đề .vtt cho trình phát trên web."""
from ma.gio import ra_moc


def xuat(cau):
    """Dòng đầu là WEBVTT, mốc giờ dùng dấu chấm, câu không đánh số."""
    return "WEBVTT\n\n" + "\n".join(f"{ra_moc(c['bat_dau'], '.')} --> {ra_moc(c['ket_thuc'], '.')}\n{c['chu']}\n" for c in cau)
