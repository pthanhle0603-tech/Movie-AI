"""Điều phối viên của O01, chạy trên tool có thể hỏng và ngân sách có hạn. Luôn kết thúc bằng một kết quả kèm trạng thái và không quá một phiếu. Máy chủ phiếu hỏng hẳn thì phieu_cho_gui=True và phiếu nằm trên đĩa chờ gui_lai().

  trang_thai: xong            có kết luận
              can-nguoi       chạy đủ mà không kết luận được, hoặc câu hỏi chưa rõ
              loi-tool        tool hoặc mô hình hỏng không cứu được
              het-ngan-sach   dừng vì hết tiền, hết giờ hoặc hết lượt thử lại
Ba trạng thái sau vẫn trả phần tốt nhất đã có: phát hiện đã kiểm, hệ nào đã tra, hệ nào chưa và vì sao."""
import hashlib, json, sys, tempfile, threading, time
from pathlib import Path
O = Path(__file__).resolve().parent
for x in ("A01", "O01"): sys.path.insert(0, str(O.parent / x))
import dieu_phoi as D
from goi import goi as goi_that
from ben import HetNganSach, Loi, NganSach, TAM, VINH, http_goi, loi_mo_hinh, thu_lai
USD = {"phan-loai": .004, "chia-viec": .004, "worker": .02, "tong-hop": .006, "giam-khao": .006}      # trần tiền mỗi phiên theo vai
IT_NHAT = {"worker": .005, "tong-hop": .0035, "giam-khao": .005}      # còn ít hơn mức này thì không mở phiên. Claude Code chỉ xét trần tiền SAU mỗi lượt, nên phiên được cho quá ít vẫn tiêu hết một lượt, lẹm cả trần của sự cố
GIAY_PHIEN, GIAY_IT_NHAT = 120, 5
DE_DANH_USD = USD["tong-hop"]; DE_DANH_GIAY = 25.0; GIAY_PHIEU = 10.0                # worker không được tiêu vào phần của bước tổng hợp, không ai được tiêu vào giờ gửi phiếu


class Ben:
    """Đứng giữa dieu_phoi.py và thế giới bên ngoài. dieu_phoi.py không đổi dòng nào: nó gọi mô hình qua goi() như thường."""
    def __init__(s, url, ns, phong, goi=goi_that, model=None): s.url, s.ns, s.phong, s.goi_mo_hinh, s.model = url, ns, Path(phong), goi, model; s.hong, s.vet, s.dau, s.khoa, s.khoa_log = {}, [], ns.gio(), threading.Lock(), {h: threading.Lock() for h in D.HE}
    def ghi(s, buoc, **k):
        with s.khoa: s.vet.append({"luc": round(s.ns.gio() - s.dau, 1), "buoc": buoc, **k})
    def lay_log(s, he, de_giay=GIAY_PHIEU):
        with s.khoa_log[he]:
            p = s.phong / he / "log.txt"
            if p.is_file(): return
            def mot():
                b = http_goi(f"{s.url}/log/{he}", giay=min(4.0, s.ns.can_giay(.5, de_giay)))
                try: b.decode("utf-8"); return b
                except UnicodeDecodeError: raise Loi(VINH, "log không phải UTF-8")
            b = thu_lai(f"lấy log {he}", mot, s.ns, s.ghi, de_giay); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
    def phien(s, vai, *a, **k):
        la_worker = vai in ("worker", "chia-viec"); de_usd = DE_DANH_USD if la_worker else 0; de_giay = GIAY_PHIEU + (DE_DANH_GIAY if la_worker else 0); tong = {"token": 0, "giay": 0}
        def mot():
            giu = s.ns.xin(USD[vai], IT_NHAT.get(vai, .001), de_usd); that = giu; da_goi = False      # không biết tốn bao nhiêu thì tính đủ phần đã giữ
            try:
                giay = min(GIAY_PHIEN, s.ns.can_giay(GIAY_IT_NHAT, de_giay)); da_goi = True      # tính giờ sau khi đã chờ tới lượt tiền
                r = s.goi_mo_hinh(vai, *a, **k, goc=s.phong, giay=giay, usd=giu, model=s.model)
                if r["ly_do"] not in ("het_gio", "khong_bao_ket_qua"): that = r["usd"]
                tong["token"] += r["token"]; tong["giay"] += r["giay"]
            finally:
                s.ns.tra(giu, that if da_goi else 0)
                if da_goi: s.ghi("phien", vai=vai, he=list(a[3]) if len(a) > 3 else [], usd=round(that, 5), duoc_phep=round(giu, 5))
            if r["nop"] is None and r["ly_do"] == "error_max_budget_usd" and giu < USD[vai]: s.ns._het("tiền")
            if l := loi_mo_hinh(r): raise l
            return r
        return {**thu_lai(f"phiên {vai}" + (f" {a[3][0]}" if len(a) > 3 and a[3] else ""), mot, s.ns, s.ghi, de_giay), **tong}
    def goi(s, vai, he, tin, khuon, thu_muc=(), muc="low"):
        """Hỏng hẳn thì nhớ lại, lần sau từ chối ngay: dieu_phoi.py cũng chạy lại worker hỏng, hai tầng cùng thử lại thì số lần nhân lên."""
        viec = (vai, tuple(thu_muc))
        try:
            if (cu := s.hong.get("mo-hinh") or s.hong.get(viec)): raise Loi(VINH, f"không gọi lại: {cu}")
            for h in thu_muc: s.lay_log(h, GIAY_PHIEU + DE_DANH_GIAY)      # chỉ worker mới đọc log
            return s.phien(vai, he, tin, khuon, tuple(thu_muc), muc)
        except (Loi, HetNganSach) as e:
            if not str(e).startswith("không gọi lại"):
                s.hong["mo-hinh" if getattr(e, "chung", False) else viec] = str(e); s.ghi("bo", viec=" ".join((vai, *thu_muc)), vi=str(e))
            return {"nop": None, "ly_do": str(e), "token": 0, "giay": 0, "tool": [], "thoi": True}


def ghi_tep(p, k): p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(".tam"); t.write_text(json.dumps(k, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); t.replace(p)


def doc_so(b):
    """Máy chủ nhận rồi mà trả lời không đọc được thì cũng là mất phản hồi: gửi lại với cùng khóa."""
    try: return int(json.loads(b)["so"])
    except (ValueError, KeyError, TypeError): raise Loi(TAM, "máy chủ phiếu trả lời không đọc được")


def gui_phieu(url, tep, ns, ghi):
    """Việc duy nhất có tác dụng phụ. Nội dung được lưu ra đĩa trước khi gửi, khóa chống lặp là mã việc: mất phản hồi, tắt máy giữa chừng rồi gửi lại vẫn chỉ có một phiếu."""
    k = json.loads(tep.read_text(encoding="utf-8"))
    if k.get("so_phieu"): return k["so_phieu"]
    khoa = hashlib.sha256(k["ma_viec"].encode()).hexdigest()
    try: so = thu_lai("gửi phiếu", lambda: doc_so(http_goi(f"{url}/phieu", k["than"], {"Idempotency-Key": khoa}, min(4.0, ns.can_giay(.5)))), ns, ghi, quy_chung=False)
    except (Loi, HetNganSach) as e: ghi("phieu_cho_gui", vi=str(e)); return None      # tệp còn đó: gọi chay() lại với cùng mã việc, hoặc gui_lai()
    ghi_tep(tep, {**k, "so_phieu": so}); ghi("phieu", so=so); return so



def gui_lai(url, noi_luu, giay=60.0):
    """Gửi mọi phiếu còn nằm lại sau khi máy chủ phiếu sống lại. -> {mã việc: số phiếu, hoặc None nếu vẫn chưa gửi được}"""
    ra = {}
    for tep in sorted(Path(noi_luu).glob("*.json")):
        k = json.loads(tep.read_text(encoding="utf-8"))
        if not k.get("so_phieu"): ra[k["ma_viec"]] = gui_phieu(url, tep, NganSach(0, giay), lambda *a, **b: None)
    return ra


def chay(cau, ma_viec, url, noi_luu, usd=.10, giay=300.0, goi=goi_that, model=None, them=None, **ns_them):
    """them: tham số đưa thẳng cho dieu_phoi.xu_ly, ví dụ bước tổng hợp có chấm của O03."""
    tep = Path(noi_luu) / f"{hashlib.sha256(ma_viec.encode()).hexdigest()[:16]}.json"; ns = NganSach(usd, giay, **ns_them); so_chi = tep.with_suffix(".chi")
    if so_chi.is_file() and not tep.is_file(): ns.nap(json.loads(so_chi.read_text(encoding="utf-8")))      # lần trước sập giữa chừng: tiêu tiếp phần còn lại, không được cấp mới
    ns.luu = lambda d: ghi_tep(so_chi, d)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        b = Ben(url, ns, t, goi, model)
        if tep.is_file(): cu = json.loads(tep.read_text(encoding="utf-8")); b.ghi("chay_tiep", ma_viec=ma_viec); so = gui_phieu(url, tep, ns, b.ghi); return {**cu["than"], "phieu": so, "phieu_cho_gui": so is None, "tep": str(tep), "ngan_sach": cu["ngan_sach"], "vet": b.vet}
        try: r = D.xu_ly(cau, goi=b.goi, kho=t, **(them or {}))
        except Exception as e: b.hong["chuong-trinh"] = f"lỗi chương trình: {type(e).__name__}"; b.ghi("bo", viec="điều phối", vi=str(e)[:200]); r = {"cau": cau, "ket": "hoi-nguoi", "vet": []}      # lỗi không lường trước cũng phải ra trạng thái và phiếu
        than = ket_qua(r, b)
        if than["trang_thai"] in ("het-ngan-sach", "loi-tool"): than["tam_ket"] = tam_ket(r, b, than, (them or {}).get("viet"))
        chi = {"usd": round(ns.tieu, 5), "tran_usd": usd, "giay": round(ns.gio() - ns.dau, 1), "tran_giay": giay, "thu_lai": ns.da_thu_lai}
        ghi_tep(tep, {"ma_viec": ma_viec, "than": than, "ngan_sach": chi}); ns.luu = lambda d: None; so_chi.unlink(missing_ok=True); so = gui_phieu(url, tep, ns, b.ghi)
    return {**than, "phieu": so, "phieu_cho_gui": so is None, "tep": str(tep), "ngan_sach": {**chi, "giay": round(ns.gio() - ns.dau, 1)}, "vet": b.vet, "vet_dieu_phoi": r["vet"]}


def tam_ket(r, b, than, viet=None):
    """Dừng giữa chừng mà đã có phát hiện thì dùng phần ngân sách để dành để tổng hợp đúng phần đó. Đây là giả thuyết, không phải kết luận: còn hệ chưa tra.
    viet: có bước tổng hợp riêng (O03) thì giả thuyết cũng phải qua bước đó; không chấm được thì không có giả thuyết."""
    ph = r.get("phat_hien") or []
    if not ph: return None
    co = {p["ma"].split(":")[0] for p in ph}; tin = D.tin_tong_hop(r["cau"], ph, [h for h in than["he_da_tra"] if h not in co], [h for h in D.HE if h not in than["he_da_tra"]], {})      # không kể vì sao chưa tra: "HTTP 403" là chuyện của tool, mô hình từng tưởng đó là nguyên nhân sự cố
    n = viet(r["cau"], ph, tin, b.goi, b.ghi) if viet else b.goi("tong-hop", D.HE_TONG, tin, D.TONG_HOP, (), "medium")["nop"]
    return {"goc": n["goc"], "chuoi": n["chuoi"], "giai_thich": n["giai_thich"]} if n and n["ket_luan"] == "ro" and not D.soat_tong_hop(n, ph) else None


def ket_qua(r, b):
    """Gói kết quả: có kết luận thì trả kết luận, không thì trả phần tốt nhất, nói rõ vì sao dừng."""
    da = {v["he"] for v in r["vet"] if v["buoc"] == "worker_xong" and not v["loi"]}; ph = r.get("phat_hien") or []
    chua = {h: next((vi for (vai, t), vi in ((k, v) for k, v in b.hong.items() if isinstance(k, tuple)) if h in t), b.hong.get("mo-hinh") or ("hết suất worker" if sum(v["buoc"] == "mo_worker" for v in r["vet"]) >= D.TRAN_WORKER else "chưa tới lượt")) for h in {*r.get("worker_hong", ()), *r.get("chua_tra", ())}}
    chung = {"cau": r["cau"], "phat_hien": [{"ma": p["ma"], "chu": p["chu"]} for p in sorted(ph, key=lambda p: p["gio"])], "he_da_tra": sorted(da), "he_chua_tra": chua}
    if r["ket"] == "ket-luan": return {"trang_thai": "xong", "goc": r["goc"], "chuoi": r["chuoi"], "giai_thich": r["giai_thich"], **({"y": r["y"]} if "y" in r else {}), **chung}
    tt = "het-ngan-sach" if b.ns.het else "loi-tool" if b.hong else "can-nguoi"; vi = ", ".join(dict.fromkeys(f"hết {x}" for x in b.ns.het)) or "; ".join(dict.fromkeys(b.hong.values())) or r.get("vi") or ""
    if tt != "can-nguoi" and not any(v["buoc"] == "mo_worker" for v in r["vet"]): chung["he_chua_tra"] = {h: f"dừng trước khi chọn được hệ: {vi}" for h in D.HE}
    return {"trang_thai": tt, "vi": vi, "som_nhat": chung["phat_hien"][0]["ma"] if chung["phat_hien"] else None, "hoi_nguoi": (r.get("hoi") or "") if tt == "can-nguoi" else "", **chung}      # som_nhat chỉ là dòng sớm nhất đã thấy


if __name__ == "__main__":
    from may_chu import MayChu
    sys.stdout.reconfigure(encoding="utf-8")
    with MayChu() as m: print(json.dumps(chay(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1], m.url, O / "viec"), ensure_ascii=False, indent=1))
