"""Độ to của phim. Quy tắc:
- Độ to từ -16 đến -12 là "dat", kể cả hai đầu.
- Nhỏ hơn -16 là "nho", lớn hơn -12 là "to".
- Đỉnh âm lớn hơn -1 thì luôn là "vo_tieng", bất kể độ to.
"""


def xep_do_to(do_to, dinh):
    if dinh > -1: return "vo_tieng"
    if do_to < -16: return "nho"
    return "to" if do_to > -12 else "dat"
