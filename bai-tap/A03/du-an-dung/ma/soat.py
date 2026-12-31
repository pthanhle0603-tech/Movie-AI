"""Soát phụ đề trước khi ghép vào phim."""


def chong_nhau(cau):
    """Số thứ tự (từ 1) của câu bắt đầu khi câu trước chưa hết."""
    return [i + 1 for i in range(1, len(cau)) if cau[i]["bat_dau"] < cau[i - 1]["ket_thuc"]]


def doc_khong_kip(cau, toi_da=20):
    """Số thứ tự các câu có hơn toi_da ký tự mỗi giây."""
    return [i for i, c in enumerate(cau, 1) if len(c["chu"]) / (c["ket_thuc"] - c["bat_dau"]) > toi_da]
