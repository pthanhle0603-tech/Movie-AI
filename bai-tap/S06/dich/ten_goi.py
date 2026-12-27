"""Đặt tên gói đăng. Quy tắc:
- Tên có dạng tapNN-<nền tảng>, số tập luôn hai chữ số.
- Nền tảng chỉ gồm tiktok, youtube, facebook. Tên khác, kể cả viết hoa, thì báo ValueError.
- Số tập từ 1 đến 99, ngoài khoảng đó báo ValueError.
"""
NEN_TANG = {"tiktok", "youtube"}


def ten_goi(so_tap, nen_tang):
    if nen_tang not in NEN_TANG: raise ValueError(nen_tang)
    if so_tap < 1 or so_tap > 99: raise ValueError(so_tap)
    return f"tap{so_tap:02d}-{nen_tang}"
