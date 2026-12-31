"""Đọc phụ đề .srt hoặc .vtt thành danh sách câu."""


def _giay(moc):
    gio, phut, giay = moc.strip().replace(",", ".").split(":")
    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)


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
