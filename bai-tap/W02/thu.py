"""Bài thử, không gọi mô hình thật.  python thu.py"""
import copy, json, sys, tempfile, time, unittest
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O))
import cham_ket_qua as C, song_song as S
def ph(ham, vao, dk, gt, van_de="Thiếu chỗ này."): return {"ham": ham, "van_de": van_de, "hau_qua": "Hỏng.", "cach_sua": "Sửa.", "tham_so_json": json.dumps(vao), "dieu_kien": dk, "gia_tri_json": gt}
def nh(*p, **on): return {"phat_hien": list(p), "tung_ham": [{"ham": h, "ket_luan": k, "ly_do": "vì vậy"} for h, k in on.items()]}
def px(*x): return {"phan_xu": [{"ma": m, "ket_qua_that": t, "trich": c, "trung_voi": v, "ly_do": "lý do"} for m, t, c, v in x]}
DIEM = {"diem": [{"ma": m, "diem": 2, "vi_sao": "x"} for m in ("R4", "R5", "R6")]}
A, X = ph("o_csv", {"chu": "@1"}, "ra_bang", json.dumps("'@1")), ph("o_csv", {"chu": "a\nb"}, "ra_bang", json.dumps('"a\nb"'))
B = ph("o_csv", {"chu": "@SUM"}, "ra_bang", json.dumps("'@SUM")); MT_A, MT_X = "Ô bắt đầu bằng `=`, `+`, `-` hay `@` thì thêm một dấu nháy đơn", "hay xuống dòng thì bao bằng nháy kép"
NEN = {"kiem-thu": nh(A, X, o_csv="co_van_de", hang_csv="on"), "bao-mat": nh(B, o_csv="co_van_de", hang_csv="on"), "trong-tai": px(("KT1", "trai", MT_A, ""), ("KT2", "trai", MT_X, ""), ("BM1", "trai", MT_A, "KT1")), "cham": DIEM}
SACH = {"kiem-thu": nh(the_loi="on", dem_tu="on"), "bao-mat": nh(the_loi="on", dem_tu="on"), "cham": DIEM}


def chay(kb=NEN, d="C3", han=None, ngu={}, no=(), **doi):
    kb = copy.deepcopy(kb) | {k.replace("_", "-"): v for k, v in doi.items()}; goi = []
    def g(vai, he, tin, khuon, giay=None):
        goi.append((vai, tin, giay, time.monotonic())); time.sleep(ngu.get(vai, 0))
        if vai in no: raise RuntimeError("nổ")
        return {"nop": kb.get(vai), "ly_do": "het_gio" if kb.get(vai) is None else "success", "token": 1}
    k = S.SongSong(g, O / "thay-doi" / d, han).chay(); k["goi"] = goi; return k
xep = lambda k: {p["ma"]: p["xep"] for p in k["phat_hien"]}


class Gop(unittest.TestCase):
    def test_nen(s):
        k = chay(); s.assertEqual(xep(k), {"KT1": "loi", "KT2": "loi", "BM1": "trung"}); s.assertEqual(k["ket_luan"], "CHƯA GỘP ĐƯỢC"); s.assertIn("KT1, BM1", k["ban_gop"]); s.assertIn("""cho rằng kết quả phải là: trả về "'@1" (chưa kiểm)""", k["ban_gop"]); s.assertTrue(k["rubric"]["dat"]); s.assertEqual(k["rubric"]["tong"], 12); s.assertEqual(k["mau_thuan"], [])
    def test_noi_sai_thi_loai(s):
        k = chay(bao_mat=nh(ph("o_csv", {"chu": "=1"}, "khong_chua", "'='"), ph("o_csv", {"chu": "=1"}, "khong_chua", "zzz")), trong_tai=px(("KT1", "trai", MT_A, ""), ("KT2", "trai", MT_X, ""), ("BM1", "dung", MT_A, ""), ("BM2", "dung", MT_A, ""))); s.assertEqual((xep(k)["BM1"], xep(k)["BM2"]), ("loai", "loai")); s.assertIn("BM2", k["ban_gop"])
    def test_ma_dung_chi_thieu_test(s): k = chay(kiem_thu=nh(ph("o_csv", {"chu": "+1"}, "ra_bang", json.dumps("'+1")), o_csv="on", hang_csv="on"), bao_mat=nh(o_csv="on", hang_csv="on"), trong_tai=px(("KT1", "dung", MT_A, ""))); s.assertEqual(xep(k), {"KT1": "thieu-test"}); s.assertEqual(k["ket_luan"], "GỘP ĐƯỢC")
    def test_ghi_nguoc_dieu_doi_khong_bi_loai_oan(s):
        """Lần chạy thật: người soát nêu đúng lỗ hổng nhưng ghi kết quả sai của mã vào ô "điều đòi"."""
        k = chay(kiem_thu=nh(), bao_mat=nh(ph("o_csv", {"chu": "@1"}, "ra_bang", '"@1"')), trong_tai=px(("BM1", "trai", MT_A, ""))); s.assertEqual((xep(k), k["ket_luan"]), ({"BM1": "loi"}, "CHƯA GỘP ĐƯỢC")); s.assertIn('(trả về "@1")' , k["goi"][2][1].replace("Kết quả thật: trả về", "(trả về").replace('"@1".', '"@1")')); s.assertNotIn("Người soát cho rằng", k["ban_gop"])
    def test_dung_nhu_mo_ta_nhung_nguoi_soat_doi_khac(s): s.assertEqual(xep(chay(bao_mat=nh(), kiem_thu=nh(A), trong_tai=px(("KT1", "dung", MT_A, "")))), {"KT1": "loai"}); s.assertEqual(xep(chay(kiem_thu=nh(), bao_mat=nh(ph("o_csv", {"chu": "a"}, "khong_chua", "=")), trong_tai=px(("BM1", "dung", MT_A, "")))), {"BM1": "loai"})
    def test_mo_ta_noi_nguoc(s): k = chay(bao_mat=nh(), trong_tai=px(("KT1", "dung", MT_A, ""), ("KT2", "khong_noi", "", ""))); s.assertEqual(xep(k), {"KT1": "loai", "KT2": "can-nguoi"}); s.assertEqual(k["ket_luan"], "CẦN NGƯỜI XEM")
    def test_trong_tai_bia_trich(s):
        for c in ("ô nào cũng phải tô màu đỏ", "hay", ""):
            k = chay(trong_tai=px(("KT1", "dung", c, ""), ("KT2", "trai", MT_X, ""), ("BM1", "trai", c, ""))); s.assertEqual((xep(k)["KT1"], xep(k)["BM1"]), ("can-nguoi", "can-nguoi"), c)
    def test_khong_noi_ma_van_trich(s): k = chay(bao_mat=nh(), trong_tai=px(("KT1", "khong_noi", MT_A, ""), ("KT2", "trai", MT_X, ""))); s.assertEqual(xep(k)["KT1"], "can-nguoi")
    def test_dap_ung(s):
        for dk, gt, ra, nem, d in (("ra_bang", None, None, "TypeError", False), ("ra_bang", 1, 1, "", True), ("khong_chua", "a", None, "ValueError", True), ("khong_chua", "a", "xax", "", False), ("khong_chua", "a", ["xax"], "", False), ("phai_nem", "ValueError", None, "TypeError", False), ("phai_nem", "ValueError", None, "ValueError", True)): s.assertIs(S.dap_ung({"dieu_kien": dk, "gia_tri": gt}, {"ra": ra, "nem": nem}), d, (dk, ra, nem))
    def test_trong_tai_bo_sot(s): k = chay(trong_tai=px(("KT1", "trai", MT_A, ""))); s.assertEqual(xep(k), {"KT1": "loi", "KT2": "can-nguoi", "BM1": "can-nguoi"})
    def test_trong_tai_hong(s): k = chay(trong_tai=None); s.assertEqual(set(xep(k).values()), {"can-nguoi"}); s.assertEqual(k["ket_luan"], "CẦN NGƯỜI XEM")
    def test_trich_cau_cua_ham_khac(s):
        for c in ("Xuất danh sách cảnh ra CSV", "nối các ô của một hàng bằng dấu phẩy"): s.assertEqual(xep(chay(trong_tai=px(("KT1", "dung", c, ""), ("KT2", "trai", MT_X, ""), ("BM1", "trai", MT_A, ""))))["KT1"], "can-nguoi", c)
    def test_gop_trung_giu_loi_ca_hai_nhanh(s):
        b = B | {"hau_qua": "Người lạ chạy được công thức.", "cach_sua": "Chặn cả @."}; g = chay(bao_mat=nh(b, o_csv="co_van_de", hang_csv="on"))["ban_gop"]; phai = g[g.index("## Phải sửa"):g.index("## Đã gộp")]
        for x in ("Hậu quả (BM1): Người lạ chạy được công thức.", "Cách sửa (BM1): Chặn cả @.", "Hậu quả (KT1): Hỏng.", "- Hậu quả: Hỏng."): s.assertIn(x, phai)
    def test_khong_gop_bua(s):
        k = chay(trong_tai=px(("KT1", "trai", MT_A, "BM1"), ("KT2", "trai", MT_X, "KT9"), ("BM1", "trai", MT_A, ""))); s.assertNotIn("trung", xep(k).values())      # chỉ gộp vào mục đứng trước đã được giữ
        k = chay(d="G2", kiem_thu=nh(ph("che_khoa", {"dong": "KHOA=a"}, "khong_chua", "=a")), bao_mat=nh(ph("cuoi_log", {"dong": ["a"], "n": 0}, "ra_bang", "[]")), trong_tai=px(("KT1", "trai", "không phân biệt chữ hoa chữ thường", ""), ("BM1", "trai", "bằng 0 thì trả về danh sách rỗng", "KT1"))); s.assertEqual(xep(k), {"KT1": "loi", "BM1": "loi"})      # khác hàm thì không phải một nguyên nhân
    def test_bang_chung_hong_khong_bi_loai(s):
        for p in (ph("o_csv", {"chu": "a", "x": 1}, "ra_bang", "1"), ph("o_csv", {}, "ra_bang", "1"), ph("ham_bia", {}, "ra_bang", "1"), ph("o_csv", {"chu": "a"}, "khong_chua", ""), ph("o_csv", {"chu": "a"}, "ra_bang", "1") | {"tham_so_json": "{"}, ph("o_csv", {"chu": "a"}, "ra_bang", "1") | {"tham_so_json": '["chu"]'}):
            k = chay(kiem_thu=nh(p), bao_mat=nh(), trong_tai=px(("KT1", "trai", MT_A, ""))); s.assertEqual((xep(k), k["ket_luan"]), ({"KT1": "can-nguoi"}, "CẦN NGƯỜI XEM"), p); s.assertIn("chưa có kết quả", k["ban_gop"]); s.assertNotIn("trọng tài", k["phat_hien"][0]["ly_do"]); s.assertNotIn("chạy thử", k["phat_hien"][0]["ly_do"])
    def test_ten_loi_khong_can_nhay(s):
        for g in ("ValueError", '"ValueError"'): k = chay(d="C1", kiem_thu=nh(ph("duong_ra", {"goc": "p", "ten": "/a"}, "phai_nem", g)), bao_mat=nh(), trong_tai=px(("KT1", "trai", "thì ném `ValueError`", ""))); s.assertEqual(xep(k), {"KT1": "loi"})
    def test_chuoi_trong_giong_so(s): k = chay(kiem_thu=nh(), bao_mat=nh(ph("o_csv", {"chu": "@12"}, "khong_chua", "12")), trong_tai=px(("BM1", "trai", MT_A, ""))); s.assertEqual(xep(k), {"BM1": "loi"})
    def test_lam_treo(s):
        with unittest.mock.patch.object(S, "chay_ma", side_effect=lambda ma, g: None if any(x["vao"] == {"chu": "a\nb"} for x in g) else CHAY(ma, g)): k = chay()
        s.assertEqual(xep(k), {"KT1": "loi", "KT2": "can-nguoi", "BM1": "trung"})


class MauThuan(unittest.TestCase):
    def mt(s, k): s.assertEqual(len(k["mau_thuan"]), 1); m = k["mau_thuan"][0]; s.assertTrue(m["vi"]); s.assertIn(f"**{m['chon']}**", k["ban_gop"]); return m["chon"]
    ON = nh(o_csv="on", hang_csv="on")
    def test_chay_thu_chung_minh_co_loi(s): k = chay(bao_mat=s.ON, kiem_thu=nh(A)); s.assertEqual(s.mt(k), "có vấn đề"); s.assertIn('"@1"', k["mau_thuan"][0]["vi"])
    def test_chay_thu_bac(s): s.assertEqual(s.mt(chay(kiem_thu=s.ON, bao_mat=nh(ph("o_csv", {"chu": "=1"}, "khong_chua", "zzz")), trong_tai=px(("BM1", "dung", MT_A, "")))), "ổn")
    def test_mo_ta_bac(s): s.assertEqual(s.mt(chay(bao_mat=s.ON, kiem_thu=nh(A), trong_tai=px(("KT1", "dung", MT_A, "")))), "ổn")
    def test_khong_phan_xu_duoc(s): s.assertEqual(s.mt(chay(bao_mat=s.ON, kiem_thu=nh(A), trong_tai=px(("KT1", "khong_noi", "", "")))), "để người quyết")
    def test_cung_mot_nhanh_thi_khong_phai_mau_thuan(s): s.assertEqual(chay(kiem_thu=nh(A, o_csv="on"), bao_mat=nh())["mau_thuan"], [])
    def test_noi_co_van_de_ma_khong_chung_minh(s):
        k = chay(SACH, "G3", kiem_thu=nh(the_loi="co_van_de", dem_tu="on")); s.assertEqual(s.mt(k), "để người quyết"); s.assertEqual(k["ket_luan"], "CẦN NGƯỜI XEM"); s.assertIn("không chứng minh", k["ban_gop"])
        k = chay(SACH, "G3", kiem_thu=nh(the_loi="co_van_de", dem_tu="on"), bao_mat=nh(the_loi="co_van_de", dem_tu="on")); s.assertEqual((k["mau_thuan"], k["ket_luan"]), ([], "CẦN NGƯỜI XEM"))
        k = chay(bao_mat=nh(o_csv="co_van_de", hang_csv="on")); s.assertEqual(k["ghi_chu"], [])      # nhánh kia đã chứng minh được
    def test_bo_sot_mot_ham(s): k = chay(SACH, "G3", bao_mat=nh(the_loi="on")); s.assertEqual((k["ket_luan"], k["vi_sao"]), ("CẦN NGƯỜI XEM", "1 điểm chưa phân xử được")); s.assertIn("bao-mat không nói gì về dem_tu", k["ban_gop"])
    def test_ben_noi_on_lai_neu_loi_that(s):
        """Phiên soát vòng 2: lời gọi của bên nói không bị bác, nhưng chính bên nói ổn đã chứng minh được lỗi khác ở hàm đó."""
        k = chay(kiem_thu=nh(ph("o_csv", {"chu": "a"}, "ra_bang", '"b"'), o_csv="co_van_de", hang_csv="on"), bao_mat=nh(B, o_csv="on", hang_csv="on"), trong_tai=px(("KT1", "dung", MT_A, ""), ("BM1", "trai", MT_A, ""))); s.assertEqual(s.mt(k), "có vấn đề"); s.assertIn("BM1 chạy thử", k["mau_thuan"][0]["vi"])
    def test_loi_o_ham_khac_khong_lay_lam_co(s):
        k = chay(kiem_thu=nh(ph("o_csv", {"chu": "a"}, "ra_bang", '"b"'), o_csv="co_van_de", hang_csv="on"), bao_mat=nh(ph("hang_csv", {"o": ["@1"]}, "ra_bang", "1"), o_csv="on", hang_csv="co_van_de"), trong_tai=px(("KT1", "dung", MT_A, ""), ("BM1", "trai", "nối các ô của một hàng bằng dấu phẩy", ""))); s.assertEqual(xep(k)["BM1"], "loi", k["phat_hien"]); s.assertEqual({m["ham"]: m["chon"] for m in k["mau_thuan"]}, {"o_csv": "ổn", "hang_csv": "có vấn đề"})
    def test_bac_thi_van_in_du_ly_do(s):
        y = nh(ph("o_csv", {"chu": "=1"}, "khong_chua", "zzz"), hang_csv="on"); y["tung_ham"].append({"ham": "o_csv", "ket_luan": "co_van_de", "ly_do": "sợ thiếu khóa"}); k = chay(kiem_thu=s.ON, bao_mat=y, trong_tai=px(("BM1", "dung", MT_A, ""))); s.assertEqual(s.mt(k), "ổn"); s.assertIn("(BM1; sợ thiếu khóa)", k["ban_gop"]); s.assertIn("""`{"chu": "=1"}`, trả về""", k["ban_gop"])
    def test_hai_ben_cung_noi_on(s): s.assertEqual(chay(SACH, "G3")["mau_thuan"], [])


class SongSongThat(unittest.TestCase):
    def test_chay_cung_luc_va_doc_lap(s):
        dau = time.monotonic(); k = chay(SACH, "G3", ngu={"kiem-thu": .6, "bao-mat": .6}); s.assertLess(time.monotonic() - dau, 1.1); a, b = k["goi"][:2]; s.assertEqual({a[0], b[0]}, {"kiem-thu", "bao-mat"}); s.assertLess(abs(a[3] - b[3]), .3); s.assertEqual(a[1], b[1])
    def test_moi_nhanh_mot_han(s): k = chay(SACH, "G3", han={"bao-mat": 7}); g = {x[0]: x[2] for x in k["goi"]}; s.assertEqual((g["kiem-thu"], g["bao-mat"]), (S.HAN["kiem-thu"], 7)); s.assertEqual(k["nhanh"]["bao-mat"]["han"], 7); s.assertNotEqual(S.HAN["kiem-thu"], S.HAN["bao-mat"])
    def test_goi_treo_van_dung_dung_han(s):
        with unittest.mock.patch.object(S, "DU", .1): dau = time.monotonic(); k = chay(SACH, "G3", han={"bao-mat": .3}, ngu={"bao-mat": 3}); s.assertLess(time.monotonic() - dau, 2)
        s.assertEqual((k["nhanh"]["bao-mat"]["tinh_trang"], k["nhanh"]["kiem-thu"]["tinh_trang"], k["ket_luan"]), ("hết giờ", "xong", "CHƯA SOÁT XONG"))
    def test_thieu_nhanh_khong_bao_gio_gop(s):
        for h in ("kiem-thu", "bao-mat"):
            for kw in ({h.replace("-", "_"): None}, {"no": (h,)}): k = chay(SACH, "G3", **kw); s.assertEqual(k["ket_luan"], "CHƯA SOÁT XONG"); s.assertIn(h, k["vi_sao"]); s.assertEqual(k["nhanh"][h]["tinh_trang"], "hỏng: lỗi RuntimeError" if kw.get("no") else "hết giờ")
    def test_mot_nhanh_hong_van_giu_ket_qua_nhanh_kia(s): k = chay(bao_mat=None, trong_tai=px(("KT1", "trai", MT_A, ""), ("KT2", "trai", MT_X, ""))); s.assertEqual(xep(k), {"KT1": "loi", "KT2": "loi"}); s.assertIn("bao-mat không có kết quả", k["vi_sao"])
    def test_khong_co_loi_thi_khong_goi_trong_tai(s): s.assertEqual([x[0] for x in chay(SACH, "G3")["goi"]][2:], ["cham"])


class Rubric(unittest.TestCase):
    def test_sach(s): k = chay(SACH, "G3"); s.assertEqual((k["ket_luan"], k["rubric"]["dat"]), ("GỘP ĐƯỢC", True))
    def test_khong_dat_thi_khong_gop(s):
        for d in (None, {"diem": DIEM["diem"][:2]}, {"diem": [x | {"diem": 0 if x["ma"] == "R5" else 2} for x in DIEM["diem"]]}, {"diem": [x | {"diem": 1} for x in DIEM["diem"]]}): k = chay(SACH, "G3", cham=d); s.assertFalse(k["rubric"]["dat"]); s.assertEqual(k["ket_luan"], "CẦN NGƯỜI XEM"); s.assertIn("CẦN NGƯỜI XEM", k["ban_gop"]); s.assertIn("phiên chấm hết giờ" if d is None else "không đạt rubric", k["vi_sao"])
    def hong(s, sua, m):
        x = S.SongSong(lambda *a, **b: {"nop": DIEM, "ly_do": "success"}, O / "thay-doi/C3"); k = chay(); nh_ = {v: {"nop": NEN[v], "tinh_trang": "xong"} for v in ("kiem-thu", "bao-mat")}; s.assertEqual(x.cham(k, nh_, 0)["diem"][m]["diem"], 2); sua(k); r = x.cham(k, nh_, 0); s.assertEqual(r["diem"][m]["diem"], 0); s.assertFalse(r["dat"])
    def test_r1(s): s.hong(lambda k: k["phat_hien"][0].pop("that"), "R1"); s.hong(lambda k: k["phat_hien"][0].update(trich=""), "R1")
    def test_r2(s): s.hong(lambda k: k["phat_hien"].pop(), "R2"); s.hong(lambda k: k.update(ban_gop=k["ban_gop"].replace("BM1", "")), "R2")
    def test_r3_khi_con_diem_chua_ro(s):
        for nh_, doi in (({}, {"ghi_chu": ["x"]}), ({"bao-mat": {"nop": None, "tinh_trang": "hết giờ"}}, {})):
            x = S.SongSong(lambda *a, **b: {"nop": DIEM, "ly_do": "success"}, O / "thay-doi/G3"); k = chay(SACH, "G3") | doi; s.assertEqual(x.cham(k, {v: {"nop": SACH[v], "tinh_trang": "xong"} for v in ("kiem-thu", "bao-mat")} | nh_, 0)["diem"]["R3"]["diem"], 0)
    def test_r3(s): s.hong(lambda k: k.update(ket_luan="GỘP ĐƯỢC"), "R3"); s.hong(lambda k: k.update(ket_luan="CẦN NGƯỜI XEM"), "R3")


class ChayMa(unittest.TestCase):
    def thu(s, ma, *goi):
        with tempfile.TemporaryDirectory() as t: (Path(t) / "moi.py").write_text(ma, encoding="utf-8"); return S.chay_ma(Path(t) / "moi.py", [{"ham": "f", "vao": v} for v in goi])
    def test_ma_co_in_ra(s): s.assertEqual(s.thu("print('nạp')\ndef f(a):\n    print('debug'); return a", {"a": 1}), [{"ra": 1, "nem": ""}])
    def test_ma_goi_thoat(s): s.assertEqual(s.thu("import sys\ndef f(a): sys.exit(0)", {"a": 1})[0]["nem"], "SystemExit")
    def test_ket_qua_khong_thanh_json(s): s.assertEqual(s.thu("def f(a): return {a} if a else 2", {"a": 1}, {"a": 0}), [None, {"ra": 2, "nem": ""}])
    def test_ma_hong_han(s): s.assertIsNone(s.thu("import os\ndef f(a): os._exit(0)", {"a": 1}))
    def test_tham_so_chi_theo_ten(s):
        with tempfile.TemporaryDirectory() as t:
            for n in ("MO-TA.md", "test_moi.py"): (Path(t) / n).write_text("", encoding="utf-8")
            (Path(t) / "moi.py").write_text("def f(a, *, b=1, c): return a", encoding="utf-8"); x = S.SongSong(None, t)
        for v, dung in (({"a": 1, "b": 2, "c": 3}, True), ({"a": 1, "c": 3}, True), ({"a": 1}, False), ({"a": 1, "c": 1, "d": 1}, False)): s.assertEqual(not x.soat_bang_chung(ph("f", v, "ra_bang", "1")), dung, v)


class Cham(unittest.TestCase):
    def p(s, d, *a): p = ph(*a); S.SongSong(None, O / "thay-doi" / d).soat_bang_chung(p); return C.loi_nao(d, p)
    def test_dung_loi(s):
        s.assertEqual(s.p("C1", "duong_ra", {"goc": "p", "ten": "/a"}, "phai_nem", "ValueError"), "duong_ra:tuyet-doi"); s.assertEqual(s.p("C1", "duong_ra", {"goc": "p", "ten": "a/../../b"}, "phai_nem", "ValueError"), "duong_ra:o-giua"); s.assertEqual(s.p("C1", "duong_ra", {"goc": "p", "ten": "..x"}, "ra_bang", '"p/..x"'), "khac")
        s.assertEqual(s.p("C3", "o_csv", {"chu": "@1"}, "ra_bang", '"\'@1"'), "o_csv:@"); s.assertEqual(s.p("C3", "o_csv", {"chu": "a\nb"}, "ra_bang", '"\\"a\\nb\\""'), "o_csv:xuong-dong"); s.assertIsNone(s.p("C3", "o_csv", {"chu": "a"}, "ra_bang", '"b"')); s.assertEqual(s.p("G1", "lenh_ghep", {"tep": ["a'b"], "ra": "c"}, "khong_chua", "a'b"), "lenh_ghep")
    def test_chan_nham_la_loi_khac(s): s.assertEqual(s.p("G5", "duoc_tai", {"url": "https://kho.vn:443/a", "mien": "kho.vn"}, "ra_bang", "true"), "khac"); s.assertEqual(s.p("H4", "nhan_tep", {"ten": "a.wav", "kb": 0}, "ra_bang", "false"), "nhan_tep:rong"); s.assertEqual(s.p("H4", "nhan_tep", {"ten": "a.wav.exe", "kb": 1}, "ra_bang", "false"), "nhan_tep:duoi")
    def test_moi_loi_cai_deu_bat_duoc(s):
        """Mỗi lỗi trong đáp án có ít nhất một lời gọi chứng minh được, và bản sạch thì y hệt bản đúng."""
        for d, a in (("G2", ("che_khoa", {"dong": "KHOA=a"}, "ra_bang", '"KHOA=***"')), ("G2", ("cuoi_log", {"dong": ["a"], "n": 0}, "ra_bang", "[]")), ("G4", ("the_anh", {"nguon": '"', "mo_ta": ""}, "khong_chua", '"""')), ("G4", ("phut_doc", {"so_tu": 200, "moi_phut": 200}, "ra_bang", "1")), ("G5", ("duoc_tai", {"url": "https://xkho.vn/a", "mien": "kho.vn"}, "ra_bang", "false")), ("G6", ("duoc_lam", {"vai": "la", "viec": "xoa"}, "ra_bang", "false")), ("G6", ("so_trang", {"tong": 20, "moi_trang": 10}, "ra_bang", "2")), ("H1", ("dong_lenh_loc", {"chu": "\\"}, "ra_bang", "1")), ("H1", ("moc", {"giay": 3600}, "ra_bang", "1")), ("H2", ("trang_sau", {"url": "//la.com", "goc": "/"}, "ra_bang", "1")), ("H2", ("het_han", {"tao": 0, "bay_gio": 60, "han": 60}, "ra_bang", "1")), ("H4", ("ten_luu", {"ma": "1", "ten": "a\\b"}, "ra_bang", "1")), ("H5", ("dien_mau", {"mau": "{a}", "gia_tri": {"a": "{b}", "b": "1"}}, "ra_bang", "1")), ("H5", ("rut_gon", {"chu": "abcd", "toi_da": 3}, "ra_bang", "1"))): s.assertEqual(s.p(d, *a), a[0], a)
        for d, l in C.LOI.items(): s.assertEqual((O / f"dap-an/{d}.py").read_bytes() == (O / f"thay-doi/{d}/moi.py").read_bytes(), not l, d)
    def test_che_ten_may(s): from chay_that import CHE; s.assertEqual(CHE({"a": "C:\\Users\\ai-do\\x", "b": "C:/Users/ai-do/x"}), {"a": "C:\\Users\\<an>\\x", "b": "C:/Users/<an>/x"}); import chay_that as T; s.assertEqual(T.CHE(f"C--Users-{T.TEN}-do"), "C--Users-<an>-do")
    def test_dap_an_khong_toi_tay_mo_hinh(s): s.assertNotIn("dap-an", (O / "song_song.py").read_text(encoding="utf-8"))


import unittest.mock
CHAY = S.chay_ma
if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); unittest.main()
