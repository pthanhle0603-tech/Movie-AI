"""Đặt tên tệp giao cho bên phát hành."""
import re
BO_DAU = {}
for _chu, _goc in (("àáảãạăằắẳẵặâầấẩẫậ", "a"), ("èéẻẽẹêềếểễệ", "e"), ("ìíỉĩị", "i"), ("òóỏõọôồốổỗộơờớởỡợ", "o"), ("ùúủũụưừứửữự", "u"), ("ỳýỷỹỵ", "y"), ("đ", "d")):
    BO_DAU.update({c: _goc for c in _chu})


def ten_tep(so_tap, ten_phim, duoi, ngon_ngu="vi"):
    """Tên tệp theo quy ước ten-tep."""
    goc = "".join(BO_DAU.get(c, c) for c in ten_phim.lower())
    goc = re.sub(r"[^a-z0-9]+", "-", goc).strip("-")
    while len(goc) > 40:
        goc = goc.rsplit("-", 1)[0] if "-" in goc else goc[:40]
    return f"tap-{so_tap:03d}_{goc}_{ngon_ngu}.{duoi}"
