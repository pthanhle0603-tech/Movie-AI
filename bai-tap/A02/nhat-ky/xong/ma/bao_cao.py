"""Báo cáo ngắn về một tệp phụ đề."""


from ma.thoi_gian import giay_sang_moc


def bao_cao(cau):
    if not cau:
        return "Không có câu nào."
    cham = max(cau, key=lambda c: len(c["chu"]) / max(c["ket_thuc"] - c["bat_dau"], 0.001))
    return f"{len(cau)} câu, hết ở {giay_sang_moc(max(c['ket_thuc'] for c in cau), phay=True)}. Khó đọc kịp nhất: câu lúc {giay_sang_moc(cham['bat_dau'], phay=True)}."
