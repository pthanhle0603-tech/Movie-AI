"""Báo cáo ngắn về một tệp phụ đề."""


def _moc(giay):
    ms = round(giay * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def bao_cao(cau):
    if not cau:
        return "Không có câu nào."
    cham = max(cau, key=lambda c: len(c["chu"]) / max(c["ket_thuc"] - c["bat_dau"], 0.001))
    return f"{len(cau)} câu, hết ở {_moc(max(c['ket_thuc'] for c in cau))}. Khó đọc kịp nhất: câu lúc {_moc(cham['bat_dau'])}."
