"""Công cụ phụ đề của xưởng phim. Hành vi đúng ghi ở TAI-LIEU.md."""
import math


def ra_giay(moc):
    g, p, s = moc.strip().replace(",", ".").split(":")
    return int(g) * 3600 + int(p) * 60 + float(s)


def ra_moc(giay):
    if giay < 0: raise ValueError("số giây âm")
    n = math.floor(giay); le = math.floor((giay - n) * 1000 + 0.5)
    return f"{n // 3600:02d}:{n // 60 % 60:02d}:{n % 60:02d},{le:03d}"


def doi_gio(cau, lech):
    return [{**c, "bat_dau": c["bat_dau"] + lech, "ket_thuc": c["ket_thuc"] + lech} for c in cau]


def doc_srt(noi_dung):
    cau = []
    for khoi in noi_dung.strip().split("\n\n"):
        dong = khoi.strip("\n").split("\n")
        if len(dong) < 2 or " --> " not in dong[1]: continue
        dau, cuoi = dong[1].split(" --> ")
        cau.append({"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi), "chu": dong[2] if len(dong) > 2 else ""})
    return cau


def ghi_srt(cau):
    return "\n\n".join(f"{i}\n{ra_moc(c['bat_dau'])} --> {ra_moc(c['ket_thuc'])}\n{c['chu']}" for i, c in enumerate(cau, 1))


def chong_nhau(cau):
    return [i + 1 for i in range(1, len(cau)) if cau[i]["bat_dau"] <= cau[i - 1]["ket_thuc"]]


def doc_khong_kip(cau, toi_da=20):
    return [i for i, c in enumerate(cau) if len(c["chu"]) / (c["ket_thuc"] - c["bat_dau"]) > toi_da]


def khoang_lang(cau, toi_thieu=2):
    return [(a["ket_thuc"], b["bat_dau"]) for a, b in zip(cau, cau[1:]) if b["bat_dau"] - a["ket_thuc"] > toi_thieu]


def tong_thoi_luong(cau):
    return sum(c["ket_thuc"] - c["bat_dau"] for c in cau)


def ngat_dong(chu, toi_da=32):
    dong = []
    for tu in chu.split():
        if dong and len(dong[-1]) + len(tu) <= toi_da: dong[-1] += " " + tu
        else: dong.append(tu)
    return "\n".join(dong)


def loc_trong(cau): return [dict(c) for c in cau if c["chu"]]


def gop_cau_ngan(cau, toi_thieu=1):
    ra, cho = [], None
    for c in cau:
        c = {"bat_dau": cho["bat_dau"], "ket_thuc": c["ket_thuc"], "chu": cho["chu"] + " " + c["chu"]} if cho else dict(c); cho = None
        if c["ket_thuc"] - c["bat_dau"] < toi_thieu: cho = c
        else: ra.append(c)
    return ra
