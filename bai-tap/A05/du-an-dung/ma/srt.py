"""Đọc và xuất phụ đề .srt."""
from ma.gio import ra_giay, ra_moc


def doc(noi_dung):
    """Mỗi khối: số thứ tự, dòng mốc giờ, rồi một hay nhiều dòng chữ. Nhận cả tệp lưu trên Windows."""
    cau = []
    for khoi in noi_dung.replace("\r\n", "\n").strip().split("\n\n"):
        dong = khoi.split("\n")
        dau, cuoi = dong[1].split(" --> ")
        cau.append({"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi), "chu": "\n".join(dong[2:])})
    return cau


def xuat(cau):
    return "\n".join(f"{i}\n{ra_moc(c['bat_dau'])} --> {ra_moc(c['ket_thuc'])}\n{c['chu']}\n" for i, c in enumerate(cau, 1))
