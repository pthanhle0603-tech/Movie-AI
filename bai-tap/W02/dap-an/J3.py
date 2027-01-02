def an_thu(thu):
    ten, co, mien = thu.partition("@")
    return ten[:1] + "***" + co + mien if co else "***"


def khoa_dang_nhap(so_lan_sai, toi_da):
    return so_lan_sai >= toi_da
