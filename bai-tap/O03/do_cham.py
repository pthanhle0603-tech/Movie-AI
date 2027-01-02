"""So hai bước tổng hợp trên CÙNG các phát hiện đã lưu ở O01: bước cũ (viết một lần, mã soát) và bước mới (viết, chấm, sửa).
python do_cham.py <số lượt lấy>     lấy phát hiện từ O01/nhat-ky/dieu-phoi.jsonl, bỏ các lần không có phát hiện nào"""
import concurrent.futures as cf, json, sys
from pathlib import Path
import tong_hop as T
from goi import goi
D, O = T.D, T.O; sys.stdout.reconfigure(encoding="utf-8")


def tin_cua(r): da = {v["he"] for v in r["vet"] if v["buoc"] == "worker_xong" and not v["loi"]}; co = {p["ma"].split(":")[0] for p in r["phat_hien"]}; return D.tin_tong_hop(r["cau"], r["phat_hien"], sorted(da - co), [h for h in D.HE if h not in da], {})
def cu(cau, ph, tin, ghi):
    them = ""
    for _ in range(1 + D.TRAN_HOI_LAI):
        r = goi("tong-hop", D.HE_TONG, tin + them, D.TONG_HOP, (), "medium"); loi = D.soat_tong_hop(r["nop"], ph); ghi("viet", nop=r["nop"], loi=loi, token=r["token"], giay=r["giay"])
        if not loi: return r["nop"]
        them = f"\n\nBản trước của bạn: {json.dumps(r['nop'], ensure_ascii=False)}\nBị trả lại vì: {'; '.join(loi)}. Sửa đúng chỗ đó."
def mot(v):
    cach, r = v; vet = []; ghi = lambda b, **k: vet.append({"buoc": b, **k}); a = (r["cau"], r["phat_hien"], tin_cua(r)); th = cu(*a, ghi) if cach == "cu" else T.tong_hop(*a, goi, ghi)
    ra = th["goc"] if th and th["ket_luan"] == "ro" else None; du = r["dap_an"] in {p["ma"] for p in r["phat_hien"]}      # gốc thật có nằm trong phát hiện không; không có thì nói không rõ mới đúng
    return {"cach": cach, "tap": r["tap"], "lan": r["lan"], "dap_an": r["dap_an"], "co_goc_trong_phat_hien": du, "ra": ra, "cham": "dung" if ra == (r["dap_an"] if du else None) else "sai" if ra else "chuyen-nguoi", "token": sum(x.get("token", 0) for x in vet), "phat_hien": r["phat_hien"], "cau": r["cau"], "vet": vet}


if __name__ == "__main__":
    ds = [r for r in map(json.loads, (O.parent / "O01/nhat-ky/dieu-phoi.jsonl").read_text(encoding="utf-8").splitlines()) if r.get("phat_hien") and r["lan"] <= int(sys.argv[1])]
    with cf.ThreadPoolExecutor(8) as ex: kq = list(ex.map(mot, [(c, r) for r in ds for c in ("cu", "moi")]))
    (O / "nhat-ky").mkdir(exist_ok=True)
    for c in ("cu", "moi"): k = [r for r in kq if r["cach"] == c]; (O / f"nhat-ky/tong-hop-{c}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in k), encoding="utf-8", newline="\n"); print(c, len(k), {x: sum(r["cham"] == x for r in k) for x in ("dung", "sai", "chuyen-nguoi")}, "token", sum(r["token"] for r in k))
    for r in kq:
        if r["cham"] != "dung" or r["cach"] == "moi" and len(r["vet"]) > 2: print(r["cach"], r["tap"], r["lan"], r["cham"], r["ra"], "|", r["dap_an"], [(v["buoc"], v.get("sua") or (v.get("nop") or {}).get("goc")) for v in r["vet"]])
