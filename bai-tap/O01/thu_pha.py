"""Gỡ từng chốt trong bản chép: bài thử phải đỏ.  python thu_pha.py"""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent
D, P = "dieu_phoi.py", "phan_loai.py"
PHA = [(D, '*k.get("nghi", [])]', "]"), (P, "|đến|den|tới|toi|", "|"), (P, "if ro: ro |= hoa", "if False: pass"), (P, r"(0\d{1,2}(?!", r"(00\d{1,2}(?!"), (P, "NGAY.search(cau[:m.start()]) or not", "not"), (P, "and not NGAY.search(cau[:m.start()]))", ")"),
       (D, "if len(s.da_mo) >= TRAN_WORKER: raise", "if False: raise"), (D, "if len(s.da_mo) >= TRAN_WORKER: raise", "if len(s.da_mo) > TRAN_WORKER: raise"), (D, "        with s.khoa:\n            if len(s.da_mo)", "        if True:\n            if len(s.da_mo)"),
       (D, "threading.Semaphore(TRAN_SONG_SONG)", "threading.Semaphore(99)"), (D, "if len(he) > con:", "if False:"), (D, "lambda n: soat_ke_hoach(n, TRAN_LUOT_DAU))", "lambda n: soat_ke_hoach(n, TRAN_WORKER))"), (D, "TRAN_HOI_LAI = 1", "TRAN_HOI_LAI = 0"), (D, "TRAN_HOI_LAI = 1", "TRAN_HOI_LAI = 2"),
       (D, 'if k["hong"] and not k["thoi"] and doi.con():', "if False:"), (D, 'if k["hong"] and not k["thoi"] and doi.con():', 'if k["hong"]:'), (D, '+ "\\nLần trước báo cáo bị trả vì: " + "; ".join(k["loi"])', ""), (D, "][:doi.con()]", "]"), (D, "chua_tra = con_nghi(bao) | {", "chua_tra = {"), (D, "        if them: chay(them, 2)", "        if False: chay(them, 2)"),
       (D, 'if x["he"] not in da:', "if True:"), (D, 'or log[d - 1].strip() != p["nguyen_van"].strip()', ""), (D, "if not 1 <= d <= len(log) or", "if d > len(log) or"), (D, 'if (nop["thay"] == "bat-thuong") != bool(nop["phat_hien"]):', "if False:"), (D, "BAO_CAO, (he,), ", "BAO_CAO, tuple(HE), "),
       (D, "    if hong: return xong(", "    if False: return xong("), (D, "    if not ph: return xong(", "    if False: return xong("), (D, 'if la := [m for m in {nop["goc"], *nop["chuoi"]} if m not in ma]:', "if la := []:"), (D, 'if nop["chuoi"] and nop["chuoi"][0] == nop["goc"] else', "if True else"), (D, 'if ma[b]["gio"] < ma[a]["gio"]]', "if False]"), (D, 'if ma[b]["gio"] < ma[a]["gio"]]', 'if ma[b]["gio"] < ma[nop["goc"]]["gio"]]'), (D, "ghi, xong, True, bo, viet)", "ghi, xong, True, (), viet)"), (D, '*(x["he"] for x in xin)}', "}"),
       (D, 'return [] if nop["can_hoi_nguoi"].strip() else', "return [] if True else"), (D, 'if pl["duong"] == NGUOI: return', "if False: return"), (D, "== NHIEU and not mot_worker:", "== NHIEU:"), (D, "    if not mot_worker:", "    if True:"), (D, "except Exception as e: r =", "except KeyError as e: r ="), (D, 'if th["ket_luan"] == "khong-ro": thieu', "if False: thieu"),
       (D, "them, bo = xin[:doi.con()]", "them, bo = xin"), (D, 'for x in th["tra_them"] if x["he"] not in da}', 'for x in th["tra_them"]}'), (D, "and them and not het_luot:", "and them:"), (D, "and them and not het_luot:", "and False:"), (P, "if la := sorted(tap - TAP):", "if la := []:"), (P, "if len(tap) != 1: return", "if not tap: return"), (P, "if len(tap) != 1: return", "if len(tap) > 1: return"), (P, 'if k["duong"] == NGUOI or k["ly_do_hoi_nguoi"] != "khong":', 'if k["duong"] == NGUOI:'), (P, 'if k["duong"] == NGUOI or k["ly_do_hoi_nguoi"] != "khong":', 'if k["ly_do_hoi_nguoi"] != "khong":'),
       (P, 'if not k["trieu_chung"].strip(): return', "if False: return"), (P, 'if k["doi_chieu"] != "khong": return', "if False: return"), (P, 'if len(he) > 1 or k["duong"] == NHIEU: return', "if False: return"), (P, 'if len(he) > 1 or k["duong"] == NHIEU: return', "if len(he) > 1: return"), (P, "if len(he) > 1 or", "if len(k['cach_hieu']) > 1 or"), (P, "if not tap and thu:", "if False:"), (P, "while n := TIEP.match(cau, i)", "while n := None"), (P, 'unicodedata.normalize("NFC", cau)', "cau"), (P, "    if not k: return", "    if k is False: return"), (P, r"(?<![^\W_])(tập", "(tập"), (P, r"(0*\d{1,3})(?![^\W_])" + '")', r"(0*\d{1,3})" + '")')]


def mot(x):
    tep, cu, moi = x
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for b in ("A01", "O01"): shutil.copytree(O.parent / b, Path(d, b), ignore=shutil.ignore_patterns("__pycache__", "nhat-ky", "truoc-khi-va"))
        p = Path(d, "O01", tep); s = p.read_text(encoding="utf-8")
        if s.count(cu) != 1: return x, f"chỗ gỡ xuất hiện {s.count(cu)} lần"
        p.write_text(s.replace(cu, moi), encoding="utf-8", newline="\n")
        try: r = subprocess.run([sys.executable, "-X", "utf8", "-B", "thu.py"], cwd=p.parent, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=60)
        except subprocess.TimeoutExpired: return x, "bắt được"
    return x, "LỌT" if not r.returncode else "bắt được" if "Ran " in r.stderr else "không chạy được: " + r.stderr[-200:]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(6) as ex: kq = list(ex.map(mot, PHA))
    [print(k, "|", x[1][:90], "->", x[2][:60]) for x, k in kq if k != "bắt được"]; print(f"{sum(k == 'bắt được' for _, k in kq)}/{len(PHA)} chốt bị gỡ thì bài thử đỏ"); sys.exit(any(k != "bắt được" for _, k in kq))
