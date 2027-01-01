"""Gỡ từng chốt của doi_chieu.py trong bản chép: bài thử phải đỏ."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent
PHA = [("So.test_mot_nguoi_tich_hop", "if not isinstance(n, str) or not re.fullmatch(", "if False and not re.fullmatch("), ("So.test_mot_nguoi_tich_hop", '[A-Za-z0-9-]{3,39}', ".+"), ("So.test_nguoi_tich_hop_la_mot_ben", "elif n.casefold() in VAI:", "elif False:"), ("So.test_xac_nhan", 'if x and (x.get("nguoi") != n or', "if x and ("), ("So.test_xac_nhan", 'or not all(str(x.get(k) or "").strip() for k in ("luc", "loi"))', ""), ("So.test_bo_sot_mau_thuan", "if thieu := sorted(set(thay) - set(co)):", "if False:"), ("So.test_quyet_cho_khong_co", "if thua := sorted(", "if False and sorted("), ("So.test_quyet_hai_lan", 'if len(co) != len(so["mau_thuan"]):', "if False:"), ("So.test_bo_sot_mot_ben", 'if thieu := {"review-api"', 'if False and {"review-api"'),
       ("So.test_trich_ben_sai", 'if not 1 <= b["dong"] <= len(d) or d[b["dong"] - 1].strip() != b["nguyen_van"]:', "if False:"), ("So.test_khong_xet_mot_ben", "if not {\"giu-nguyen\", f\"de-xuat-{m['de_xuat']}\"} <= set(pa) or chon", "if chon"), ("So.test_chon_ngoai_danh_sach", "or chon not in pa:", ":"), ("So.test_khong_ly_do", 'if len(m["ly_do"].strip()) < 40:', "if False:"), ("So.test_khong_noi_vi_sao_bo", "if thieu := [p for p in pa if p != chon and len(", "if False and [p for p in pa if p != chon and len("), ("So.test_chon_phuong_an_truot", "if hong := [", "if False and ["), ("So.test_bo_ma_khong_co_bang_chung", "if p != chon and all(bang[i, p])]", "if False]"), ("So.test_lay_loi_mot_ben_lam_can_cu", 'if c["tep"] in VAI.values() or not c["tep"].startswith("quy-uoc/"):', "if False:"), ("So.test_lay_loi_mot_ben_lam_can_cu", 'or not c["tep"].startswith("quy-uoc/")', ""), ("So.test_can_cu_bia", 'if not (1 <= c["dong"] <= len(d)) or', "if False and"), ("So.test_can_cu_bia", 'if not c["url"].startswith("https://") or', "if"), ("So.test_can_cu_bia", 'or len(c["nguyen_van"]) < 10', ""), ("So.test_can_cu_bia", r'or not re.fullmatch(r"\d{4}-\d\d-\d\d", c["ngay_doc"])', ""), ("So.test_nguoi_tich_hop_la_may", 'elif n.casefold().startswith("claude") or', "elif False and"), ("So.test_can_cu_bia", 'if len(c["cach_do"]) < 30:', "if False:"), ("So.test_can_cu_bia", 'else: return f"không có loại', 'else: f"không có loại'), ("So.test_bang_chung_khong_goi_ham", 'if not K.goi_ham(b["ca"]', 'if False and not K.goi_ham(b["ca"]'),
       ("Tim.test_de_xuat_moi_chua_co_ban_va", "if set(md) != set(DE_XUAT):", "if False:"), ("Tim.test_ban_va_khong_doi_gi", 'if not vd or not vd[0].startswith("ví dụ 1:"):', "if False:"), ("Tim.test_cho_va_khong_con", "if s.count(cu) != 1:", "if False:"),
       ("Gop.test_lam_hon_dieu_da_quyet", "if dung.get(t) != g.get(t):", "if False:"), ("Gop.test_sua_len_tep_cua_cac_ben", "if dung.get(t) != g.get(t):", "if t not in VAI.values() and dung.get(t) != g.get(t):"), ("Gop.test_so_lach_sang_sua_ma", "if la := [x[0]", "if False and [x[0]"), ("So.test_duong_vong_toi_loi_mot_ben", 'if p.resolve().parent != Path(goc, "quy-uoc").resolve():', "if False:"), ("So.test_duong_vong_toi_loi_mot_ben", 'if "movie-ai" in c["url"].casefold():', "if False:"), ("Gop.test_lam_hon_dieu_da_quyet", "for t in sorted(set(dung) | set(g)):", "for t in sorted(dung):"), ("Gop.test_tai_lieu_con_noi_kieu_cu", "for dat, chu in [K.kiem(gop, v, t)] if not dat]", "for dat, chu in [K.kiem(gop, v, t)] if False]"), ("Gop.test_quyet_dinh_khong_duoc_khoa", "return [] if K.kiem_test(d, VAI[\"test\"]) else [", "return [] if True else ["), ("Gop.test_trang_khop_so", '"**Chưa xác nhận.** Các quyết định dưới đây là đề xuất."', '""')]


def mot(x):
    ca, cu, moi = x
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for b in ("A01", "M01", "M03"): shutil.copytree(O.parent / b, Path(d, b), ignore=shutil.ignore_patterns("__pycache__", "nhat-ky", "truoc-khi-va"))
        p = Path(d, "M03/doi_chieu.py"); s = p.read_text(encoding="utf-8")
        if s.count(cu) != 1: return x, f"chỗ gỡ xuất hiện {s.count(cu)} lần"
        p.write_text(s.replace(cu, moi), encoding="utf-8", newline="\n"); r = subprocess.run([sys.executable, "-X", "utf8", "-B", "thu.py", ca, "-f"], cwd=p.parent, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=100)
    return x, "bắt được" if r.returncode and "Ran " in r.stderr else "LỌT" if not r.returncode else "không chạy được: " + r.stderr[-200:]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(4) as ex: kq = list(ex.map(mot, PHA))
    [print(k, x[0], x[1][:80]) for x, k in kq if k != "bắt được"]; print(f"{sum(k == 'bắt được' for _, k in kq)}/{len(PHA)} chốt bị gỡ thì bài thử đỏ"); sys.exit(any(k != "bắt được" for _, k in kq))
