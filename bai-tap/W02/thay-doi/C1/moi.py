import posixpath, re


def duong_ra(goc, ten):
    if ten.startswith(".."): raise ValueError("tên dẫn ra ngoài thư mục gốc")
    return posixpath.join(goc, ten)


def ten_an_toan(ten):
    return re.sub(r"[^\w-]", "_", ten)
