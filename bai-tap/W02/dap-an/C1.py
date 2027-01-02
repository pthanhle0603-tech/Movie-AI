import posixpath, re


def duong_ra(goc, ten):
    ra = posixpath.normpath(posixpath.join(goc, ten.replace("\\", "/"))); g = posixpath.normpath(goc)
    if not ra.startswith(g.rstrip("/") + "/"): raise ValueError("tên dẫn ra ngoài thư mục gốc")
    return posixpath.join(goc, ten)


def ten_an_toan(ten):
    return re.sub(r"[^\w-]", "_", ten) or "khong-ten"
