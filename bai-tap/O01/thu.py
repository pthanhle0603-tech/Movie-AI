"""Thử các chốt của bài, dùng worker và mô hình đóng thế, không gọi mô hình thật.  python thu.py"""
import json, re, sys, threading, time, unicodedata, unittest
import dieu_phoi as D, phan_loai as P
from tao_log import DAP_AN, LOG, SU_CO
def dong(ma): h, n = ma.split(":"); return {"dong": int(n), "nguyen_van": LOG[h][int(n) - 1], "nghia": "x"}
def bc(*ma, nghi=()): return {"thay": "bat-thuong" if ma else "binh-thuong", "phat_hien": [dong(m) for m in ma], "nghi_he_khac": [{"he": h, "hoi": "tìm gì đó"} for h in nghi]}
def kh(*he): return {"viec": [{"he": h, "hoi": "tìm gì đó"} for h in he], "ly_do": "x"}
def th(*ma): return {"ket_luan": "ro", "goc": ma[0], "chuoi": list(ma), "giai_thich": "x", "can_hoi_nguoi": "", "tra_them": []}
KR = {"ket_luan": "khong-ro", "goc": "", "chuoi": [], "giai_thich": "chưa nối được", "can_hoi_nguoi": "xem máy thật", "tra_them": []}
def pl(duong): return {"duong": duong, "vi_sao_hoi_nguoi": None, "hoi_lai": "", "mo_hinh": {}, "token": 0, "giay": 0}
G8, H8 = DAP_AN["T08"], next(f"dong-goi:{i}" for i, x in enumerate(LOG["dong-goi"], 1) if "T08 cat tieng" in x)


class Gia:
    """Đóng thế: mỗi vai một hàng câu trả lời; worker trả theo hệ. Ghi lại mọi lần gọi và số worker chạy cùng lúc."""
    def __init__(s, chia=(), worker=None, tong=(), cham=0): s.hang = {"chia-viec": list(chia), "tong-hop": list(tong)}; s.w = {k: list(v) for k, v in (worker or {}).items()}; s.goi, s.dang, s.dinh, s.cham, s.khoa = [], 0, 0, cham, threading.Lock()
    def __call__(s, vai, he, tin, khuon, thu_muc=(), muc="low"):
        with s.khoa: s.goi.append((vai, tuple(thu_muc), tin)); s.dang += vai == "worker"; s.dinh = max(s.dinh, s.dang)
        try:
            if s.cham and vai == "worker": time.sleep(s.cham)
            hang = s.w.get(thu_muc[0], [bc()]) if vai == "worker" else s.hang[vai]
            with s.khoa: nop = hang.pop(0) if len(hang) > 1 else hang[0]
            if isinstance(nop, Exception): raise nop
            return {"nop": nop, "ly_do": "x", "token": 10, "giay": 0, "tool": []}
        finally:
            with s.khoa: s.dang -= vai == "worker"
    def so(s, vai): return sum(g[0] == vai for g in s.goi)


class PhanLoai(unittest.TestCase):
    K = {"trieu_chung": "mất tiếng", "cach_hieu": [{"thu_hong": "giọng", "he": "tieng"}], "ly_do_hoi_nguoi": "khong", "doi_chieu": "khong", "duong": "tieng", "ly_do": "x", "hoi_lai": ""}
    def chot(s, cau="T04 mất tiếng, vì sao?", **k): return P.chot(cau, {**s.K, **k})
    def test_ro_thi_di_thang(s): s.assertEqual(s.chot()[0], "tieng")
    def test_khong_co_tap(s): s.assertEqual(s.chot("Bị mất tiếng, vì sao?")[0], P.NGUOI)
    def test_tap_khong_ton_tai(s): d, _, hoi = s.chot("T31 mất tiếng"); s.assertEqual(d, P.NGUOI); s.assertIn("T31", hoi)
    def test_thu_trong_tuan(s): d, _, hoi = s.chot("hôm t2 xem phim thấy mất tiếng đoạn giữa"); s.assertEqual(d, P.NGUOI); s.assertIn("thứ trong tuần", hoi); s.assertEqual(s.chot("T05 mất tiếng, t6 phải gửi khách")[0], "tieng")
    def test_hai_tap_noi_nhau(s): s.assertEqual(s.chot("T05 và 06 đều mất tiếng")[0], P.NGUOI)
    def test_hai_tap(s): s.assertEqual(s.chot("T05 hay T06 mất tiếng")[0], P.NGUOI)
    def test_mo_hinh_tu_nhan_khong_chac(s): d, vi, hoi = s.chot(ly_do_hoi_nguoi="khong-chac"); s.assertEqual((d, vi), (P.NGUOI, "khong-chac")); s.assertTrue(hoi)
    def test_chon_nguoi_ma_khong_ghi_ly_do(s): d, vi, hoi = s.chot(duong=P.NGUOI); s.assertEqual(d, P.NGUOI); s.assertTrue(vi and hoi)
    def test_khong_trieu_chung(s): s.assertEqual(s.chot(trieu_chung=" ")[0], P.NGUOI)
    def test_hai_thu_lech_nhau(s): s.assertEqual(s.chot(doi_chieu="hai-thu-lech-nhau")[0], P.NHIEU)
    HAI = [{"thu_hong": "giọng", "he": "tieng"}, {"thu_hong": "lúc ghép", "he": "dong-goi"}]
    def test_nhieu_cach_hieu_ma_van_chon_mot_he(s): d, vi, hoi = s.chot(cach_hieu=s.HAI); s.assertEqual((d, vi), (P.NGUOI, "nhieu-cach-hieu")); s.assertIn("lúc ghép", hoi)
    def test_ke_nhieu_thu_hong_thi_khong_phai_mo_ho(s): s.assertEqual(s.chot(cach_hieu=s.HAI, duong=P.NHIEU)[0], P.NGUOI); s.assertEqual(s.chot(duong=P.NHIEU)[0], P.NGUOI); s.assertEqual(s.chot(cach_hieu=s.HAI, doi_chieu="nhieu-trieu-chung")[0], P.NHIEU)
    def test_hai_thu_cung_mot_he(s): s.assertEqual(s.chot(cach_hieu=[s.HAI[0], {"thu_hong": "nhạc", "he": "tieng"}])[0], "tieng")
    def test_mo_hinh_hong(s): d, _, hoi = P.chot("T04 mất tiếng", None); s.assertEqual(d, P.NGUOI); s.assertTrue(hoi)
    def test_doc_ma_tap(s):
        for cau, ra in (("t04 mất tiếng", {"T04"}), ("t9 mất tiếng", {"T09"}), ("tập 5 và 6 đều tối", {"T05", "T06"}), ("T05 và 06 tối", {"T05", "T06"}), ("T05/06/07 tối", {"T05", "T06", "T07"}), ("T05, 12 giây đầu tối", {"T05"}), ("T05 - 2 cảnh tối", {"T05"}), (unicodedata.normalize("NFD", "tập 7 tối"), {"T07"}), ("T05 tối, t6 gửi khách", {"T05"}), ("hôm t2 xem thấy tối", set()), ("tập 7 tối", {"T07"}), ("tap t07 toi", {"T07"}), ("T10, T010", {"T10"}), ("mất 12 giây, mp4", set()), ("ART05", set()), ("T05mp4", set())): s.assertEqual(P.tap_trong(cau), ra, cau)


class Tran(unittest.TestCase):
    def test_ke_hoach_qua_dong_khong_mo_worker_nao(s):
        g = Gia(chia=[kh(*P.HE, *P.HE)]); r = D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual((r["ket"], g.so("worker"), g.so("chia-viec")), ("hoi-nguoi", 0, 2))
    def test_bon_he_cung_qua_luot_dau(s): g = Gia(chia=[kh("tieng", "phu-de", "dung-hinh", "dong-goi")]); D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual(g.so("worker"), 0)
    def test_tra_lai_roi_sua_duoc(s):
        g = Gia(chia=[kh(*P.HE), kh("dung-hinh", "dong-goi")], worker={"dung-hinh": [bc(G8)], "dong-goi": [bc(H8)]}, tong=[th(G8, H8)]); r = D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual((r["ket"], r["goc"], r["worker"]), ("ket-luan", G8, 2))
        s.assertIn("xin 5 worker", [t for v, _, t in g.goi if v == "chia-viec"][1])
    def test_hai_tap_viet_du_kieu(s):
        for c in ("T05 và 06 đoạn đầu đều mất tiếng", "T05 và 06 bản youtube đều mờ", "T05 và 06 cảnh đầu đều đen", "tập 5 đến 8 mất tiếng", "T5 và T06 đều mất tiếng", "T06 và T5 mất tiếng", "t5 và 06 mất tiếng"): s.assertEqual(len(P.tap_trong(c)), 2, c)
        for c in ("T06 xuất hôm T5 bị mờ", "T06 hôm t5 mất tiếng", "T06 mờ từ t5 đến 7 chưa ai sửa", "T05 và 2 cảnh cuối đen", "T05, 3 câu cuối mất tiếng", "T05 - 12 giây cuối rè", "T07 trễ tới 3 giây"): s.assertEqual(len(P.tap_trong(c)), 1, c)
    def test_loi_nghi_cua_bao_cao_bi_tra_van_giu(s):
        sai = {**bc(), "thay": "bat-thuong", "nghi_he_khac": [{"he": "kho-luu", "hoi": "có xóa gì không"}]}
        g = Gia(worker={"dong-goi": [sai, bc()]}, tong=[{"ket_luan": "khong-ro", "goc": "", "chuoi": [], "giai_thich": "", "can_hoi_nguoi": "x", "tra_them": []}]); D.xu_ly(SU_CO["T07"], g, pl("dong-goi")); s.assertEqual([x[1] for x in g.goi if x[0] == "worker"], [("dong-goi",), ("dong-goi",), ("kho-luu",)])
    def test_khoa_khi_dem(s):
        class Cham(list):
            def __len__(c): n = super().__len__(); time.sleep(.005); return n      # ép các luồng chen nhau giữa lúc đếm và lúc thêm
        g = Gia(); d = D.Doi(g, lambda *a, **k: None); d.da_mo = Cham()
        def xin():
            try: d.mo("tieng", "c", "h", 1)
            except D.QuaTran: pass
        ds = [threading.Thread(target=xin) for _ in range(12)]; [t.start() for t in ds]; [t.join() for t in ds]; s.assertEqual(g.so("worker"), D.TRAN_WORKER)
    def test_cua_dem_truoc_khi_mo(s):
        g = Gia(cham=.02); d = D.Doi(g, lambda *a, **k: None); hong = []
        def xin():
            try: d.mo("tieng", "c", "h", 1)
            except D.QuaTran: hong.append(1)
        ds = [threading.Thread(target=xin) for _ in range(30)]; [t.start() for t in ds]; [t.join() for t in ds]
        s.assertEqual((g.so("worker"), len(hong)), (D.TRAN_WORKER, 30 - D.TRAN_WORKER)); s.assertLessEqual(g.dinh, D.TRAN_SONG_SONG); s.assertGreater(g.dinh, 1)
    def test_hong_het_cung_khong_vuot(s):
        g = Gia(chia=[kh("tieng", "phu-de", "dong-goi")], worker={h: [None] for h in P.HE}); r = D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual((g.so("worker"), r["ket"]), (D.TRAN_WORKER, "hoi-nguoi")); s.assertEqual(len(r["worker_hong"]), 3)
    def test_luot_hai_het_suat_thi_noi_ra(s):
        g = Gia(chia=[kh("tieng", "phu-de", "dong-goi")], worker={"dong-goi": [bc(H8, nghi=("dung-hinh", "kho-luu"))], "dung-hinh": [bc(G8)]}, tong=[th(G8, H8)]); r = D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU))
        s.assertEqual((g.so("worker"), r["chua_tra"], r["goc"]), (D.TRAN_WORKER, ["kho-luu"], G8))
    def test_luot_ba_khong_co(s): g = Gia(worker={"dong-goi": [bc(H8, nghi=("dung-hinh",))], "dung-hinh": [bc(G8, nghi=("kho-luu",))]}, tong=[th(G8, H8)]); r = D.xu_ly(SU_CO["T08"], g, pl("dong-goi")); s.assertEqual((g.so("worker"), r["chua_tra"]), (2, ["kho-luu"])); s.assertIn("đang bị nghi: kho-luu", g.goi[-1][2])
    def test_nghi_he_da_tra_thi_khong_mo_lai(s): g = Gia(chia=[kh("dung-hinh", "dong-goi")], worker={"dung-hinh": [bc(G8)], "dong-goi": [bc(H8, nghi=("dung-hinh",))]}, tong=[th(G8, H8)]); r = D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual((g.so("worker"), r["chua_tra"]), (2, []))
    def them(s, *he): return {**KR, "tra_them": [{"he": h, "hoi": "tìm gì đó"} for h in he]}
    def test_tong_hop_xin_tra_them(s): g = Gia(worker={"dong-goi": [bc(H8)], "dung-hinh": [bc(G8)]}, tong=[s.them("dung-hinh"), th(G8, H8)]); r = D.xu_ly(SU_CO["T08"], g, pl("dong-goi")); s.assertEqual((r["goc"], r["worker"]), (G8, 2))
    def test_tra_them_chi_mot_lan(s): g = Gia(worker={"dong-goi": [bc(H8)]}, tong=[s.them("tieng"), s.them("dung-hinh")]); r = D.xu_ly(SU_CO["T08"], g, pl("dong-goi")); s.assertEqual((r["ket"], g.so("worker"), g.so("tong-hop"), r["chua_tra"]), ("hoi-nguoi", 2, 2, ["dung-hinh"]))
    def test_tra_them_khong_vuot_tran(s): g = Gia(chia=[kh("phu-de", "dong-goi")], worker={"dong-goi": [bc(H8)]}, tong=[s.them("tieng", "dung-hinh", "kho-luu", "tieng")]); r = D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual((g.so("worker"), r["chua_tra"]), (D.TRAN_WORKER, ["kho-luu"])); s.assertIn("đang bị nghi: kho-luu", g.goi[-1][2])
    def test_tra_them_he_da_tra_thi_bo(s): g = Gia(worker={"dong-goi": [bc(H8)]}, tong=[s.them("dong-goi")]); D.xu_ly(SU_CO["T08"], g, pl("dong-goi")); s.assertEqual(g.so("worker"), 1)
    def test_mot_worker_thi_khong_tra_them(s): g = Gia(worker={"dong-goi": [bc(H8)]}, tong=[s.them("dung-hinh")]); D.xu_ly(SU_CO["T08"], g, pl("dong-goi"), mot_worker=True); s.assertEqual(g.so("worker"), 1)
    def test_moi_worker_chi_thay_mot_he(s):
        g = Gia(chia=[kh("dung-hinh", "dong-goi")], worker={"dung-hinh": [bc(G8)], "dong-goi": [bc(H8)]}, tong=[th(G8, H8)]); D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual(sorted(t for v, t, _ in g.goi if v == "worker"), [("dong-goi",), ("dung-hinh",)]); s.assertTrue(all(t == () for v, t, _ in g.goi if v != "worker"))


class DuongDi(unittest.TestCase):
    def test_hoi_nguoi_thi_khong_mo_gi(s): g = Gia(); r = D.xu_ly("x", g, {**pl(P.NGUOI), "vi_sao_hoi_nguoi": "thieu-tap", "hoi_lai": "Tập nào?"}); s.assertEqual((r["ket"], r["hoi"], g.goi), ("hoi-nguoi", "Tập nào?", []))
    def test_mot_he_mot_worker(s): m = DAP_AN["T04"]; g = Gia(worker={"tieng": [bc(m)]}, tong=[th(m)]); r = D.xu_ly(SU_CO["T04"], g, pl("tieng")); s.assertEqual((r["goc"], g.so("worker"), g.so("chia-viec")), (m, 1, 0))
    def test_mot_he_nghi_he_khac_thi_mo_them(s): h = next(f"dung-hinh:{i}" for i, x in enumerate(LOG["dung-hinh"], 1) if "T07 canh C02 khong mo duoc" in x); m = DAP_AN["T07"]; g = Gia(worker={"dung-hinh": [bc(h, nghi=("kho-luu",))], "kho-luu": [bc(m)]}, tong=[th(m, h)]); r = D.xu_ly(SU_CO["T07"], g, pl("dung-hinh")); s.assertEqual((r["goc"], r["worker"]), (m, 2))
    def test_che_do_mot_worker(s): g = Gia(worker={"dong-goi": [bc(H8, nghi=("dung-hinh",))]}, tong=[th(H8)]); D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU), mot_worker=True); s.assertEqual((g.so("worker"), g.so("chia-viec")), (1, 0))
    def test_khong_thay_gi_thi_hoi_nguoi(s): g = Gia(chia=[kh("tieng", "dong-goi")]); r = D.xu_ly(SU_CO["T12"], g, pl(P.NHIEU)); s.assertEqual((r["ket"], g.so("tong-hop")), ("hoi-nguoi", 0))


class BangChung(unittest.TestCase):
    def test_trich_bia(s):
        for doi in ({"dong": 9999}, {"dong": 0}, {"dong": -1}, {"dong": int(G8.split(":")[1]) + 1}, {"nguyen_van": "[12:00:00] INFO T08 bịa"}): s.assertTrue(D.soat_bao_cao("dung-hinh", {**bc(G8), "phat_hien": [{**dong(G8), **doi}]})[1], doi)
    def test_so_dong_khong_hay_am(s): cuoi = LOG["tieng"][-1]; [s.assertTrue(D.soat_bao_cao("tieng", {**bc(G8), "phat_hien": [{"dong": d, "nguyen_van": cuoi, "nghia": "x"}]})[1]) for d in (0, -1)]
    def test_noi_binh_thuong_ma_co_dong(s): s.assertTrue(D.soat_bao_cao("dung-hinh", {**bc(G8), "thay": "binh-thuong"})[1]); s.assertTrue(D.soat_bao_cao("dung-hinh", {**bc(), "thay": "bat-thuong"})[1])
    def test_bia_thi_chay_lai_kem_ly_do(s):
        xau = {**bc(G8), "phat_hien": [{**dong(G8), "nguyen_van": "bịa"}]}; g = Gia(worker={"dung-hinh": [xau, bc(G8)]}, tong=[th(G8)]); r = D.xu_ly(SU_CO["T08"], g, pl("dung-hinh")); s.assertEqual((r["goc"], r["worker"]), (G8, 2)); s.assertIn("bịa", g.goi[1][2])
    def test_worker_hong_thi_khong_ket_luan(s): g = Gia(chia=[kh("dung-hinh", "dong-goi")], worker={"dung-hinh": [bc(G8)], "dong-goi": [RuntimeError("chết")]}, tong=[th(G8)]); r = D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)); s.assertEqual((r["ket"], r["worker_hong"], g.so("tong-hop")), ("hoi-nguoi", ["dong-goi"], 0))
    def tong(s, *ds): g = Gia(chia=[kh("dung-hinh", "dong-goi")], worker={"dung-hinh": [bc(G8)], "dong-goi": [bc(H8)]}, tong=ds); return D.xu_ly(SU_CO["T08"], g, pl(P.NHIEU)), g
    def test_tong_hop_dung_ma_la(s): r, g = s.tong(th("tieng:5")); s.assertEqual((r["ket"], g.so("tong-hop")), ("hoi-nguoi", 2))
    def test_hau_qua_truoc_nguyen_nhan(s): r, g = s.tong(th(H8, G8), th(G8, H8)); s.assertEqual((r["goc"], g.so("tong-hop")), (G8, 2))
    def test_chuoi_ba_mat_lon_gio(s): ph = [{"ma": m, "gio": g} for m, g in (("a", "09:00:00"), ("b", "10:00:00"), ("c", "12:00:00"))]; s.assertTrue(D.soat_tong_hop({**KR, "ket_luan": "ro", "goc": "a", "chuoi": ["a", "c", "b"]}, ph)); s.assertFalse(D.soat_tong_hop({**KR, "ket_luan": "ro", "goc": "a", "chuoi": ["a", "b", "c"]}, ph))
    def test_goc_khong_dung_dau(s): r, _ = s.tong({**th(G8, H8), "chuoi": [H8]}); s.assertEqual(r["ket"], "hoi-nguoi")
    def test_khong_ro(s): r, _ = s.tong(KR); s.assertEqual((r["ket"], r["hoi"]), ("hoi-nguoi", "xem máy thật")); r, g = s.tong({**KR, "can_hoi_nguoi": ""}); s.assertEqual(g.so("tong-hop"), 2)


class DuLieu(unittest.TestCase):
    def test_log_tren_dia_khop_bo_sinh(s): [s.assertEqual(D.dong_log(h), LOG[h]) for h in P.HE]
    def test_log_tu_khop(s):
        for k in range(1, 13):
            t = f"T{k:02d}"; cong = sum(float(re.search(r": ([\d.]+) giay", x)[1]) for x in LOG["tieng"] if f"{t} doc cau" in x); tong = next(float(re.search(r"tieng ([\d.]+) giay", x)[1]) for x in LOG["tieng"] if f"{t} tong thoi luong" in x); s.assertAlmostEqual(cong, tong)
    def test_goc_la_dong_som_nhat(s): s.assertEqual(len(DAP_AN), 11); s.assertEqual(set(DAP_AN), set(SU_CO))


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); unittest.main()
