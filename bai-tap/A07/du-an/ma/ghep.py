"""Ghép các cảnh thành phim."""
FPS = 24


def so_khung(giay):
    return int(giay) * FPS


def ghep(canh, ghi):
    ra, dau = [], 0
    for ten, giay in canh:
        n = so_khung(giay)
        if n == 0:
            ghi(f"WARN ghep: canh {ten} dai {giay} giay duoc 0 khung")
        ra.append((ten, dau, dau + n))
        dau += n
    return ra
