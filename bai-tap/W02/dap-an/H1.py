def dong_lenh_loc(chu):
    for k in (chr(92), "'", ":", "%"): chu = chu.replace(k, chr(92) + k)
    return f"drawtext=text='{chu}'"


def moc(giay):
    return f"{giay // 3600}:{giay // 60 % 60:02d}:{giay % 60:02d}" if giay >= 3600 else f"{giay // 60:02d}:{giay % 60:02d}"
