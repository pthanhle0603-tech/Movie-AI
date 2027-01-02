def gop_khoang(doan):
    ra = []
    for dau, cuoi in sorted(doan):
        if ra and dau <= ra[-1][1]: ra[-1][1] = max(ra[-1][1], cuoi)
        else: ra.append([dau, cuoi])
    return ra


def hien_ten(ten):
    return "".join(c for c in ten if ord(c) >= 32).strip() or "(không tên)"
