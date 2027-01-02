def dem_khung(ms, fps):
    if ms < 0: raise ValueError("thời gian âm")
    return -(-ms * fps // 1000)


def lenh_cat(vao, ra, tu, toi):
    if toi <= tu: raise ValueError("điểm cuối phải sau điểm đầu")
    tep = lambda t: "./" + t if t.startswith("-") else t
    return ["ffmpeg", "-ss", str(tu), "-to", str(toi), "-i", tep(vao), tep(ra)]
