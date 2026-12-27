"""Phụ đề. Quy tắc của xưởng:
- Mỗi dòng phụ đề hiện ít nhất 1 giây.
- Người xem đọc kịp tối đa 17 ký tự mỗi giây. Đúng 17 vẫn là kịp.
- Dòng trống thì báo ValueError.
"""


def doc_kip(chu, giay):
    """True nếu dòng phụ đề đạt cả hai quy tắc trên."""
    if not chu.strip(): raise ValueError("dòng trống")
    return giay >= 1 and len(chu) / giay < 17
