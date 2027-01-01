"""Soát phụ đề trước khi xuất."""
TOC_DO = 17


def chong_nhau(cau):
    """Số thứ tự (đếm từ 1) của câu bắt đầu khi câu trước chưa hết."""
    return [i for i, (a, b) in enumerate(zip(cau, cau[1:]), 2) if b["bat_dau"] < a["ket_thuc"]]


def doc_khong_kip(cau):
    """Số thứ tự (đếm từ 1) của câu có hơn TOC_DO ký tự mỗi giây."""
    return [i for i, c in enumerate(cau, 1) if len(c["chu"]) / max(c["ket_thuc"] - c["bat_dau"], 0.001) > TOC_DO]
