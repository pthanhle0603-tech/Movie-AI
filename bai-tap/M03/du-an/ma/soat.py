"""Soát phụ đề trước khi xuất."""
TOC_DO = 17


def chong_nhau(cau):
    """Số thứ tự (đếm từ 1) của câu có lúc hiện cùng một câu đứng trước nó trong danh sách."""
    return [i for i, b in enumerate(cau, 1) if any(a["bat_dau"] < b["ket_thuc"] and b["bat_dau"] < a["ket_thuc"] for a in cau[:i - 1])]


def doc_khong_kip(cau):
    """Số thứ tự (đếm từ 1) của câu có hơn TOC_DO ký tự mỗi giây, không đếm dấu xuống dòng."""
    return [i for i, c in enumerate(cau, 1) if len(c["chu"].replace("\n", "")) / max(c["ket_thuc"] - c["bat_dau"], 0.001) > TOC_DO]
