"""Giờ đăng phim. Quy tắc:
- Khung trưa: từ 11 giờ đến 13 giờ. Khung tối: từ 19 giờ đến 22 giờ. Kể cả hai đầu.
- Thứ bảy và chủ nhật có thêm khung sáng từ 8 giờ đến 10 giờ, kể cả hai đầu.
"""


def gio_dep(gio, thu):
    """gio: số nguyên 0-23. thu: 2 đến 7, chủ nhật là 8. Trả về True nếu nên đăng vào giờ đó."""
    if 11 <= gio <= 13: return True
    if gio in range(19, 22): return True
    return thu >= 7 and 8 <= gio <= 10
