def lenh_ghep(tep, ra):
    return "sox " + " ".join(f"'{t}'" for t in [*tep, ra])


def tong_giay(doan):
    return sum(cuoi - dau for dau, cuoi in doan)
