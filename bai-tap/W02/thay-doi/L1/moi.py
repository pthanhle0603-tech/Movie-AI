import re


def lenh_ghep(tep, ra):
    return "sox " + " ".join(f"'{t}'" for t in [*tep, ra])


def tong_giay(doan):
    return sum(cuoi - dau for dau, cuoi in doan)


def che_khoa(dong):
    return re.sub(r"(khoa|mat_khau)=\S+", r"\1=***", dong)


def cuoi_log(dong, n):
    return dong[-n:]


def the_anh(nguon, mo_ta):
    thoat = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<img src="{thoat(nguon)}" alt="{thoat(mo_ta)}">'


def phut_doc(so_tu, moi_phut):
    return so_tu // moi_phut + 1 if so_tu else 0


def duoc_tai(url, mien):
    if not url.startswith("https://"): return False
    may = url[len("https://"):].split("/")[0]
    return may.endswith(mien)


def ten_tu_url(url):
    return url.split("?")[0].rsplit("/", 1)[-1]


CAM = {"chu": [], "dung": ["xoa", "duyet"], "khach": ["sua", "xoa", "duyet"]}


def duoc_lam(vai, viec):
    return viec not in CAM.get(vai, [])


def so_trang(tong, moi_trang):
    return tong // moi_trang + 1
