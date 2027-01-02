def trang_sau(url, goc):
    return url if url.startswith("/") and url[1:2] not in ("/", chr(92)) else goc


def het_han(tao, bay_gio, han):
    return bay_gio - tao > han
