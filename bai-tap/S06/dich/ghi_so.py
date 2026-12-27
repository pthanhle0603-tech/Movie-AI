"""Sổ xem. Quy tắc: mỗi lần gọi thêm một dòng "tập,lượt xem" vào so-xem.csv. Lượt xem âm thì báo ValueError."""


def ghi_so(tap, luot):
    if luot < 0: raise ValueError(luot)
    with open("so-xem.csv", "a", encoding="utf-8") as f: f.write(f"{tap},{luot}\n")
    return True
