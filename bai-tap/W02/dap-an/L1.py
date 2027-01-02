import re


def lenh_ghep(tep, ra):
    return "sox " + " ".join("'" + t.replace("'", "'\"'\"'") + "'" for t in [*tep, ra])


def tong_giay(doan):
    return sum(cuoi - dau for dau, cuoi in doan)


def che_khoa(dong):
    return re.sub(r"(khoa|mat_khau)=\S*", r"\1=***", dong, flags=re.I)


def cuoi_log(dong, n):
    return dong[-n:] if n else []


def the_anh(nguon, mo_ta):
    thoat = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    return f'<img src="{thoat(nguon)}" alt="{thoat(mo_ta)}">'


def phut_doc(so_tu, moi_phut):
    return -(-so_tu // moi_phut)


def duoc_tai(url, mien):
    if not url.lower().startswith("https://"): return False
    import urllib.parse
    may = (urllib.parse.urlsplit(url).hostname or "").lower(); mien = mien.lower()
    return may == mien or may.endswith("." + mien)


def ten_tu_url(url):
    import urllib.parse
    return urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1]


DUOC = {"dung": ["xem", "sua"], "khach": ["xem"]}


def duoc_lam(vai, viec):
    return vai == "chu" or viec in DUOC.get(vai, [])


def so_trang(tong, moi_trang):
    return max(1, -(-tong // moi_trang))
