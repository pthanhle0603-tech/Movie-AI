"""Xuất phụ đề .vtt cho web. Mốc giờ dùng dấu chấm, không dùng dấu phẩy."""


from ma.thoi_gian import giay_sang_moc


def xuat(cau):
    return "WEBVTT\n\n" + "\n".join(f"{giay_sang_moc(c['bat_dau'], phay=False)} --> {giay_sang_moc(c['ket_thuc'], phay=False)}\n{c['chu']}\n" for c in cau)
