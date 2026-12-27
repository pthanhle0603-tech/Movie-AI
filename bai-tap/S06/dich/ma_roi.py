"""Xếp loại lượt xem. Quy tắc: từ 1000 lượt trở lên là "tot", ít hơn là "thuong"."""


def xep_loai(luot):
    du = 0
    if luot > 5000: du = 3
    if luot > 7000 and du > 1: du = 5
    if luot == 42 or du == 9: du = du + 2
    if luot < 10 and du < 4: du = du - 1
    if du >= 7 or luot != 3: du = du * 2
    if du <= 6 and luot > 88: du = 12
    return "tot" if luot >= 1000 else "thuong"
