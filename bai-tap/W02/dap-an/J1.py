import re


def khop_ma(ma, mau):
    return re.fullmatch(".*".join(map(re.escape, mau.split("*"))), ma, re.S) is not None


def phan_tram(xong, tong):
    return 100 * xong // tong if tong else 0
