def trang_sau(url, goc):
    return url if url.startswith("/") else goc


def het_han(tao, bay_gio, han):
    return bay_gio - tao >= han
