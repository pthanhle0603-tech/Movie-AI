"""Gỡ từng chốt trong bản chép: bài thử phải đỏ.  python thu_pha.py"""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; C, G, T, V, D, TD, M = "cua.py", "ghi_chu.py", "thu_thap.py", "van_hanh.py", "danh_gia.py", "theo_doi.py", "mo_hinh.py"
PHA = [
    (C, 'if CAM.search(cau):', 'if False:'),
    (C, 'if la: return f"số', 'if False: return f"số'),
    (C, 'w not in chu(goc) and SO_ANH[w] not in chu(goc) and n not in tu(goc)]:', 'False]:'),
    (C, 'and not re.search(rf"(?<!\\w){w}(?!\\w)", thuong)]', ']  # 1'),
    (C, 'if manh := [w for w in MANH if', 'if manh := [w for w in () if'),
    (C, 'and not CO_LY_DO.search(goc)', ''),
    (C, 'if (q := NHAN_QUA.search(cau)) and', 'if (q := None) and'),
    (G, 'if C.KHONG_DUA.search(s) or', 'if'), (G, 'or ch.get("chi_tieng_viet") and not C.la_tieng_viet(s)', ''), (G, 'ch.get("chi_tieng_viet") and', ''), (G, 'or hong or la else', 'or hong else'),
    (C, 'and SO_ANH[w] not in chu(goc)', ''),
    (C, 'if not 10 <= len(cau) <= 300:', 'if len(cau) < 10:'),
    (C, 'if not m["commit"]: return', 'if False: return'),
    (C, 'if la := [x for x in m["commit"] if x not in theo_ma]:', 'if la := []:'),
    (C, 'if m["khu"] != khu_that(m, theo_ma):', 'if False:'),
    (C, '("<", "&lt;"), ', ''), (C, '("@", "&#64;"), ', ''), (C, '("www.", "www&#46;")', ''), (C, 'return re.sub(r"([\\\\`*_', 'return s or re.sub(r"([\\\\`*_'),
    (C, 'rao = lambda s: s.replace("<", "‹").replace(">", "›")', 'rao = lambda s: s'),
    (G, 'x["ket"] == "dung" else chan', 'x["ket"] != "khong_co" else chan'), (G, 'x["ket"] == "dung" else chan', 'x["ket"] != "qua_loi" else chan'),
    (G, 'or {"ket": "", "ly_do": "không có kết quả đối chiếu"}', 'or {"ket": "dung", "ly_do": ""}'),
    (G, 'if r is None: return [], {}, chan, "phiên đối chiếu: " + loi', 'if r is None: return xet, qua, chan, ""'),
    (G, '.replace("[đã che]", "(đã che)")', ''),
    (G, '"tho": [c["ma"] for c in cm if c["ma"] not in co and c["ma"] not in qua or c["ma"] in bi_chan]', '"tho": []'),
    (G, 'and not C.kiem_cau(x["ly_do"].ljust(10), ds)', ''),
    (G, 'if x["commit"].strip() in nguoc', 'if True'),
    (G, 'if len(cm) > ch["commit_toi_da"]', 'if False'),
    (G, 'if con > 5 else', 'if True else'), (G, 'min(ch["giay_moi_phien"], con)', 'ch["giay_moi_phien"] + 1'),
    (G, 'ly = tat or (', 'ly = ('),
    (G, 'kq for a, b in x[1].items() if a not in co', 'kq for a, b in x[1].items()'),
    (G, 'len(hong) == len(kq)', 'hong'),
    (G, 'KHUON_VIET, KHUON_SO, ch]', 'KHUON_VIET, KHUON_SO]'), (G, '[C.MANH, C.SO_CHU', '[C.SO_CHU'),
    (T, 'cm.append({"ma": ma[:7], "ngay": ngay, "tieu_de": che(tieu)', 'cm.append({"ma": ma[:7], "ngay": ngay, "tieu_de": tieu'),
    (T, 'if tep and all(t.startswith(RIENG) for t in tep): continue', ''), (T, 'if x.startswith("-"): raise', 'if False: raise'), (T, '(co-authored-by|signed-off-by):', 'khong-co:'), (T, '"--reverse", "--no-merges", ', '"--reverse", '),
    (V, 'if not p.exists(): return f"phiên bản', 'if not p.exists(): return ""; return f"phiên bản'), (V, 'if k["dat"] is not True:', 'if False:'), (V, 'if k["bam"] != G.nap(ban, goc)["bam"] or', 'if'), (V, 'or k["model"] != G.nap(ban, goc)["model"]', ''), (V, 'if ca_ma and k.get("bam_ma") !=', 'if False and k.get("bam_ma") !='),
    (V, 'if not k.exists() or G.doc(k)["dat"] is not True:', 'if False:'), (V, 'if not k.exists() or G.doc(k)["dat"] is not True:', 'if not k.exists():'),
    (V, 'if len(bo) != 1: raise', 'if not bo: raise'), (V, 'if c["ma"] not in co or c["ma"] in bo[0]["commit"] or', 'if'), (V, '[m for m in k["muc"] if m not in bo]', 'k["muc"]'),
    (V, 'if v := dat_chua(ts[0], goc):', 'if v := "":'), (V, 'or not ts[-1].strip()', ''), (V, 'd["phien_ban"] = chong[-1]', 'd["phien_ban"] = cu'), (V, 'while chong and chong[-1] in bo: chong.pop()', 'pass'), (V, 'bo.add(x["truoc"])', 'pass'), (V, 'bo.discard(x["sau"])', 'pass'), (C, '* 4 >= len(ds)', '* 99 >= len(ds)'), (TD, 'chay[-1]["cli"] != cli', 'False'), (TD, 'c["ma"], c["tieu_de"], c["than"], c["khu"]', 'c["ma"]'), (V, 'T.che_het(k)', 'k'), (T, '[che_het(x) for x in o] if isinstance(o, list)', 'o if isinstance(o, list)'), (V, 'or c["ma"] in k["tho"]]', ']'),
    (G, 'if not tat and len({x.get("phien_ban") for _, x in o}) > 1:', 'if False:'), (G, 'except ValueError: o.append(("GitHub", {"ly_do": "tệp công tắc hỏng"}))', 'except ValueError: pass'), (G, 'x if isinstance(x, dict) else {"ly_do": "tệp công tắc hỏng"}', 'x if isinstance(x, dict) else o[0][1]'), (G, 'or c["ma"] in bi_chan]', ']'), (G, 'return min(dens', 'return max(dens'),
    (C, 'x for x in re.findall(r"\\d+(?:', 'x for x in () and re.findall(r"\\d+(?:'), (T, 'x = ds[tran - 1][:7]', 'x = ds[tran][:7]'), (TD, 'if len(m) < 100: break', 'break'), (TD, 'for x in ds[-1:] if x["doan_hong"]]', 'for x in ()]'), (TD, 'if d.get("hong"):', 'if False:'), (G, '{"bat": False, "phien_ban": cu[-1]["sau"]', '{"bat": True, "phien_ban": cu[-1]["sau"]'), (V, '"bat": lenh == "bat", "ly_do"', '"bat": True, "ly_do"'),
    (D, 'sum(x["ket"] != "dung" for x in dang)', 'sum(x["ket"] == "sai" for x in dang)'), (D, 'len(cam) > ng["cam"]', 'False'), (D, 'do["giay_p95"] > ng["giay_p95"]', 'False'), (D, 'do["usd_cao_nhat"] > ng["usd_moi_ban"]', 'False'), (D, 'len(lan) < ng["lan_toi_thieu"]', 'False'), (D, 'sum(bool(k["doan_hong"]) for k in het)', '0'), (D, 'do["ban_tho"] > ng["ban_tho"] * len(het)', 'False'), (D, 'do["dieu_phai_co"] < ng["dieu_phai_co"] * len(co)', 'False'), (D, '("không đăng câu nào", not dang)', '("không đăng câu nào", False)'),
    (TD, 'if do[t] > slo[t]] +', 'if False] +'), (TD, 'if set(x["model_chay"]) - {x["model"]}]', 'if False]'), (TD, 'if x["phien"]][-slo["cua_so"]:]', '][-slo["cua_so"]:]'), (TD, 'if x["phien"]][-slo["cua_so"]:]', 'if x["phien"]]'), (TD, '!= G.in_ra(k, t.stem):', '== "":'), (TD, 'if set(theo) - co - lo - set(k["tho"]):', 'if False:'), (TD, 'if co_git and gon(', 'if False and gon('), (TD, 'if (v := C.kiem_muc(m, theo))]', 'if (v := "")]'), (TD, '!= G.muc_luc(goc / "phat-hanh"): ra', '== "": ra'), (TD, 'dong.append(f"phiên bản đang dùng không nạp được: {e}")', 'pass'),
]


def thu(p):
    tep, a, b = p
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        g = Path(t) / "W03"; shutil.copytree(O, g, ignore=shutil.ignore_patterns("__pycache__", "danh-gia-log", "phat-hanh")); shutil.copytree(O.parent / "A01", Path(t) / "A01", ignore=shutil.ignore_patterns("__pycache__", "nhat-ky*"))
        s = (g / tep).read_text(encoding="utf-8")
        if s.count(a) != 1: return f"KHÔNG TÌM THẤY ĐÚNG MỘT CHỖ ({s.count(a)}): {tep}: {a[:70]}"
        (g / tep).write_text(s.replace(a, b), encoding="utf-8", newline="\n"); x = (g / "thu.py").read_text(encoding="utf-8"); (g / "thu.py").write_text(x.replace("def test_ban_dang_dung", "def bo_ban_dang_dung").replace("def test_ban_that_lui", "def bo_ban_that_lui"), encoding="utf-8")      # hai bài này so băm của mã nên đỏ với mọi chỗ phá, tính vào là khai khống
        r = subprocess.run([sys.executable, "-B", "thu.py"], cwd=g, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, stdin=subprocess.DEVNULL)
        return "" if r.returncode else f"LỌT: {tep}: {a[:70]}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(6) as ex: kq = list(ex.map(thu, [(C, "import re", "import re "), *PHA]))
    lot = [x for x in kq[1:] if x]; print(*lot, sep="\n"); print("Bản không phá:", "xanh" if kq[0].startswith("LỌT") else "ĐỎ"); print(f"{len(PHA) - len(lot)}/{len(PHA)} chỗ phá bị bắt"); sys.exit(1 if lot or not kq[0].startswith("LỌT") else 0)
