def the_anh(nguon, mo_ta):
    thoat = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<img src="{thoat(nguon)}" alt="{thoat(mo_ta)}">'


def phut_doc(so_tu, moi_phut):
    return so_tu // moi_phut + 1 if so_tu else 0
