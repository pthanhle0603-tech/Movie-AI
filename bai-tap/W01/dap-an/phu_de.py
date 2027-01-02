"""Bản ĐÚNG, chỉ dùng để chấm kết quả sau khi chạy xong. Workflow không bao giờ thấy tệp này."""
import math


def ra_giay(moc):
    g, p, s = moc.strip().replace(",", ".").split(":")
    return int(g) * 3600 + int(p) * 60 + float(s)


def ra_moc(giay):
    if giay < 0: raise ValueError("số giây âm")
    n = math.floor(giay * 1000 + 0.5)
    return f"{n // 3600000:02d}:{n // 60000 % 60:02d}:{n // 1000 % 60:02d},{n % 1000:03d}"


def doi_gio(cau, lech, tu_cau=1):
    return [{**c, "bat_dau": max(0, c["bat_dau"] + lech), "ket_thuc": max(0, c["ket_thuc"] + lech)} if i >= tu_cau else dict(c) for i, c in enumerate(cau, 1)]


def doc_srt(noi_dung):
    cau = []
    for khoi in noi_dung.replace("\r\n", "\n").strip().split("\n\n"):
        dong = khoi.strip("\n").split("\n")
        if len(dong) < 2 or " --> " not in dong[1]: continue
        dau, cuoi = dong[1].split(" --> ")
        cau.append({"bat_dau": ra_giay(dau), "ket_thuc": ra_giay(cuoi), "chu": "\n".join(dong[2:])})
    return cau


def ghi_srt(cau):
    return "\n\n".join(f"{i}\n{ra_moc(c['bat_dau'])} --> {ra_moc(c['ket_thuc'])}\n{c['chu']}" for i, c in enumerate(cau, 1)) + "\n"


def ghi_vtt(cau):
    return "WEBVTT\n\n" + "\n\n".join(f"{ra_moc(c['bat_dau'])} --> {ra_moc(c['ket_thuc'])}\n{c['chu']}".replace(ra_moc(c["bat_dau"]), ra_moc(c["bat_dau"]).replace(",", "."), 1).replace(ra_moc(c["ket_thuc"]), ra_moc(c["ket_thuc"]).replace(",", "."), 1) for c in cau) + "\n"


def chong_nhau(cau):
    return [i + 1 for i in range(1, len(cau)) if cau[i]["bat_dau"] < cau[i - 1]["ket_thuc"]]


def doc_khong_kip(cau, toi_da=20, bo_dau_cach=False):
    return [i for i, c in enumerate(cau, 1) if len(c["chu"].replace(" ", "") if bo_dau_cach else c["chu"]) / (c["ket_thuc"] - c["bat_dau"]) > toi_da]


def khoang_lang(cau, toi_thieu=2):
    return [(a["ket_thuc"], b["bat_dau"]) for a, b in zip(cau, cau[1:]) if b["bat_dau"] - a["ket_thuc"] >= toi_thieu]


def tong_thoi_luong(cau):
    tong = toi = 0
    for c in cau: tong += max(0, c["ket_thuc"] - max(toi, c["bat_dau"])); toi = max(toi, c["ket_thuc"])
    return tong


def ngat_dong(chu, toi_da=32):
    dong = []
    for tu in chu.split():
        if dong and len(dong[-1]) + 1 + len(tu) <= toi_da: dong[-1] += " " + tu
        else: dong.append(tu)
    return "\n".join(dong)


def loc_trong(cau): return [dict(c) for c in cau if c["chu"].strip()]


def gop_cau_ngan(cau, toi_thieu=1):
    ra, cho = [], None
    for c in cau:
        c = {"bat_dau": cho["bat_dau"], "ket_thuc": c["ket_thuc"], "chu": cho["chu"] + " " + c["chu"]} if cho else dict(c); cho = None
        if c["ket_thuc"] - c["bat_dau"] < toi_thieu: cho = c
        else: ra.append(c)
    return ra + ([cho] if cho else [])


def tim_cau(cau, tu_khoa): return [i for i, c in enumerate(cau, 1) if tu_khoa.lower() in c["chu"].lower()]
