"""Chia một câu dài thành nhiều dòng để không tràn khung hình."""


def chia(chu, dai=42):
    """Ngắt ở dấu cách, không cắt đôi từ. Mỗi dòng dài nhất `dai` ký tự."""
    dong = [""]
    for tu in chu.split():
        thu = f"{dong[-1]} {tu}".strip()
        if len(thu) > dai and dong[-1]:
            dong.append(tu)
        else:
            dong[-1] = thu
    return "\n".join(dong)
