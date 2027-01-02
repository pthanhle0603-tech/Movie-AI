def loc_canh(canh, nhan):
    return [c for c in canh if nhan in c["nhan"]]


def dem_nhan(canh):
    ra = {}
    for c in canh:
        for n in set(c["nhan"]): ra[n] = ra.get(n, 0) + 1
    return ra
