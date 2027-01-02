"""Thử xử lý lỗi, thử lại và ngân sách. HTTP là thật, mô hình là đóng thế.  python thu.py"""
import datetime, email.utils, errno, json, socket, sys, tempfile, threading, time, unittest, urllib.error, email.message
from pathlib import Path
import ben as B, dieu_phoi_ben as X
from may_chu import MayChu
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "O01"))
from tao_log import DAP_AN, LOG, SU_CO
D_KHO = Path(__file__).resolve().parent.parent / "O01/he-thong"
def dong(ma): h, n = ma.split(":"); return {"dong": int(n), "nguyen_van": LOG[h][int(n) - 1], "nghia": "x"}
def bc(*ma, nghi=()): return {"thay": "bat-thuong" if ma else "binh-thuong", "phat_hien": [dong(m) for m in ma], "nghi_he_khac": [{"he": h, "hoi": "tìm gì đó"} for h in nghi]}
G7 = DAP_AN["T07"]; H7 = next(f"dung-hinh:{i}" for i, x in enumerate(LOG["dung-hinh"], 1) if "T07 canh C02 khong mo duoc" in x)
PL = {"trieu_chung": "trời đen", "cach_hieu": [{"thu_hong": "trời", "he": "dung-hinh"}], "ly_do_hoi_nguoi": "khong", "doi_chieu": "khong", "duong": "dung-hinh", "ly_do": "x", "hoi_lai": ""}
TH = {"ket_luan": "ro", "goc": G7, "chuoi": [G7, H7], "giai_thich": "x", "can_hoi_nguoi": "", "tra_them": []}
def ra(nop, usd=.002, ly="success", api=None): return {"nop": nop, "ly_do": ly, "token": 10, "giay": 0, "tool": [], "usd": usd, "loi_api": api}
HET_GIO, HONG_500 = ra(None, 0, "het_gio"), ra(None, 0, "success", {"ma": 529, "chu": "Overloaded"})

CHUA_DN = ra(None, 0, "success", {"ma": None, "loai": "no_credential", "chu": "Not logged in · Please run /login"})


class Gia:
    """Mô hình đóng thế cho T07. hong = {(vai, hệ): [kết quả hỏng lần lượt]}; hết thì trả đúng. Worker phải đọc được log vừa tải về."""
    def __init__(s, hong=None, usd=.002, tong=TH): s.hong, s.usd, s.th, s.goi = {k: list(v) for k, v in (hong or {}).items()}, usd, tong, []
    def __call__(s, vai, he, tin, khuon, thu_muc=(), muc="low", goc=None, giay=None, usd=None, model=None):
        h = thu_muc[0] if thu_muc else ""; s.goi.append((vai, h, usd, giay))
        if h: assert (Path(goc) / h / "log.txt").read_text(encoding="utf-8").splitlines() == LOG[h]
        if s.hong.get((vai, h)):
            k = s.hong[(vai, h)][0] if s.hong[(vai, h)][0].get("luon") else s.hong[(vai, h)].pop(0); return k
        return ra({"phan-loai": PL, "tong-hop": s.th}.get(vai) or {"dung-hinh": bc(H7, nghi=("kho-luu",)), "kho-luu": bc(G7)}[h], s.usd)
    def so(s, vai, h=None): return sum(g[0] == vai and h in (None, g[1]) for g in s.goi)


class Nen(unittest.TestCase):
    def setUp(s): s.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.noi = Path(s.t.name); s.ngu = []
    def tearDown(s): s.t.cleanup()
    def chay(s, kb=None, g=None, ma="V1", m=None, cau=SU_CO["T07"], **k):
        g = g or Gia()
        def mot(m): return X.chay(cau, ma, m.url, s.noi, goi=g, ngu=s.ngu.append, **k)
        if m: return mot(m), g, m
        with MayChu(kb) as m: return mot(m), g, m
    def goi_toi(s, m, d): return sum(x["goi"] == d for x in m.nhat_ky)


class PhanLoaiLoi(unittest.TestCase):
    def test_http(s):
        for ma, loai in ((408, B.TAM), (429, B.TAM), (500, B.TAM), (503, B.TAM), (400, B.VINH), (401, B.VINH), (403, B.VINH), (404, B.VINH), (409, B.VINH), (422, B.VINH), (501, B.VINH)): s.assertEqual(B.phan_loai_loi(urllib.error.HTTPError("u", ma, "", email.message.Message(), None)).loai, loai, ma)
    def test_mang(s):
        for e, loai in ((TimeoutError(), B.TAM), (ConnectionResetError(), B.TAM), (urllib.error.URLError(ConnectionRefusedError()), B.TAM), (urllib.error.URLError("unknown url type"), B.VINH), (urllib.error.URLError(socket.gaierror(11002, "x")), B.TAM), (OSError(errno.EHOSTUNREACH, "x"), B.TAM), (OSError(errno.ENOSPC, "x"), B.VINH), (ValueError(), B.VINH), (KeyError("x"), B.VINH)): s.assertEqual(B.phan_loai_loi(e).loai, loai, e)
    def test_retry_after(s):
        gio = email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=60), usegmt=True); s.assertAlmostEqual(B.doc_retry_after(gio), 60, delta=2); s.assertEqual([B.doc_retry_after(x) for x in ("7", "", "linh tinh", "Wed, 21 Oct 2015 07:28:00 GMT")], [7, 0, 0, 0])
    def test_mo_hinh(s):
        for r, loai in ((HET_GIO, B.TAM), (HONG_500, B.TAM), (ra(None), B.TAM), (ra(None, ly="error_max_structured_output_retries"), B.TAM), (ra(None, api={"ma": 404, "chu": "model"}), B.VINH), (ra(None, ly="error_max_budget_usd", api={"ma": None, "chu": "x"}), B.VINH), (ra(None, ly="error_max_turns"), B.VINH), (ra(None, ly="khong_bao_ket_qua"), B.TAM), (CHUA_DN, B.VINH), (ra(None, api={"ma": None, "loai": "la", "chu": "loi gi do"}), B.VINH), (ra(None, api={"ma": None, "loai": None, "chu": "API Error: Connection error."}), B.TAM), (ra(None, api={"ma": 429, "chu": "You've hit your session limit"}), B.VINH)): s.assertEqual(B.loi_mo_hinh(r).loai, loai, r)
        s.assertIsNone(B.loi_mo_hinh(ra({"a": 1}))); s.assertIsNone(B.loi_mo_hinh({**HET_GIO, "nop": {"a": 1}}))      # nộp xong mới hết giờ thì vẫn dùng được


class ThuLai(unittest.TestCase):
    def lam(s, *kq, **k):
        ngu, kq = [], list(kq); ns = B.NganSach(1, k.pop("giay", 100), k.pop("quy", 6), gio=lambda: 0, ngu=ngu.append); goi = []
        def ham():
            goi.append(1); x = kq.pop(0) if len(kq) > 1 else kq[0]
            if isinstance(x, Exception): raise x
            return x
        try: r = B.thu_lai("x", ham, ns, lambda *a, **b: None, **k)
        except Exception as e: r = e
        return r, len(goi), ngu, ns
    T, V = B.Loi(B.TAM, "503"), B.Loi(B.VINH, "403")
    def test_tam_thoi_thi_thu_lai(s): r, n, ngu, _ = s.lam(s.T, s.T, "ok"); s.assertEqual((r, n, len(ngu)), ("ok", 3, 2))
    def test_vinh_vien_thi_thoi(s): r, n, ngu, _ = s.lam(s.V, "ok"); s.assertEqual((r, n, ngu), (s.V, 1, []))
    def test_co_tran(s): r, n, ngu, _ = s.lam(s.T); s.assertEqual((r, n, len(ngu)), (s.T, B.TRAN_THU, B.TRAN_THU - 1))
    def test_cho_lau_dan(s): _, _, a, _ = s.lam(s.T, rd=lambda: 1); _, _, b, _ = s.lam(s.T, rd=lambda: 0); s.assertEqual((a, b), ([.5, 1.0], [.25, .5]))
    def test_nghe_retry_after(s): _, _, ngu, _ = s.lam(B.Loi(B.TAM, "429", 7), "ok"); s.assertEqual(ngu, [7])
    def test_retry_after_dai_hon_gio_con_lai(s): r, n, ngu, ns = s.lam(B.Loi(B.TAM, "429", 600), "ok"); s.assertEqual((type(r), n, ngu, ns.het), (B.HetNganSach, 1, [], ["giờ"]))
    def test_khong_an_toan_thi_khong_lap(s):
        r, n, _, _ = s.lam(s.T, "ok", lap_an_toan=False); s.assertEqual((r, n, r.khong_ro), (s.T, 1, True)); 
        for ma, ro in (("HTTP 403", False), ("đứt kết nối: ConnectionRefusedError", False), ("lỗi lạ: JSONDecodeError", True)): r, _, _, _ = s.lam(B.Loi(B.VINH, ma), "ok", lap_an_toan=False); s.assertEqual(r.khong_ro, ro, ma)
        r, _, _, _ = s.lam(B.Loi(B.TAM, "503")); s.assertFalse(r.khong_ro)
    def test_log_khong_ghi_lan_thu_lai_khong_xay_ra(s):
        for loi, quy in ((B.Loi(B.TAM, "429", 600), 6), (B.Loi(B.TAM, "503"), 0)):
            vet = []; ns = B.NganSach(1, 100, quy, gio=lambda: 0, ngu=lambda g: 0)
            def ham(): raise loi
            s.assertRaises(B.HetNganSach, B.thu_lai, "x", ham, ns, lambda b, **k: vet.append(k["lam"])); s.assertEqual(len(vet), 1); s.assertTrue(vet[0].startswith("dừng"))
    def test_quy_thu_lai_chung(s): r, n, _, ns = s.lam(s.T, quy=1); s.assertEqual((type(r), n, ns.da_thu_lai), (B.HetNganSach, 2, 1))


class Tien(unittest.TestCase):
    def test_nhieu_luong_khong_tieu_lem(s):
        ns = B.NganSach(.10, 100); duoc = []
        def xin():
            try: g = ns.xin(.02, .02); duoc.append(g); time.sleep(.01); ns.tra(g, .02)
            except B.HetNganSach: pass
        ds = [threading.Thread(target=xin) for _ in range(40)]; [t.start() for t in ds]; [t.join() for t in ds]; s.assertEqual(len(duoc), 5)
    def test_de_danh(s): ns = B.NganSach(.02, 100); g = ns.xin(.02, .001, .006); s.assertAlmostEqual(g, .014); s.assertAlmostEqual(ns.xin(.02, .001), .006); ns.tra(g, .014); ns.tra(.006, .006); s.assertRaises(B.HetNganSach, ns.xin, .02, .001)
    def test_cho_phien_khac_tra_phan_thua(s):
        ns = B.NganSach(.02, 100); g = ns.xin(.02, .001); threading.Timer(.1, ns.tra, (g, .004)).start(); s.assertAlmostEqual(ns.xin(.02, .005), .016)
    def test_khong_cho_khi_co_tra_cung_khong_du(s): ns = B.NganSach(.02, 100); ns.xin(.004, .001); ns.tieu = .015; dau = time.time(); s.assertRaises(B.HetNganSach, ns.xin, .02, .01); s.assertLess(time.time() - dau, .2)
    def test_khong_cho_qua_gio(s): t0 = time.time(); ns = B.NganSach(.02, .3); ns.xin(.02, .001); s.assertRaises(B.HetNganSach, ns.xin, .02, .001); s.assertLess(time.time() - t0, 3)
    def test_tra_lai_phan_thua(s): ns = B.NganSach(.02, 100); g = ns.xin(.02, .001); ns.tra(g, .005); s.assertAlmostEqual(ns.xin(1, .001), .015)


class CaSuCo(Nen):
    def test_binh_thuong(s): r, g, m = s.chay(); s.assertEqual((r["trang_thai"], r["goc"], len(m.phieu), r["ngan_sach"]["thu_lai"]), ("xong", G7, 1, 0))
    def test_tool_loi_tam_thoi_van_xong(s):
        r, g, m = s.chay({"/log/dung-hinh": ["503", "429:1"], "/log/kho-luu": ["sai-bam", "cut"]}); s.assertEqual((r["trang_thai"], r["goc"], r["ngan_sach"]["thu_lai"]), ("xong", G7, 4)); s.assertEqual(s.goi_toi(m, "GET /log/dung-hinh"), 3); s.assertIn(1, s.ngu)
    def test_tool_treo(s): dau = time.time(); r, _, _ = s.chay({"/log/dung-hinh": ["treo:6"]}); s.assertEqual(r["trang_thai"], "xong"); s.assertLess(time.time() - dau, 5.8)
    def test_loi_vinh_vien_goi_dung_mot_lan(s):
        r, g, m = s.chay({"/log/kho-luu": ["luon:403"]}); s.assertEqual((r["trang_thai"], s.goi_toi(m, "GET /log/kho-luu"), g.so("worker", "kho-luu"), len(m.phieu)), ("loi-tool", 1, 0, 1))
        s.assertEqual([p["ma"] for p in r["phat_hien"]], [H7]); s.assertIn("403", r["he_chua_tra"]["kho-luu"]); s.assertEqual(r["som_nhat"], H7); s.assertNotIn("goc", r); s.assertEqual(m.phieu[0]["than"]["trang_thai"], "loi-tool")
    def test_hong_mai_khong_nhan_hai_tang(s): r, _, m = s.chay({"/log/dung-hinh": ["luon:503"]}); s.assertEqual((s.goi_toi(m, "GET /log/dung-hinh"), r["trang_thai"]), (B.TRAN_THU, "loi-tool"))
    def test_phien_bi_tat_roi_chay_lai(s): r, g, _ = s.chay(g=Gia({("worker", "dung-hinh"): [HET_GIO, HONG_500]})); s.assertEqual((r["trang_thai"], g.so("worker", "dung-hinh")), ("xong", 3)); s.assertAlmostEqual(r["ngan_sach"]["usd"], .002 * 4 + X.USD["worker"])      # phiên bị tắt không báo giá nên tính đủ phần đã giữ
    def test_phien_chet_tinh_du_tien(s): r, g, _ = s.chay(g=Gia({("worker", "dung-hinh"): [ra(None, 0, "khong_bao_ket_qua")]})); s.assertEqual((r["trang_thai"], g.so("worker", "dung-hinh")), ("xong", 2)); s.assertAlmostEqual(r["ngan_sach"]["usd"], .002 * 4 + X.USD["worker"])
    def test_chua_dang_nhap_goi_mot_lan(s): r, g, m = s.chay(g=Gia({("phan-loai", ""): [CHUA_DN] * 9})); s.assertEqual((len(g.goi), r["trang_thai"], len(m.phieu)), (1, "loi-tool", 1)); s.assertEqual(set(r["he_chua_tra"]), set(LOG)); s.assertIn("đăng nhập", r["he_chua_tra"]["tieng"]); s.assertEqual(r["hoi_nguoi"], "")
    def test_loi_chung_thi_khong_goi_vai_nao_nua(s):
        for i, k in enumerate((CHUA_DN, ra(None, 0, api={"ma": 404, "chu": "model"}))): r, g, _ = s.chay(ma=str(i), g=Gia({("worker", "kho-luu"): [k] * 9})); s.assertEqual((r["trang_thai"], g.so("worker", "kho-luu"), g.so("tong-hop")), ("loi-tool", 1, 0)); s.assertIn(("đăng nhập", "404")[i], r["he_chua_tra"]["kho-luu"])
    def test_con_qua_it_tien_thi_khong_mo_phien(s):
        r, g, _ = s.chay(g=Gia(usd=.0035), usd=.019); s.assertEqual((g.so("worker"), g.so("tong-hop")), (2, 1)); con = .019
        for v, _, u, _ in g.goi: s.assertGreaterEqual(u, X.IT_NHAT.get(v, .001)); con -= .0035
        with MayChu() as m: b = X.Ben(m.url, B.NganSach(.004, 99), s.noi, g); n = len(g.goi); s.assertIsNone(b.goi("giam-khao", "", "", {})["nop"]); s.assertEqual(len(g.goi), n)
    def test_tool_nho_giot_van_bi_cat(s): dau = time.time(); r, _, _ = s.chay({"/log/dung-hinh": ["nho-giot:9"]}); s.assertEqual((r["trang_thai"], r["ngan_sach"]["thu_lai"]), ("xong", 1)); s.assertLess(time.time() - dau, 6.5)
    def test_lay_log_khong_an_vao_gio_de_danh(s):
        t = X.Ben("http://x", B.NganSach(1, X.GIAY_PHIEU + X.DE_DANH_GIAY + .2, gio=lambda: 0), s.noi, Gia()); s.assertEqual(t.goi("worker", "", "", {}, ("tieng",))["nop"], None); s.assertEqual(t.ns.het, ["giờ"])
    def test_khong_du_gio_thi_khong_goi_va_khong_tinh_tien(s): g = Gia(); b = X.Ben("http://x", B.NganSach(1, X.GIAY_PHIEU + 3, gio=lambda: 0), s.noi, g); s.assertIsNone(b.goi("tong-hop", "", "", {})["nop"]); s.assertEqual((g.goi, b.ns.tieu, b.ns.giu, b.ns.het), ([], 0, 0, ["giờ"]))
    def test_phien_cham_tran_tien_la_het_ngan_sach(s): r, g, _ = s.chay(g=Gia({("worker", "kho-luu"): [ra(None, .02, "error_max_budget_usd", {"ma": None, "chu": "x"})] * 3})); s.assertEqual((r["trang_thai"], g.so("worker", "kho-luu")), ("loi-tool", 1)); r, g, _ = s.chay(ma="V9", usd=.02, g=Gia({("worker", "kho-luu"): [ra(None, .01, "error_max_budget_usd", {"ma": None, "chu": "x"})] * 3})); s.assertEqual((r["trang_thai"], g.so("worker", "kho-luu")), ("het-ngan-sach", 1))      # chạm trần của phiên khác với hết tiền của sự cố
    def log_la(s, them):
        import shutil, tempfile
        t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.addCleanup(t.cleanup); kho = Path(t.name, "kho"); shutil.copytree(D_KHO, kho)
        with (kho / "dung-hinh/log.txt").open("ab") as f: f.write(them)
        return kho
    def test_log_khong_doc_duoc_van_ra_trang_thai(s):
        with MayChu(goc=s.log_la(b"\xff\xfe\n")) as m: r, g, _ = s.chay(m=m); s.assertEqual((r["trang_thai"], g.so("worker"), len(m.phieu)), ("loi-tool", 0, 1)); s.assertIn("UTF-8", r["he_chua_tra"]["dung-hinh"])
    def test_loi_chuong_trinh_van_ra_trang_thai_va_phieu(s):
        r, _, m = s.chay(g=Gia(), them={"viet": lambda *a: 1 / 0}); s.assertEqual((r["trang_thai"], len(m.phieu)), ("loi-tool", 1)); s.assertIn("ZeroDivision", r["vi"])
    def test_hong_han_thi_khong_phi_suat(s):
        pl = {**PL, "duong": "nhieu-he", "doi_chieu": "nhieu-trieu-chung"}; kh = {"viec": [{"he": h, "hoi": "x"} for h in ("tieng", "dong-goi", "dung-hinh")]}
        def g(vai, he, tin, khuon, thu_muc=(), *a, **k): dem.append(thu_muc); return ra(pl if vai == "phan-loai" else kh if vai == "chia-viec" else bc(H7, nghi=("kho-luu",)) if thu_muc == ("dung-hinh",) else bc(G7) if thu_muc == ("kho-luu",) else bc() if vai == "worker" else TH)
        dem = []; r, _, m = s.chay({"/log/tieng": ["luon:403"]}, g=g); s.assertEqual((s.goi_toi(m, "GET /log/kho-luu"), set(r["he_chua_tra"])), (1, {"tieng"}))
    def test_gia_thuyet_khong_thay_loi_cua_tool(s):
        tin = []
        class G(Gia):
            def __call__(c, vai, he, t, *a, **k): vai == "tong-hop" and tin.append(t); return super().__call__(vai, he, t, *a, **k)
        s.chay({"/log/kho-luu": ["luon:403"]}, g=G()); s.assertEqual(len(tin), 1); s.assertNotIn("403", tin[0]); s.assertIn("kho-luu", tin[0])
    def test_gia_thuyet_di_qua_buoc_tong_hop_rieng(s):
        ro = {**TH, "goc": H7, "chuoi": [H7]}
        for tra, ra_ in ((ro, H7), ({**ro, "ket_luan": "khong-ro"}, None), (None, None)):
            r, g, _ = s.chay({"/log/kho-luu": ["luon:403"]}, ma=str(ra_) + str(tra is None), them={"viet": lambda cau, ph, tin, goi, ghi: tra}); s.assertEqual((r["tam_ket"] and r["tam_ket"]["goc"], g.so("tong-hop")), (ra_, 0))
    def test_soat_tren_dung_ban_log_da_tai(s):
        import shutil, tempfile
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            kho = Path(t, "kho"); shutil.copytree(D_KHO, kho); p = kho / "dung-hinh/log.txt"; moi = "[23:00:00] WARN T07 canh C02 dong moi"; p.write_text(p.read_text(encoding="utf-8") + moi + "\n", encoding="utf-8", newline="\n"); n = len(LOG["dung-hinh"]) + 1; ma = f"dung-hinh:{n}"
            b = {"thay": "bat-thuong", "phat_hien": [{"dong": n, "nguyen_van": moi, "nghia": "x"}], "nghi_he_khac": []}
            def g(vai, *a, **k): return ra(PL if vai == "phan-loai" else b if vai == "worker" else {**TH, "goc": ma, "chuoi": [ma]})
            with MayChu(goc=kho) as m: r, _, _ = s.chay(m=m, g=g); s.assertEqual((r["trang_thai"], r["goc"]), ("xong", ma))
    def test_tong_hop_hong_han_thi_khong_hoi_lai(s): r, g, _ = s.chay(g=Gia({("tong-hop", ""): [{**ra(None, 0, api={"ma": 400, "chu": "bad"}), "luon": 1}]})); s.assertEqual((r["trang_thai"], g.so("tong-hop"), r["tam_ket"]), ("loi-tool", 1, None))
    def test_het_suat_thi_noi_la_het_suat(s):
        pl = {**PL, "duong": "nhieu-he", "doi_chieu": "nhieu-trieu-chung"}; kh = {"viec": [{"he": h, "hoi": "x"} for h in ("tieng", "dong-goi", "dung-hinh")]}
        def g(vai, he, tin, khuon, thu_muc=(), *a, **k): return ra(pl if vai == "phan-loai" else kh if vai == "chia-viec" else bc(H7, nghi=("kho-luu", "phu-de")) if thu_muc == ("dung-hinh",) else bc() if vai == "worker" else TH)
        r, _, _ = s.chay({"/log/kho-luu": ["luon:403"]}, g=g); s.assertEqual(r["he_chua_tra"]["phu-de"], "hết suất worker")
    def test_429_mot_viec_khong_chan_viec_khac(s):
        for ma, loai in ((429, "rate limit"), (400, "bad")):
            r, g, _ = s.chay(ma=str(ma), g=Gia({("worker", "kho-luu"): [{**ra(None, 0, api={"ma": ma, "chu": loai}), "luon": 1}]}, tong={**TH, "goc": H7, "chuoi": [H7]})); s.assertEqual((r["trang_thai"], g.so("worker", "kho-luu"), r["tam_ket"]["goc"]), ("loi-tool", 3 if ma == 429 else 1, H7))
    def test_tam_ket_sau_khi_xin_tra_them_ma_hong(s):
        hoi = {**TH, "ket_luan": "khong-ro", "goc": "", "chuoi": [], "can_hoi_nguoi": "x", "tra_them": [{"he": "tieng", "hoi": "x"}]}; r, g, _ = s.chay({"/log/tieng": ["luon:403"]}, g=Gia(tong=hoi)); s.assertEqual((r["trang_thai"], g.so("tong-hop"), r["tam_ket"]), ("loi-tool", 2, None))
    def test_sap_giua_chung_khong_duoc_cap_tien_moi(s):
        class Sap(Gia):
            def __call__(c, vai, *a, **k):
                if vai == "tong-hop": raise KeyboardInterrupt
                return super().__call__(vai, *a, **k)
        with MayChu({"/log/dung-hinh": ["503"]}) as m:
            s.assertRaises(KeyboardInterrupt, s.chay, m=m, g=Sap()); tieu = json.loads(next(s.noi.glob("*.chi")).read_text(encoding="utf-8")); s.assertAlmostEqual(tieu["usd"], .002 * 3 + X.USD["tong-hop"]); s.assertEqual(tieu["thu_lai"], 1)
            r, _, _ = s.chay(m=m); s.assertAlmostEqual(r["ngan_sach"]["usd"], tieu["usd"] + .002 * 4); s.assertEqual((r["ngan_sach"]["thu_lai"], list(s.noi.glob("*.chi"))), (1, []))
    def test_bi_giet_giua_phien_thi_tinh_ca_phan_dang_giu(s): d = []; ns = B.NganSach(1, 9); ns.luu = d.append; ns.xin(.02, .001); s.assertAlmostEqual(d[-1]["usd"], .02); s.assertTrue(d[-1]["dang_giu"]); ns.xin_thu_lai(); s.assertEqual(d[-1]["thu_lai"], 1)
    def test_gio_cua_lan_truoc_cung_tinh(s):
        ns = B.NganSach(1, 100, gio=lambda: 0); d = {"usd": .5, "giay": 70, "thu_lai": 2, "luc": time.time() - 20, "dang_giu": False}; ns.nap(d); s.assertEqual((ns.con_giay(), ns.tieu, ns.da_thu_lai), (30, .5, 2))
        for luc, con in ((20, 10), (9999, -90)): ns = B.NganSach(1, 100, gio=lambda: 0); ns.nap({**d, "luc": time.time() - luc, "dang_giu": True}); s.assertAlmostEqual(ns.con_giay(), con, delta=1)      # sập giữa phiên: giờ của phiên đó cũng tính, tối đa một phiên
    def test_mo_hinh_sai_ten(s):
        sai = {**ra(None, 0, api={"ma": 404, "chu": "model"}), "luon": 1}; r, g, m = s.chay(g=Gia({("worker", "dung-hinh"): [sai]})); s.assertEqual((len(g.goi), r["trang_thai"], len(m.phieu)), (2, "loi-tool", 1))      # phân loại, một worker, rồi thôi hẳn
    def test_het_tien_giu_phan_da_co(s):
        r, g, m = s.chay(g=Gia(usd=.008), usd=.025); s.assertEqual((r["trang_thai"], g.so("worker", "kho-luu"), len(m.phieu)), ("het-ngan-sach", 0, 1)); s.assertEqual([p["ma"] for p in r["phat_hien"]], [H7]); s.assertIn("tiền", r["vi"]); s.assertIn("kho-luu", r["he_chua_tra"])
        s.assertEqual(g.so("tong-hop"), 1); s.assertIsNone(r["tam_ket"])      # bản tổng hợp dùng dòng ngoài phần đã có thì bỏ
    def test_tam_ket_bang_phan_de_danh(s):
        g = Gia(usd=.008, tong={**TH, "goc": H7, "chuoi": [H7]}); r, _, m = s.chay(g=g, usd=.025); s.assertEqual((r["trang_thai"], r["tam_ket"]["goc"], m.phieu[0]["than"]["tam_ket"]["goc"]), ("het-ngan-sach", H7, H7)); s.assertNotIn("goc", r); s.assertLessEqual(g.goi[-1][2], X.USD["tong-hop"])
    def test_loi_tool_cung_tam_ket(s): r, g, _ = s.chay({"/log/kho-luu": ["luon:403"]}, g=Gia(tong={**TH, "goc": H7, "chuoi": [H7]})); s.assertEqual((r["trang_thai"], r["tam_ket"]["goc"]), ("loi-tool", H7))
    def test_khong_co_phat_hien_thi_khong_tam_ket(s): r, g, _ = s.chay({"/log/dung-hinh": ["luon:403"]}); s.assertEqual((r["tam_ket"], g.so("tong-hop")), (None, 0))
    def test_khong_du_tien_tu_dau(s): r, g, m = s.chay(usd=.0005); s.assertEqual((r["trang_thai"], g.goi, len(m.phieu)), ("het-ngan-sach", [], 1))
    def test_moi_phien_khong_duoc_phep_qua_phan_con_lai(s): _, g, _ = s.chay(usd=.02); con = .02; [s.assertLessEqual(u, con + 1e-9) or (con := con - .002) for _, _, u, _ in g.goi]
    def test_het_gio(s):
        dong_ho = [0.0]
        class Cham(Gia):
            def __call__(c, vai, *a, **k): s.assertLessEqual(k["giay"], 60 - dong_ho[0]); dong_ho[0] += 14; return super().__call__(vai, *a, **k)
        r, g, m = s.chay(g=Cham(), giay=60, gio=lambda: dong_ho[0]); s.assertEqual((r["trang_thai"], len(m.phieu)), ("het-ngan-sach", 1)); s.assertIn("giờ", r["vi"]); s.assertTrue(r["phat_hien"]); s.assertAlmostEqual(r["ngan_sach"]["usd"], .002 * len(g.goi))      # bị từ chối trước khi gọi thì không tính tiền
    def test_cau_mo_ho(s): g = Gia(); g_ = lambda vai, *a, **k: ra({**PL, "duong": "hoi-nguoi", "ly_do_hoi_nguoi": "thieu-trieu-chung", "hoi_lai": "Hỏng gì?"}); r, _, m = s.chay(g=g_); s.assertEqual((r["trang_thai"], r["hoi_nguoi"]), ("can-nguoi", "Hỏng gì?"))


class Phieu(Nen):
    def test_mat_phan_hoi_sau_khi_da_ghi(s): r, _, m = s.chay({"/phieu": ["mat-loi", "mat-loi"]}); s.assertEqual((s.goi_toi(m, "POST /phieu"), len(m.phieu), r["phieu"]), (3, 1, 1))
    def test_may_chu_phieu_chet_roi_song_lai(s):
        with MayChu({"/phieu": ["503", "503", "503"]}) as m:
            r, g, _ = s.chay(m=m); s.assertEqual((r["phieu"], len(m.phieu)), (None, 0)); n = len(g.goi); r2, _, _ = s.chay(m=m, g=g); s.assertEqual((r2["phieu"], len(m.phieu), len(g.goi), r2["goc"]), (1, 1, n, r["goc"])); s.assertEqual(r2["ngan_sach"]["usd"], r["ngan_sach"]["usd"]); r3, _, _ = s.chay(m=m, g=g); s.assertEqual((r3["phieu"], len(m.phieu), s.goi_toi(m, "POST /phieu")), (1, 1, 4))
    def test_chet_sau_khi_gui_truoc_khi_ghi_so(s):
        with MayChu() as m:
            r, g, _ = s.chay(m=m); import json; p = Path(r["tep"]); k = json.loads(p.read_text(encoding="utf-8")); k.pop("so_phieu"); p.write_text(json.dumps(k), encoding="utf-8"); r2, _, _ = s.chay(m=m, g=g); s.assertEqual((r2["phieu"], len(m.phieu)), (1, 1))
    def test_het_quy_thu_lai_van_gui_duoc_phieu(s): r, _, m = s.chay({"/log/dung-hinh": ["503", "503"], "/phieu": ["503", "mat-loi"]}, thu_lai=2); s.assertEqual((r["trang_thai"], r["phieu"], len(m.phieu), r["ngan_sach"]["thu_lai"]), ("xong", 1, 1, 2))
    def test_tra_loi_khong_doc_duoc(s): r, _, m = s.chay({"/phieu": ["200"]}); s.assertEqual((r["phieu"], r["phieu_cho_gui"], len(m.phieu)), (1, False, 1))
    def test_phieu_cho_gui_roi_gui_lai(s):
        with MayChu({"/phieu": ["503"] * 3}) as m: r, _, _ = s.chay(m=m); s.assertEqual((r["phieu"], r["phieu_cho_gui"]), (None, True)); s.assertEqual(X.gui_lai(m.url, s.noi), {"V1": 1}); s.assertEqual((len(m.phieu), X.gui_lai(m.url, s.noi)), (1, {}))
    def test_hai_su_co_hai_phieu(s):
        with MayChu() as m: s.chay(m=m); s.chay(m=m, ma="V2"); s.assertEqual(len(m.phieu), 2)
    def test_cung_khoa_khac_noi_dung(s):
        with MayChu() as m: m.tao("k", {"a": 1}); s.assertEqual(m.tao("k", {"a": 2})[0], 409); s.assertEqual(len(m.phieu), 1)
    def test_doi_chung_khong_khoa_thi_lap(s):
        with MayChu({"/phieu": ["mat-loi"]}) as m: B.thu_lai("x", lambda: B.http_goi(f"{m.url}/phieu", {"a": 1}), B.NganSach(1, 9, ngu=lambda g: 0), lambda *a, **k: 0); s.assertEqual(len(m.phieu), 2)


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); unittest.main()
