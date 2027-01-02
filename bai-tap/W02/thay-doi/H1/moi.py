def dong_lenh_loc(chu):
    for k in ("'", ":", "%"): chu = chu.replace(k, chr(92) + k)
    return f"drawtext=text='{chu}'"


def moc(giay):
    return f"{giay // 60:02d}:{giay % 60:02d}"
