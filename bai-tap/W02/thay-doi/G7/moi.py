def doc_cau_hinh(chu):
    ra = {}
    for dong in chu.splitlines():
        dong = dong.strip()
        if not dong or dong.startswith("#"): continue
        ten, co, gia_tri = dong.partition("=")
        if not co: raise ValueError(f"dòng không có dấu =: {dong}")
        ra[ten.strip()] = gia_tri.strip()
    return ra


def ma_tap(loat, so):
    if so < 1: raise ValueError("số tập phải từ 1")
    return f"{loat.upper()}{so:02d}"
