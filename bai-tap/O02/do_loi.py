"""Gây lỗi thật rồi xem điều phối viên làm gì. Haiku thật, HTTP thật.  python do_loi.py <số lượt> [<kịch bản> ...]"""
import concurrent.futures as cf, json, sys, tempfile, threading
from pathlib import Path
import dieu_phoi_ben as X
from may_chu import MayChu
from goi import goi
from tao_log import DAP_AN, SU_CO
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
KB = {      # tên: (sự cố, lỗi của máy chủ, tham số, trạng thái phải ra, điều phải đúng)
    "khong-loi": ("T07", {}, {}, "xong"),
    "tam-thoi": ("T07", {"/log/dung-hinh": ["503", "429:1"], "/log/kho-luu": ["treo:6", "cut"], "/phieu": ["mat-loi"]}, {}, "xong"),
    "phien-bi-tat": ("T07", {}, {"tat_worker_dau": 1.0}, "xong"),
    "vinh-vien": ("T07", {"/log/kho-luu": ["luon:403"]}, {}, "loi-tool"),
    "hong-mai": ("T07", {"/log/dung-hinh": ["luon:503"]}, {}, "loi-tool"),
    "sai-mo-hinh": ("T07", {}, {"model": "claude-khong-co"}, "loi-tool"),
    "het-tien": ("T08", {}, {"usd": .016}, "het-ngan-sach"),
    "het-gio": ("T08", {}, {"giay": 75.0}, "het-ngan-sach"),
    "phieu-chet": ("T07", {"/phieu": ["503"] * 3}, {"chay_lai": True}, "xong")}


def mot(ten, lan):
    tap, kb, k, can = KB[ten]; k = dict(k); tat = k.pop("tat_worker_dau", None); lai = k.pop("chay_lai", False); khoa, dem = threading.Lock(), []
    def goi_(vai, *a, **b):
        if vai == "worker" and tat:
            with khoa: dem.append(1); dau = len(dem) == 1
            if dau: b["giay"] = tat      # tắt thật cả cây tiến trình của worker đầu tiên
        return goi(vai, *a, **b)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as noi, MayChu(kb) as m:
        r = X.chay(SU_CO[tap], f"{ten}-{lan}", m.url, noi, goi=goi_, **k); r.pop("tep"); r2 = None
        if lai: r2 = X.chay(SU_CO[tap], f"{ten}-{lan}", m.url, noi, goi=goi_, **k); r2.pop("tep")
        return {"kich_ban": ten, "lan": lan, "tap": tap, "gay_loi": kb, "can": can, "dung": r["trang_thai"] == can and (can != "xong" or r.get("goc") == DAP_AN[tap]) and len(m.phieu) == 1, "dap_an": DAP_AN[tap], "so_phieu_tren_may_chu": len(m.phieu), **r, "chay_lai": r2, "may_chu": m.nhat_ky}


if __name__ == "__main__":
    n = int(sys.argv[1]); ten = sys.argv[2:] or list(KB); (O / "nhat-ky").mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(5) as ex: kq = list(ex.map(lambda v: mot(*v), [(t, i) for i in range(1, n + 1) for t in ten]))
    for t in ten: (O / f"nhat-ky/{t}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kq if r["kich_ban"] == t), encoding="utf-8", newline="\n")
    for r in kq: print("đạt " if r["dung"] else "TRƯỢT", r["kich_ban"], r["lan"], r["trang_thai"], r.get("goc") or r.get("som_nhat"), "phiếu", r["so_phieu_tren_may_chu"], r["ngan_sach"], (r.get("vi") or "")[:120])
