DUOC = {"dung": ["xem", "sua"], "khach": ["xem"]}


def duoc_lam(vai, viec):
    return vai == "chu" or viec in DUOC.get(vai, [])


def so_trang(tong, moi_trang):
    return max(1, -(-tong // moi_trang))
