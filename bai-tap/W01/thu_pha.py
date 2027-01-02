"""Gỡ từng chốt trong bản chép: bài thử phải đỏ.  python thu_pha.py"""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; KEM = ("A01",); C, Q, H = "cua.py", "quy_trinh.py", "cham.py"
PHA = [
    (C, 'if len(gon(trich)) < 8:', 'if False:'),
    (C, '    if not bo: return f"câu trích không có', '    if not bo: return None\n    if False: return f"câu trích không có'),
    (C, 'set(c) ==', 'set(c) >='),
    (C, 'if c["nem"] not in NEM:', 'if False:'),
    (C, 'if not isinstance(vao, dict):', 'if False:'),
    (C, 'if ts is not None and (la :=', 'if False and (la :='),
    (C, 'if thieu := sorted(set(can) - set(vao)):', 'if thieu := []:'),
    (C, 'if t in KIEU and not', 'if False and not'),
    (C, 'c["bat_dau"] < c["ket_thuc"]', 'True'),
    (C, 'a["bat_dau"] <= b["bat_dau"]', 'True'),
    (C, 'return (ra, None) if ra else', 'return (ra, None) if True else'),
    (C, 'return type(a) is type(b) and a == b\n\n\ndef viet_test', 'return a == b\n\n\ndef viet_test'),
    (C, 're.sub(r\'[\\\\"]\', "\'", ghi_chu)', 'ghi_chu'),
    (Q, 'if r["nop"] is None:', 'if False:'),
    (Q, 'if len(ds) != 1:', 'if False:'),
    (Q, 'if loai == "khac":', 'if False:'),
    (Q, 'if ham not in C.MUC and not (loai == "cau_hoi"', 'if False and not (loai == "cau_hoi"'),
    (Q, 'and C.co_ten(ham, phieu)', ''),
    (Q, 'loai == "cau_hoi" and not ham', 'loai == "cau_hoi"'),
    (C, 'if re.search(r"\\.\\.\\.|…", trich)', 'if False'),
    (C, 'parse_constant=la', ''),
    (Q, 'if r["ket_luan"] == "dung_nhu_tai_lieu":', 'if False:'),
    (Q, 'if r["ket_luan"] == "tai_lieu_khong_noi":', 'if False:'),
    (Q, 'if v := C.trich_that(r["cau_tai_lieu"],', 'if v := None and ("",'),
    (Q, 'f"{C.CHUNG}\\n{ta}", f"tài', 'ta, f"tài'),
    (Q, 'if r["con_thieu"]:', 'if False:'),
    (Q, 'if ham != ham_router:', 'if False:'),
    (Q, 'if not C.co_ten(t, phieu) and', 'if False and'),
    (Q, 'if not r["hanh_vi"]:', 'if False:'),
    (Q, 'if v := C.trich_that(h["trich"], phieu, "phiếu"):', 'if v := None:'),
    (Q, 'if moi and not set(moi)', 'if False and not set(moi)'),
    (Q, 'if len(r["ket_qua"]) != len(ca):', 'if False:'),
    (Q, 'if q["nem"] != c["nem"] or not C.giong(m, c["mong"]):', 'if False:'),
    (Q, 'if q["nem"] != c["nem"] or not', 'if not'),
    (Q, 'if not any(x["ca"] == "1" for x in do):', 'if not do:'),
    (Q, 'if not any(x["ca"] == "1" for x in do):', 'if False:'),
    (Q, 'if not r["tim_thay"]:', 'if False:'),
    (Q, 'if not r["trich"] or', 'if'),
    (Q, 'if v := C.trich_that(t, re.sub(', 'if v := (lambda *a: None)(t, re.sub('),
    (Q, "{json.dumps(c['vao'], ensure_ascii=False)}", '{json.dumps(c, ensure_ascii=False)}'),
    (H, 'if not chay(sp["test"], DUNG):', 'if False:'),
    (H, 'if chay(sp["test"], ban_loi', 'if False and chay(sp["test"], ban_loi'),
    (H, 'if k.get("ket") == "hong":', 'if False:'),
    (H, 'if m["ra"] == "khong":', 'if False:'),
    (H, 'any(C.gon(t) in C.gon(C.MUC[m["ham"]][1]) for t in sp["trich"]) and', 'True and'),
    (C, '(?<!\\w)', '(?<![a-z_])'),
    (C, '(?!\\w)', '(?![a-z_])'),
    (C, 'parse_constant=la, parse_float=so', 'parse_constant=la'),
    (Q, 'CHET = ("het_gio", "khong_bao_ket_qua")', 'CHET = ("het_gio",)'),
    (Q, 'if not r["tinh_huong"].strip():', 'if False:'),
    (Q, 'if co and not moi:', 'if False:'),
    (Q, 'if not C.ten_hop_le(t):', 'if False:'),
    (Q, 'if xin_them and not do[0]["vi"]', 'if False and not do[0]["vi"]'),
    (Q, 'or not r["tra_loi"].strip()', ''),
    (Q, 're.sub(r"(?m)^#.*$", "", C.TAI_LIEU)', 'C.TAI_LIEU'),
    (Q, 'if v := C.trich_that(ds[0]["trich"], phieu, "phiếu"):', 'if v := None:'),
    (C, 'if all(set(x.split()) & PHU_DINH for x in bo) else None', 'if False else None'),
    (C, 'if all(set(x.split())', 'if any(set(x.split())'),
    (C, ' + " " + re.split(r"[.,;:!?()]", n[m.end():])[0]', ''),
    (Q, 'if chet(r): g', 'if False: g'),
    (Q, ' and not str(r["ly_do"]).startswith("error_max")', ''),
    (Q, 'if co and t in moi and t in C.ten_ts(ham):', 'if False:'),
    (Q, 'C.bat_buoc(ham) if co else ts,', 'C.bat_buoc(ham) if co else r["tham_so"],'),
]


def thu(x):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        for b in (O.name, *KEM): shutil.copytree(O.parent / b, Path(t) / b, ignore=shutil.ignore_patterns("__pycache__", "nhat-ky", "truoc-khi-va"))
        if x:
            f = Path(t) / O.name / x[0]; s = f.read_text(encoding="utf-8")
            if x[1] not in s: return "KHÔNG THẤY CHỖ PHÁ"
            f.write_text(s.replace(x[1], x[2], 1), encoding="utf-8", newline="\n")
        r = subprocess.run([sys.executable, "-X", "utf8", "-B", "thu.py"], cwd=Path(t) / O.name, capture_output=True, timeout=200); return "đỏ" if r.returncode else "xanh"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); assert thu(None) == "xanh", "bản chưa phá phải xanh"
    with ThreadPoolExecutor(6) as ex: kq = list(ex.map(thu, PHA))
    for x, k in zip(PHA, kq):
        if k != "đỏ": print(k, x)
    print(f"{kq.count('đỏ')}/{len(PHA)} chỗ phá bị bài thử bắt"); sys.exit(kq.count("đỏ") != len(PHA))
