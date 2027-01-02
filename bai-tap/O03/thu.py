"""Thử bước tổng hợp, chấm và sửa, với mô hình đóng thế.  python thu.py"""
import copy, sys, unittest
import tong_hop as T, bo_moi as M, do_giam_khao as K
from tao_log import DAP_AN, LOG, SU_CO
D = T.D
def ph(*ma): return [{"ma": m, "gio": LOG[m.split(":")[0]][int(m.split(":")[1]) - 1][1:9], "chu": LOG[m.split(":")[0]][int(m.split(":")[1]) - 1], "nghia": ""} for m in ma]
PH = ph(K.M["8a"], K.M["8b"], K.M["8c"]); CAU = SU_CO["T08"]; TOT = next(b[3] for b in K.BO if b[0] == "8-tot"); G = TOT["goc"]
def phieu(*y_hong, **truot): return {k: {"xet": "x", "dat": k not in truot, "sua": truot.get(k, "")} for k in T.GIAM_KHAO} | {"y_hong": list(y_hong)}
def y(noi, *m): return {**TOT, "y": [{"noi": noi, "dua_vao": [K.M[x] for x in m]}]}
KR = {"ket_luan": "khong-ro", "goc": "", "chuoi": [], "y": [], "can_hoi_nguoi": "xem máy", "tra_them": []}


class Gia:
    def __init__(s, viet, cham=(phieu(),)): s.h = {"tong-hop": list(viet), "giam-khao": list(cham)}; s.goi = []
    def __call__(s, vai, he, tin, khuon, thu_muc=(), muc="low"): s.goi.append((vai, he, tin)); h = s.h[vai]; return {"nop": copy.deepcopy(h.pop(0) if len(h) > 1 else h[0]), "ly_do": "x", "token": 1, "giay": 0, "tool": []}
    def so(s, v): return sum(g[0] == v for g in s.goi)
def chay(g): return T.tong_hop(CAU, PH, "TIN", g)


class MaCham(unittest.TestCase):
    def loi(s, nop): return T.ma_cham(CAU, nop, PH)
    def test_ban_tot_qua_het(s):
        for ten, tap, m, nop, can in K.BO:
            if not can: s.assertEqual(T.ma_cham(SU_CO[tap], nop, ph(*(K.M[x] for x in m.split()))), {"nguon": [], "thu-tu": []}, ten)
    def test_ma_khong_co(s): s.assertTrue(s.loi({**TOT, "y": [{"noi": "x", "dua_vao": ["tieng:1"]}]})["nguon"])
    def test_khong_neu_ma(s): s.assertTrue(s.loi({**TOT, "y": [{"noi": "x", "dua_vao": []}]})["nguon"])
    def test_khong_co_y(s): s.assertTrue(s.loi({**TOT, "y": []})["nguon"])
    def test_so_bia(s):
        for noi in ("Tiếng dài 61.2 giây", "Sự việc lúc 23:59", "Hỏng ở cảnh C07", "Do tệp intro.mp4", "Cả tập T09 cũng bị", "Chỉ ghi được 61MB", "Tiếng dài 99s", "Tệp phát ở 22050Hz", "Do font.ttf", "Khung 1920x1081", "Cả tập T9 cũng bị", "Do tệp intro.MP4", "Tiếng dài 291 giây", "Mất 1150 giây tiếng", "Lệch 1141.6"): s.assertTrue(s.loi(y(noi, "8a", "8b", "8c"))["nguon"], noi)
    def test_so_lay_tu_dong_khac(s): s.assertTrue(s.loi(y("Tiếng dài 58.4 giây", "8b"))["nguon"]); s.assertFalse(s.loi(y("Tiếng dài 58.4 giây", "8a"))["nguon"])
    def test_cach_viet_khac_cua_cung_mot_so(s):
        for noi in ("Hình dài 50s", "Ở T8 và canh.JSON", "Xem dòng 291", "Xem dung-hinh:291", "Hình dài 50 giây", "Hình dài 50,0 giây", "Tiếng dài hơn hình 8.4 giây", "Khung cuối là 1200 trong T08"): s.assertFalse(s.loi(y(noi, "8a", "8b", "8c"))["nguon"], noi)
        p = ph(next(v for v in DAP_AN.values() if v and v == DAP_AN["T06"])); s.assertFalse(T.ma_cham(SU_CO["T06"], {**TOT, "y": [{"noi": "Câu 20 hết ở giây 44, câu 21 bắt đầu lúc 0:41.2", "dua_vao": [p[0]["ma"]]}]}, p)["nguon"])
    def test_hieu_chi_trong_cung_don_vi(s): s.assertEqual(T.hieu("dai 65.0 giay, goc 50.0 giay, 30 khung"), {"15"}); s.assertEqual(T.hieu("câu 20 hết 00:44.0, câu 21 từ 00:41.2"), {"2.8"})
    def test_doc_so(s): s.assertEqual(T.SO.findall("Ép 1920x1080 thành 61MB ở T08, mp4 trong canh.json"), ["1920", "1080", "61", "T08", "canh.json"])
    def test_dung_hinh_291_la_dong_dang_thu(s): s.assertTrue(K.M["8b"].endswith(":291"))
    def test_chuoi_nguoc_gio(s): s.assertTrue(s.loi({**TOT, "goc": K.M["8c"], "chuoi": [K.M["8c"], K.M["8b"]]})["thu-tu"])
    def test_khong_ro_phai_noi_can_gi(s): s.assertFalse(any(s.loi(KR).values())); s.assertTrue(any(s.loi({**KR, "can_hoi_nguoi": " "}).values()))


class VongSua(unittest.TestCase):
    def test_dat_ngay(s): g = Gia([TOT]); r = chay(g); s.assertEqual((r["ket_luan"], r["goc"], g.so("tong-hop"), g.so("giam-khao")), ("ro", G, 1, 1))
    def test_truot_roi_sua(s):
        g = Gia([TOT, TOT], [phieu(goc="gốc là bước bình thường"), phieu()]); r = chay(g); s.assertEqual((r["ket_luan"], r["so_lan_viet"]), ("ro", 2)); lai = [t for v, _, t in g.goi if v == "tong-hop"][1]; s.assertIn("gốc là bước bình thường", lai); s.assertIn("BẢN TRƯỚC", lai)
    def test_khong_bao_gio_dat_thi_dung_dung_tran(s): g = Gia([TOT], [phieu(goc="sai")]); r = chay(g); s.assertEqual((g.so("tong-hop"), g.so("giam-khao"), r["ket_luan"], r["goc"]), (1 + T.TRAN_SUA, 1 + T.TRAN_SUA, "khong-ro", "")); s.assertIn("goc: sai", r["can_hoi_nguoi"])
    def test_mot_tieu_chi_truot_la_truot(s):
        for k in T.GIAM_KHAO: g = Gia([TOT], [phieu(**{k: "x"}), phieu()]); chay(g); s.assertEqual(g.so("tong-hop"), 2, k)      # trượt tiêu chí nào cũng phải sửa
    def test_goc_hay_chuoi_truot_mai_thi_khong_ket_luan(s):
        for k in ("goc", "chuoi"): s.assertEqual(chay(Gia([TOT], [phieu(**{k: "x"})]))["ket_luan"], "khong-ro", k)
    def test_chi_thieu_y_thi_tra_kem_loi_bao(s): r = chay(Gia([TOT], [phieu(du="chưa nói phần X")])); s.assertEqual((r["ket_luan"], r["so_lan_viet"]), ("ro", 1 + T.TRAN_SUA)); s.assertIn("CHƯA GIẢI THÍCH HẾT", r["giai_thich"]); s.assertNotIn("phần X", str(r))      # lời giám khảo không phải phát hiện của worker
    def test_y_bi_giam_khao_danh_truot_thi_cat(s): r = chay(Gia([TOT], [phieu(1, **{"chong-do": "ý 1 nói quá"})])); s.assertEqual((r["ket_luan"], r["y"]), ("ro", TOT["y"][1:])); s.assertNotIn(TOT["y"][0]["noi"], r["giai_thich"])
    def test_cat_mat_y_chong_do_goc_thi_khong_ket_luan(s): i = [n for n, x in enumerate(TOT["y"], 1) if G in x["dua_vao"]]; s.assertEqual(chay(Gia([TOT], [phieu(*i, **{"chong-do": "x"})]))["ket_luan"], "khong-ro")
    def test_qua_nhieu_y(s): g = Gia([{**TOT, "y": TOT["y"] * 2}, TOT]); s.assertEqual((chay(g)["ket_luan"], g.so("giam-khao"), g.so("tong-hop")), ("ro", 1, 2))
    def test_ma_danh_truot_thi_khoi_goi_giam_khao(s): g = Gia([y("Tiếng dài 61.2 giây", "8a"), TOT]); r = chay(g); s.assertEqual((g.so("giam-khao"), r["ket_luan"]), (1, "ro")); s.assertIn("61.2", g.goi[1][2])
    def test_giam_khao_hong_thi_khong_cho_qua(s): g = Gia([TOT], [None]); r = chay(g); s.assertEqual((r["ket_luan"], g.so("tong-hop")), ("khong-ro", 1))
    def test_nguoi_viet_hong(s): s.assertIsNone(chay(Gia([None])))
    def test_hong_giua_chung_giu_ban_truoc(s): s.assertEqual(chay(Gia([TOT, None], [phieu(goc="sai")]))["ket_luan"], "khong-ro")
    def test_y_khong_cho_dua_khong_ra_ngoai(s): xau = {**TOT, "y": [*TOT["y"], {"noi": "Bịa 61.2 giây", "dua_vao": [K.M["8a"]]}]}; g = Gia([xau]); r = chay(g); s.assertEqual((r["ket_luan"], r["y"], g.so("giam-khao")), ("ro", TOT["y"], 1)); r = chay(Gia([xau, None])); s.assertEqual((r["ket_luan"], r["y"]), ("khong-ro", TOT["y"])); s.assertEqual(chay(Gia([TOT], [phieu(**{"chong-do": "nói quá"})]))["y"], [])
    def test_giu_ban_it_loi_nhat(s): r = chay(Gia([TOT], [phieu(goc="a"), phieu(goc="b", du="b", chuoi="b"), phieu(goc="c", du="c")])); s.assertIn("goc: a", r["can_hoi_nguoi"]); s.assertNotIn("du:", r["can_hoi_nguoi"])
    def test_ban_ma_chan_khong_hon_ban_da_cham(s): r = chay(Gia([TOT, y("Dài 61.2 giây", "8a"), None], [phieu(goc="a", du="a")])); s.assertIn("goc: a", r["can_hoi_nguoi"])
    def test_khong_ro_thi_khong_can_cham(s): g = Gia([KR]); s.assertEqual((chay(g)["ket_luan"], g.so("giam-khao")), ("khong-ro", 0))
    def test_giam_khao_khong_thay_ly_le_cua_nguoi_viet(s): g = Gia([{**TOT, "can_hoi_nguoi": "LỜI RIÊNG"}]); chay(g); s.assertNotIn("LỜI RIÊNG", next(t for v, _, t in g.goi if v == "giam-khao"))


class KhongLotRaNgoai(unittest.TestCase):
    def test_ban_khong_ro_khong_mang_y_chua_cham(s): r = chay(Gia([{**KR, "goc": "x", "y": [{"noi": "Kỹ thuật viên xóa nhầm lúc 23:59", "dua_vao": ["tieng:999999"]}], "can_hoi_nguoi": "xem máy"}])); s.assertEqual((r["ket_luan"], r["goc"], r["y"]), ("khong-ro", "", [])); s.assertNotIn("nhầm", str(r)); s.assertIn("chưa qua chấm", r["can_hoi_nguoi"])
    def test_khong_ro_van_xin_tra_them_duoc(s): x = [{"he": "tieng", "hoi": "x"}]; s.assertEqual(chay(Gia([{**KR, "tra_them": x}]))["tra_them"], x)
    def test_giam_khao_danh_so_sai(s):
        for i in (0, 4, 99): s.assertEqual(chay(Gia([TOT], [phieu(i, **{"chong-do": "x"})]))["ket_luan"], "khong-ro", i)
    def test_moi_mat_cua_chuoi_phai_con_y_do(s):
        cuoi = TOT["chuoi"][-1]; i = [n for n, x in enumerate(TOT["y"], 1) if cuoi in x["dua_vao"]]; s.assertEqual(chay(Gia([TOT], [phieu(*i, **{"chong-do": "x"})]))["ket_luan"], "khong-ro")
    def test_cat_y_thi_noi_la_con_thieu(s): s.assertIn("CHƯA GIẢI THÍCH HẾT", chay(Gia([TOT], [phieu(1, **{"chong-do": "x"})]))["giai_thich"])
    def test_khong_ro_khong_de_mat_ban_da_tra_ra_duoc(s): r = chay(Gia([TOT, KR], [phieu(du="x")])); s.assertEqual((r["ket_luan"], r["y"]), ("ro", TOT["y"])); s.assertIn("CHƯA GIẢI THÍCH HẾT", r["giai_thich"]); s.assertEqual(chay(Gia([TOT, KR], [phieu(goc="x")]))["ket_luan"], "khong-ro"); x = [{"he": "tieng", "hoi": "x"}]; s.assertEqual(chay(Gia([TOT, {**KR, "tra_them": x}], [phieu(goc="x")]))["tra_them"], x)
    def test_ma_cat_mat_y_do_goc_thi_khong_ket_luan(s):
        xau = {**TOT, "y": [{**x, "noi": x["noi"] + " Thiếu 61.2 giây."} if G in x["dua_vao"] else x for x in TOT["y"]]}; r = chay(Gia([xau])); s.assertEqual((r["ket_luan"], r["goc"]), ("khong-ro", ""))
    def test_ma_cat_y_cung_phai_bao_thieu(s): r = chay(Gia([{**TOT, "y": [*TOT["y"], {"noi": "Bịa 61.2 giây", "dua_vao": [K.M["8a"]]}]}])); s.assertEqual(r["ket_luan"], "ro"); s.assertIn("CHƯA GIẢI THÍCH HẾT", r["giai_thich"])
    def test_uu_tien_ban_tra_ra_duoc(s): r = chay(Gia([TOT], [phieu(goc="a"), phieu(1, **{"chong-do": "x", "du": "x"}), phieu(goc="c")])); s.assertEqual((r["ket_luan"], r["y"]), ("ro", TOT["y"][1:]))


class NoiVaoDieuPhoi(unittest.TestCase):
    def test_xu_ly_dung_buoc_moi(s):
        bc = {"thay": "bat-thuong", "phat_hien": [{"dong": int(p["ma"].split(":")[1]), "nguyen_van": p["chu"], "nghia": "x"} for p in PH if p["ma"] == G], "nghi_he_khac": []}; mot = {**TOT, "chuoi": [G], "y": [{"noi": "Khung cuối đặt theo bản cũ.", "dua_vao": [G]}]}
        class H(Gia):
            def __call__(g, vai, *a, **k): return {"nop": bc, "ly_do": "x", "token": 1, "giay": 0, "tool": []} if vai == "worker" else super().__call__(vai, *a, **k)
        g = H([mot]); r = D.xu_ly(CAU, g, {"duong": "dung-hinh", "vi_sao_hoi_nguoi": None, "hoi_lai": "", "mo_hinh": {}, "token": 0, "giay": 0}, viet=T.tong_hop); s.assertEqual((r["ket"], r["goc"], r["y"], g.so("giam-khao")), ("ket-luan", G, mot["y"], 1)); s.assertEqual(sum(v["buoc"] == "cham" for v in r["vet"]), 1)


class BoMoi(unittest.TestCase):
    def test_log_tren_dia_khop(s): [s.assertEqual((M.KHO / h / "log.txt").read_text(encoding="utf-8").splitlines(), M.LOG[h]) for h in M.HE]
    def test_khong_trung_bo_cu(s): s.assertFalse(set(M.SU_CO) & set(SU_CO)); s.assertEqual(sum(v is None for v in M.DAP_AN.values()), 1)
    def test_goc_la_dong_bat_thuong_duy_nhat_chua_no(s): [s.assertEqual(sum(x[11:] == M.LOG[h][int(n) - 1][11:] for x in M.LOG[h]), 1) for v in M.DAP_AN.values() if v for h, n in [v.split(":")]]


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); unittest.main()
