"""Chia một câu dài thành nhiều dòng để không tràn khung hình."""
import re
GACH = r"(?:<[^>]+>|\{[^}]*\})*[-–—] "      # gạch đầu lời thoại, có thể đứng sau thẻ định dạng


def _xep(chu, dai):
    dong = [""]
    for tu in chu.split():
        thu = f"{dong[-1]} {tu}".strip()
        if len(thu) > dai and dong[-1]:
            dong.append(tu)
        else:
            dong[-1] = thu
    return "\n".join(dong)


def chia(chu, dai=42):
    """Ngắt ở dấu cách, không cắt đôi từ. Mỗi dòng dài nhất `dai` ký tự. Câu mở bằng gạch ngang và dấu cách là lời thoại: mỗi người nói một dòng riêng."""
    chu = chu.strip()
    loi = re.split(r"\n\s*(?=" + GACH + ")", chu) if re.match(GACH, chu) else [chu]
    return "\n".join(_xep(x, dai) for x in loi)
