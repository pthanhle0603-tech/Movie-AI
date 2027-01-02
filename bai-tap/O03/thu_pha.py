"""Gỡ từng chốt trong bản chép: bài thử phải đỏ.  python thu_pha.py"""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent
PHA = [("range(1, 2 + TRAN_SUA)", "range(1, 9)"), ("range(1, 2 + TRAN_SUA)", "range(1, 2)"), ("if not truot: return", "if True: return"), ("if not truot: return", "if len(truot) < 2: return"), ('if la := [m for m in y["dua_vao"] if m not in co] or', "if la := [] or"), ('([] if y["dua_vao"] else ["trống"])', "[]"), ('if not nop["y"]: loi', "if False: loi"), ("if chuan(x) not in duoc]", "if False]"), ("SO.findall(goc +", 'SO.findall(" ".join(co.values()) +'), ('loi["thu-tu"] = D.soat_tong_hop(nop, ph); ', ""),
       ("loi if nop[\"can_hoi_nguoi\"].strip() else", "loi if True else"), ('or not all(x["dat"] for x in kq.values()): ghi', ": ghi"), ('if nop["ket_luan"] == "khong-ro" or not all', "if not all"), ('bool(p and p[k]["dat"])', 'bool(not p or p[k]["dat"])'), ("if hong: break", "pass"), ("hang < tot[0]", "True"), ("hang < tot[0]", "hang > tot[0]"), ('ph, cau)[1], bool({"nguon", "thu-tu"} & truot.keys()),', "ph, cau)[1], 0,"), ("if lan == 1 + TRAN_SUA and", "if False and"), ('len(nop["y"]) > TRAN_Y', "False"), ('KHONG_CHAN = {"chong-do", "du"}', 'KHONG_CHAN = {"chong-do", "du", "goc"}'), ('KHONG_CHAN = {"chong-do", "du"}', 'KHONG_CHAN = {"chong-do", "du", "chuoi"}'), ("and con_do(nop, giu)", "and bool(giu)"), ('return {nop["goc"], *nop["chuoi"]} <=', 'return {nop["goc"]} <='), ("if cat_roi and", "if False and"), ('if nop["ket_luan"] == "khong-ro" and tot and not tot[0][0]: break', "pass"), ("and tot and not tot[0][0]: break", "and tot: break"), ("(THIEU if cat_roi else \"\")", "\"\""), ("x = x.lower()", "pass"), ("|[A-Z][A-Z0-9]{1,4}", ""), ('(THIEU if "du" in truot or len(giu) < len(nop["y"]) else "")', '""'), ('(THIEU if "du" in truot or len(giu) < len(nop["y"]) else "")', '(truot["du"] if "du" in truot else "")'), ("or len(giu) < len(nop[\"y\"]) else", "else"), ('cat(nop, ph, cau)["y"] if "nguon" in truot else', ""), ("if i not in y_hong]", "]"), ("if y_hong and all(1 <= i <= len(giu) for i in y_hong) else []", ""), ("and all(1 <= i <= len(giu) for i in y_hong) else", "else"), ("hang = (not rut(nop, truot, y_hong, ph, cau)[1],", "hang = (0,"), ('"chuoi": [], "y": [], "giai_thich": "Các phát', '"chuoi": [], "giai_thich": "Các phát'), ("for a, b in combinations(v, 2)}", "for v in [set().union(*theo.values())] for a, b in combinations(v, 2)}"), ("|(?<=\\d[xX]))", ")"), ('SO.findall(bo_ma(y["noi"], y["dua_vao"]))', 'SO.findall(y["noi"])'), ("TEP + r\"|", "r\""), ('"ket_luan": "khong-ro", "goc": "", "chuoi": [], "y": giu', '"ket_luan": "ro", "goc": "", "chuoi": [], "y": giu'), ("tin + them, KHUON", "tin, KHUON"), ("    if not tot: return None", "    pass"), ("duoc |= {x[2:] for x in duoc", "duoc |= {x for x in duoc"), (" | hieu(goc)", ""), ('x.replace(",", ".")', "x")]


def mot(x):
    cu, moi = x
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for b in ("A01", "O01", "O03"): shutil.copytree(O.parent / b, Path(d, b), ignore=shutil.ignore_patterns("__pycache__", "nhat-ky", "truoc-khi-va"))
        p = Path(d, "O03/tong_hop.py"); s = p.read_text(encoding="utf-8")
        if s.count(cu) != 1: return x, f"chỗ gỡ xuất hiện {s.count(cu)} lần"
        p.write_text(s.replace(cu, moi), encoding="utf-8", newline="\n"); r = subprocess.run([sys.executable, "-X", "utf8", "-B", "thu.py"], cwd=p.parent, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=80)
    return x, "LỌT" if not r.returncode else "bắt được" if "Ran " in r.stderr else "không chạy được: " + r.stderr[-200:]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(6) as ex: kq = list(ex.map(mot, PHA))
    [print(k, "|", x[0][:90], "->", x[1][:60]) for x, k in kq if k != "bắt được"]; print(f"{sum(k == 'bắt được' for _, k in kq)}/{len(PHA)} chốt bị gỡ thì bài thử đỏ"); sys.exit(any(k != "bắt được" for _, k in kq))
