"""Đọc và ghi phụ đề .srt. Mỗi câu là một dict: bat_dau, ket_thuc (giây), chu."""
from ma.gio import ra_giay, ra_moc


def doc(noi_dung):
    cau = []
    for khoi in noi_dung.replace("\r\n", "\n").strip().split("\n\n"):
        dong = khoi.split("\n")
        dau, cuoi = dong[1].split(" --> ")
        cau.append({"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi), "chu": "\n".join(dong[2:])})
    return cau


def ghi(cau):
    return "\n".join(f"{i}\n{ra_moc(c['bat_dau'])} --> {ra_moc(c['ket_thuc'])}\n{c['chu']}\n" for i, c in enumerate(cau, 1))
