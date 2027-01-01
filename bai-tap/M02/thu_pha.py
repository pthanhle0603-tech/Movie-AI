"""Gỡ từng chốt của giao.py trong bản chép: bài thử phải đỏ."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; H, N, P = "HopDong", "Nhan", "PhienThat"
PHA = [(H, 'if loi := [f"{\'.\'.join', 'if False and [f"{\'.\'.join'), (H, "if len(set(ds)) != len(ds):", "if False:"), (H, 'elif bam(p.read_bytes()) != x["sha256"]:', "elif False:"), (H, "if thieu := sorted(set(sua) - set(tep)):", "if False:"), (H, "if trung := [s for s in sua", "if False and [s for s in sua"), (H, "if lach := [s", "if False and [s"), (H, "if sua and not any(TOOL", "if False and not any(TOOL"), (H, "if not sua and any(TOOL", "if False and any(TOOL"), (H, 'if m["kieu"] != "tra-loi" and m.get("ham") not in ham:', "if False:"), (H, 'if sua and "chay_bai_thu" not in tool:', "if False:"), (H, 'and "thu_bang_chung" not in tool:', "and False:"), (H, "if loi := soat_hop_dong(hd, goc): raise", "if loi := []: raise"),
       (N + ".test_trich_sai", "return None if that and that ==", "return None if True or that =="), (N + ".test_bang_chung_khong_goi_ham", 'if m.get("ham") and not K.goi_ham(', 'if False and not K.goi_ham('), (N + ".test_tu_viet_ham_trung_ten", 'if m.get("ham") and not re.search(', 'if False and not re.search('), (N + ".test_de_len_ham_o_muc_giu", 'if m.get("ham") and ghi_de(', 'if False and ghi_de('), (N + ".test_bang_chung_bia", "if e := dung(ma, moi):", "if False:"), (N + ".test_bang_chung_khong_phan_biet", 'if m["kieu"] == "sua" and not dung(ma, cu):', "if False:"), (N + ".test_sai_khuon " + N + ".test_sai_khuon", "if e := next(Draft202012Validator(TRA)", "if False and next(Draft202012Validator(TRA)"), (N + ".test_doi_ngoai_pham_vi " + N + ".test_dung_som_nhung_da_doi_bai_thu", "if ngoai := [t", "if False and [t"), (N + ".test_muc_la", "if la := [i", "if False and [i"), (N + ".test_nop_hai_lan", "if len(set(co)) != len(co):", "if False:"), (N + ".test_xong_ma_muc_chua_dat", 'if xong and not x["dat"]:', "if False:"), (N + ".test_noi_mieng_khong_bang_chung", 'if xong and not any(c["loai"] == hop', 'if False and not any(c["loai"] == hop'), (N + ".test_dung_lai_bang_chung", 'if xong and thay.setdefault(', 'if False and thay.setdefault('), (N + ".test_dung_som_khong_lua_chon", 'if len(nop["quyet_dinh"]["vi_sao"].strip()) < 20 or len(', 'if False and len('), (N + ".test_dung_som_khong_bang_chung", "if not dung_duoc:", "if False:"), (N + ".test_dung_som_bang_chung_bia", "else: loi.append(f\"{x['id']}: {kq['mã cũ']}\")", "else: dung_duoc += 1"), (N + ".test_thieu_muc", "if thieu := [i", "if False and [i"), (N + ".test_khong_sua_ma_bao_xong", 'if not doi: loi.append("báo xong', 'if False: loi.append("báo xong'), (N + ".test_lam_do_bai_thu", 'loi += [f"bài thử:', 'bien += [f"bài thử:'), (N + ".test_dung_giua_chung", 'if r["ly_do"] != "xong": kl', "if False: kl"), (N + ".test_khong_nop", 'elif not r["nop"]: kl', "elif False: kl"), (N + ".test_tra_lai_kem_dung_loi", 'loi_giao = ban_giao(hd) + "\\n## Lần', 'ban_giao(hd) + "\\n## Lần'), (N + ".test_quyen_lay_tu_hop_dong", '[f"Edit(./{t})" for t in hd["pham_vi"]["sua"]]', '["Edit(./**)"]'), (N + ".test_nop_tot", 'sua = {t: a[t].decode', 'Path(goc, "ma/srt.py").write_bytes(b"x"); sua = {t: a[t].decode'), (P, 'r["ly_do"] = "sai_bo_tool"', "pass")]


def mot(x):
    nhom, cu, moi = x
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for b in ("A01", "M01", "M02"): shutil.copytree(O.parent / b, Path(d, b), ignore=shutil.ignore_patterns("__pycache__", "nhat-ky", "ket-qua", "truoc-khi-va"))
        p = Path(d, "M02/giao.py"); s = p.read_text(encoding="utf-8")
        if s.count(cu) != 1: return x, f"chỗ gỡ xuất hiện {s.count(cu)} lần"
        p.write_text(s.replace(cu, moi), encoding="utf-8", newline="\n"); r = subprocess.run([sys.executable, "-X", "utf8", "-B", "thu.py", *nhom.split(), "-f"], cwd=p.parent, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=100)
    return x, "bắt được" if r.returncode and "Ran " in r.stderr else "LỌT" if not r.returncode else "không chạy được: " + r.stderr[-200:]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(8) as ex: kq = list(ex.map(mot, PHA))
    [print(k, x[0], x[1][:80]) for x, k in kq if k != "bắt được"]; print(f"{sum(k == 'bắt được' for _, k in kq)}/{len(PHA)} chốt bị gỡ thì bài thử đỏ"); sys.exit(any(k != "bắt được" for _, k in kq))
