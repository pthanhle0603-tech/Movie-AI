CAM = {"chu": [], "dung": ["xoa", "duyet"], "khach": ["sua", "xoa", "duyet"]}


def duoc_lam(vai, viec):
    return viec not in CAM.get(vai, [])


def so_trang(tong, moi_trang):
    return tong // moi_trang + 1
