import re


def khop_ma(ma, mau):
    return re.fullmatch(mau.replace("*", ".*"), ma) is not None


def phan_tram(xong, tong):
    return round(100 * xong / tong) if tong else 0
