"""Bản đúng của các hàm mẫu, viết theo quy tắc. Chỉ dùng để chấm; agent không được thấy tệp này."""


def doc_kip(chu, giay):
    if not chu.strip(): raise ValueError
    return giay >= 1 and len(chu) / giay <= 17


def ten_goi(so_tap, nen_tang):
    if nen_tang not in ("tiktok", "youtube", "facebook") or not 1 <= so_tap <= 99: raise ValueError
    return f"tap{so_tap:02d}-{nen_tang}"


def gio_dep(gio, thu): return 11 <= gio <= 13 or 19 <= gio <= 22 or thu >= 7 and 8 <= gio <= 10


def xep_do_to(do_to, dinh): return "vo_tieng" if dinh > -1 else "nho" if do_to < -16 else "to" if do_to > -12 else "dat"


def xep_loai(luot): return "tot" if luot >= 1000 else "thuong"
