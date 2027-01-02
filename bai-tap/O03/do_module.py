"""So điều phối với cách đơn giản hơn trên bộ giữ riêng (bo_moi.py), CÙNG ngân sách cho mỗi sự cố.  python do_module.py <cách> <số lượt> [<đuôi tên tệp>]
  dieu-phoi    cả hệ thống: phân loại (O01), thử lại và ngân sách (O02), tổng hợp có chấm và sửa (O03)
  mot-worker   phân loại rồi đúng một worker
  mot-phien    một phiên đọc cả năm log, được tiêu cả phần ngân sách"""
import concurrent.futures as cf, json, sys, tempfile
import tong_hop as T
from bo_moi import DAP_AN, KHO, SU_CO
D, O = T.D, T.O; sys.path.insert(0, str(O.parent / "O02")); sys.stdout.reconfigure(encoding="utf-8")
import dieu_phoi_ben as X, do_dieu_phoi as Q, phan_loai as P
from goi import goi
from may_chu import MayChu
USD, GIAY = .02, 300.0            # chốt trước khi chạy lần đầu
D.KHO = KHO; P.TAP.update(SU_CO); D.HE_WORKER = D.HE_WORKER.replace("khoảng 500 dòng", "khoảng 1.000 đến 2.500 dòng"); Q.HE_MOT = Q.HE_MOT.replace("khoảng 300 đến 500 dòng", "khoảng 1.000 đến 2.500 dòng"); X.DE_DANH_USD = .006


def mot(v):
    cach, lan, tap = v; cau = SU_CO[tap]
    if cach == "mot-phien":
        do = {}
        def g(*a, **k): r = goi(*a, **k, goc=KHO, usd=USD, giay=GIAY); do.update(usd=r["usd"], ly_do=r["ly_do"]); return r
        r = Q.mot_phien(cau, g); tt = "xong" if r["ket"] == "ket-luan" else "het-ngan-sach" if do["ly_do"] in ("error_max_budget_usd", "het_gio") else "can-nguoi"; r = {**r, "trang_thai": tt, "usd": do["usd"]}
    else:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as noi, MayChu(goc=KHO) as m:
            r = X.chay(cau, f"{cach}-{tap}-{lan}", m.url, noi, usd=USD, giay=GIAY, them={"viet": T.tong_hop} if cach == "dieu-phoi" else {"mot_worker": True}); r.pop("tep"); r = {**r, "usd": r["ngan_sach"]["usd"], "giay": r["ngan_sach"]["giay"], "token": sum(x.get("token") or 0 for x in r["vet_dieu_phoi"] + r["vet"])}
    cham = "dung" if (r.get("goc") if r["trang_thai"] == "xong" else None) == DAP_AN[tap] else "sai" if r["trang_thai"] == "xong" else "chuyen-nguoi"
    return {"cach": cach, "lan": lan, "tap": tap, "cham": cham, "dap_an": DAP_AN[tap], **r}


if __name__ == "__main__":
    cach, n, duoi = sys.argv[1], int(sys.argv[2]), "".join(sys.argv[3:4]); tep = O / f"nhat-ky/module-{cach}{duoi}.jsonl"
    if tep.exists(): sys.exit(f"{tep.name} đã có. Thêm đuôi khác, đừng ghi đè lần đo cũ.")
    with cf.ThreadPoolExecutor(4) as ex: kq = list(ex.map(mot, [(cach, i, t) for i in range(1, n + 1) for t in SU_CO]))
    (O / "nhat-ky").mkdir(exist_ok=True); tep.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kq), encoding="utf-8", newline="\n")
    for r in kq: print(r["tap"], r["lan"], r["cham"], r["trang_thai"], r.get("goc"), "|", r["dap_an"], "| usd", r["usd"], "giây", r["giay"], "token", r["token"], "" if r["cham"] == "dung" else str(r.get("vi") or r.get("giai_thich"))[:260])
