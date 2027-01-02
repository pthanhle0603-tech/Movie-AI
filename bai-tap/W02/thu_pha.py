"""Gỡ từng chốt trong bản chép: bài thử phải đỏ.  python thu_pha.py"""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; KEM = ("A01", "O01"); S, C = "song_song.py", "cham_ket_qua.py"
PHA = [
    (S, 'for t in luong: t.start()\n        for t in luong: t.join()', 'for t in luong: t.start(); t.join()'),
    (S, 't.join(han + DU)', 't.join()'),
    (S, 'giay=han)', 'giay=100)'),
    (S, 'han = s.han[vai]', 'han = 100'),
    (S, 'except Exception as e: hop', 'except KeyError as e: hop'),
    (S, '"hết giờ" if r["ly_do"] == "het_gio" else', '"xong" if r["ly_do"] == "het_gio" else'),
    (S, 'if hong: return "CHƯA SOÁT XONG"', 'if False: return "CHƯA SOÁT XONG"'),
    (S, '{len(loi)} lỗi phải sửa{them}', '{len(loi)} lỗi phải sửa'),
    (S, 'p["xep"] = "can-nguoi" if p["ly_do"] else ""', 'p["xep"] = "loai" if p["ly_do"] else ""'),
    (S, 'if p["ham"] not in s.ham:', 'if False:'),
    (S, 'set(p["vao"]) - set(ts) or', ''),
    (S, 'or set(can) - set(p["vao"])', ''),
    (S, 'if not isinstance(p["vao"], dict) or', 'if'),
    (S, 'except ValueError: p["gia_tri"] = p["gia_tri_json"]', 'except ValueError: return "hỏng"'),
    (S, 'if p["dieu_kien"] != "ra_bang" and not isinstance(p["gia_tri"], str):', 'if False:'),
    (S, 'isinstance(p["gia_tri"], str) and p["gia_tri"] else', 'True else'),
    (S, 'else: p["dap_ung"] = dap_ung(p, r)', 'elif dap_ung(p, r): p["xep"], p["ly_do"], p["dap_ung"] = "loai", "x", True\n            else: p["dap_ung"] = False'),
    (S, 'if r is None: p["xep"], p["ly_do"] = "can-nguoi"', 'if r is None: p["xep"], p["ly_do"] = "loai"'),
    (S, 'if kq is None: kq =', 'if kq is None: kq = [None] * len(con) if True else'),
    (S, 'if p["nhanh"] == "kiem-thu" and p["dap_ung"] else "loai"', 'if p["dap_ung"] else "loai"'),
    (S, 'if p["nhanh"] == "kiem-thu" and p["dap_ung"] else "loai"', 'if p["nhanh"] == "kiem-thu" else "loai"'),
    (S, 'if h["ket_luan"] == "on" and (nguoc or che):', 'if nguoc or che:'),
    (S, '(nguoc or che)', 'nguoc'),
    (S, 'p["nhanh"] == kia and', ''),
    (S, '(thieu := sorted(set(s.ham) - set(y[v])))', '(thieu := [])'),
    (S, 'gc += s.noi_suong(nhanh, ph); ', ''),
    (S, 'or p["xep"] == "loi") for p in ph)]', ') for p in ph)]'),
    (S, 'gon(s.cau_cua(p["ham"]))', 'gon(s.mo_ta)'),
    (S, '*p.get("gop_tu", [])]', ']'),
    (S, 'except ValueError: return None', 'except KeyError: return None'),
    (S, 'n.args.args + n.args.kwonlyargs', 'n.args.args'),
    (S, 'if d is None]', ']'),
    ('chay_ca.py', 'contextlib.redirect_stdout(sys.stderr)', 'contextlib.nullcontext()'),
    ('chay_ca.py', '(Exception, SystemExit)', 'Exception'),
    ('chay_ca.py', 'except (TypeError, ValueError): ra.append(None)', 'except (TypeError, ValueError): ra.append({"ra": None, "nem": "TypeError"})'),
    (S, 'if not x: p["xep"]', 'if not x: p["ly_do"] = "";  continue\n                if False: p["xep"]'),
    (S, 'if x["ket_qua_that"] == "khong_noi":', 'if False:'),
    (S, 'if len(gon(x["trich"])) < 8 or', 'if'),
    (S, 'or gon(x["trich"]) not in gon(s.cau_cua(p["ham"])):', ':'),
    (S, 'if x["ket_qua_that"] == "dung":', 'if False:'),
    (S, 'if g and g["ham"] == p["ham"]:', 'if g:'),
    (S, 'if g and g["ham"] == p["ham"]:', 'if False:'),
    (S, 'if that_: m["chon"]', 'if False: m["chon"]'),
    (S, 'elif treo: m["chon"]', 'elif False: m["chon"]'),
    (S, 'p.get("that") and p.get("trich") for p in loi', 'p.get("that") for p in loi'),
    (S, 'p.get("that") and p.get("trich") for p in loi', 'p.get("trich") for p in loi'),
    (S, 'if dang == co and all(', 'if all('),
    (S, 'and re.search(rf"\\b{p[\'ma\']}\\b", k["ban_gop"])', ''),
    (S, 'or k["ghi_chu"] or any(n["nop"] is None', 'or any(n["nop"] is None'),
    (S, 'or any(n["nop"] is None for n in nhanh.values()))', ')'),
    (S, 'or loi and k["ket_luan"] != "CHƯA GỘP ĐƯỢC" else 2', 'else 2'),
    (S, 'len(d) == 6 and', ''),
    (S, 'x[0] >= (1 if m == "R4" else 2)', 'x[0] >= 1'),
    (S, 'if k["ket_luan"] == "GỘP ĐƯỢC" and not k["rubric"]["dat"]:', 'if False:'),
    (S, 'chưa chấm được R4 tới R6"; k["ban_gop"] = ban_gop(k)', 'chưa chấm được R4 tới R6"'),
    (S, '"CẦN NGƯỜI XEM", f"{len(treo) + len(gc)} điểm chưa phân xử được") if treo or gc else', '"", "") if False else'),
    (S, '        if xet:\n            tin', '        if True:\n            tin'),
    (S, 'if r["nem"]: return p["dieu_kien"] == "khong_chua"', 'if False: return 1'),
    ('chay_that.py', '(?i)(users(?:', '(?i)(xsers(?:'),
    (C, 'if l == p["ham"]: return l', 'return l'),
    (C, '== dung: return None', '== dung: pass'),
    (C, 'if l == "duoc_tai" and dung[0] is not False: continue', 'pass'),
    (C, 'if ra(ma.replace(a, b), p) != dung: return l', 'return l'),
    (S, 'p["ham"] == m["ham"] and p["xep"] in ("loi", "trung")', 'p in x and p["xep"] in ("loi", "trung")'),
    (S, 'p["ham"] == m["ham"] and p["xep"] in', 'p["xep"] in'),
    (S, '+ (goi_lai(p) if x != "trung" else "")', ''),
    (S, 'if s.phien[-1]["tinh_trang"] == "xong" else', 'if True else'),
    (S, "m['ly_do_khong'].rstrip('.')) if x", "'') if x"),
    (S, '*([] if p["dap_ung"] else [', '*([] if True else ['),
    ('chay_that.py', '{re.escape(TEN)}', 'khong-co-ten-nay'),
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
