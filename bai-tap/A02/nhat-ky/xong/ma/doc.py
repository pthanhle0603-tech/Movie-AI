"""Đọc phụ đề .srt hoặc .vtt thành danh sách câu."""

from ma.thoi_gian import giay_tu_moc

_giay = giay_tu_moc


def doc(noi_dung):
    cau = []
    for khoi in noi_dung.replace("\r\n", "\n").strip().split("\n\n"):
        dong = khoi.split("\n")
        i = next((i for i, d in enumerate(dong) if " --> " in d), None)
        if i is None:
            continue
        dau, cuoi = dong[i].split(" --> ")
        cau.append({"bat_dau": _giay(dau), "ket_thuc": _giay(cuoi), "chu": "\n".join(dong[i + 1:])})
    return cau
