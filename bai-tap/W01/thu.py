"""Bài thử, không gọi mô hình thật.  python thu.py"""
import ast, copy, json, sys, unittest
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O))
import cham as Ch, cua as C, mot_phien as M, quy_trinh as Q
P = "chong_nhau báo cả câu 5 dù nó bắt đầu đúng lúc câu 4 hết."
CAU = [{"bat_dau": 0, "ket_thuc": 1, "chu": "a"}, {"bat_dau": 1, "ket_thuc": 2, "chu": "b"}]
def ca(vao, mong, nem=""): return {"tham_so_json": json.dumps(vao), "mong_doi_json": json.dumps(mong), "nem": nem}
def hieu(*ds): return {"cach_hieu": [{"loai": l, "ham": h, "trich": t} for l, h, t in ds]}
LOI = {"phan-loai": hieu(("loi", "chong_nhau", "chong_nhau báo cả câu 5")), "doi-chieu": {"ket_luan": "dung_la_loi", "cau_tai_lieu": "Câu bắt đầu đúng lúc câu trước hết thì không tính là chồng.", "tinh_huong": "hai câu nối sát"},
       "sinh-ca": {"ca": [ca({"cau": CAU}, [])]}, "tinh-lai": {"ket_qua": [{"mong_doi_json": "[]", "nem": ""}]}}
PN = "Nhờ thêm hàm tim_cau(cau, tu_khoa): trả về số thứ tự những câu có chứa tu_khoa."
MOI = {"phan-loai": hieu(("tinh_nang", "tim_cau", "Nhờ thêm hàm tim_cau")), "yeu-cau": {"ham": "tim_cau", "tham_so_moi": [], "tham_so": ["cau", "tu_khoa"], "hanh_vi": [{"y": "tìm", "trich": "trả về số thứ tự những câu có chứa tu_khoa"}], "con_thieu": []},
       "sinh-ca": {"ca": [ca({"cau": CAU, "tu_khoa": "b"}, [2])]}, "tinh-lai": {"ket_qua": [{"mong_doi_json": "[2]", "nem": ""}]}}
PT = "Xin thêm tham số tu_cau cho doi_gio: chỉ dời từ câu thứ tu_cau."
THEM = {"phan-loai": hieu(("tinh_nang", "doi_gio", "Xin thêm tham số tu_cau")), "yeu-cau": {"ham": "doi_gio", "tham_so_moi": ["tu_cau"], "tham_so": [], "hanh_vi": [{"y": "dời", "trich": "chỉ dời từ câu thứ tu_cau"}], "con_thieu": []},
        "sinh-ca": {"ca": [ca({"cau": CAU, "lech": 1, "tu_cau": 2}, [CAU[0], {"bat_dau": 2, "ket_thuc": 3, "chu": "b"}])]}, "tinh-lai": {"ket_qua": [{"mong_doi_json": json.dumps([CAU[0], {"bat_dau": 2, "ket_thuc": 3, "chu": "b"}]), "nem": ""}]}}
PH = "doc_khong_kip có đếm dấu cách không?"
HOI = {"phan-loai": hieu(("cau_hoi", "doc_khong_kip", "có đếm dấu cách không")), "tra-loi": {"tim_thay": True, "tra_loi": "Có.", "trich": ["Dấu cách cũng tính là ký tự."]}}


def chay(kich_ban, phieu, ma=O / "du-an", hong_api={}, **doi):
    """doi: {"buoc_x": kết quả thay vào}. Trả kết quả và danh sách bước đã gọi mô hình."""
    kb = copy.deepcopy(kich_ban) | {k.replace("_", "-"): v for k, v in doi.items()}; goi = []; tin = {}
    def g(vai, he, t, khuon): goi.append(vai); tin[vai] = he + t; return {"nop": kb[vai], "ly_do": "success", "loi_api": hong_api.get(vai), "giay": 1, "token": 10, "usd": .001}
    k = Q.QuyTrinh(g, ma).chay(phieu); k["tin"] = tin; return k, goi


class DuongThang(unittest.TestCase):
    def test_loi(s): k, g = chay(LOI, P); s.assertEqual((k["ket"], g), ("xong", ["phan-loai", "doi-chieu", "sinh-ca", "tinh-lai"])); s.assertTrue(Ch.chay(k["san_pham"]["test"], Ch.DUNG)); s.assertFalse(Ch.chay(k["san_pham"]["test"], Ch.ban_loi("chong_nhau")))
    def test_ham_moi(s): k, _ = chay(MOI, PN); s.assertEqual(k["ket"], "xong", k["ly_do"]); s.assertTrue(Ch.chay(k["san_pham"]["test"], Ch.DUNG))
    def test_tham_so_moi(s): k, _ = chay(THEM, PT); s.assertEqual(k["ket"], "xong", k["ly_do"]); s.assertTrue(Ch.chay(k["san_pham"]["test"], Ch.DUNG))
    def test_cau_hoi(s): k, g = chay(HOI, PH); s.assertEqual((k["ket"], g), ("xong", ["phan-loai", "tra-loi"]))
    def test_nguoi_tinh_lai_khong_thay_dap_an(s): k, _ = chay(LOI, P, sinh_ca={"ca": [ca({"cau": CAU}, [987654])]}); s.assertNotIn("987654", k["tin"]["tinh-lai"])


class DungNgay(unittest.TestCase):
    """Mỗi dòng: kịch bản, kết quả sai cài vào một bước, bước phải dừng, chữ trong lý do. Không bước nào sau đó được gọi."""
    def ktra(s, kb, phieu, o, chu, ket="dung", **doi):
        k, g = chay(kb, phieu, **doi); s.assertEqual((k["ket"], k["dung_o"]), (ket, o), k["ly_do"]); s.assertIn(chu, k["ly_do"]); s.assertIsNone(k["san_pham"])
        if o != "chay": s.assertEqual(g[-1], o); s.assertEqual(k["buoc"][-1]["buoc"], o)
        s.assertEqual(len(g), len(set(g)), "không được làm lại bước nào")
    def test_phan_loai_bia_trich(s): s.ktra(LOI, P, "phan-loai", "không có trong phiếu", "nguoi", phan_loai=hieu(("loi", "chong_nhau", "câu này không hề có")))
    def test_phan_loai_trich_ngan(s): s.ktra(LOI, P, "phan-loai", "quá ngắn", "nguoi", phan_loai=hieu(("loi", "chong_nhau", "câu 5")))
    def test_khong_nop(s):
        for o in ("phan-loai", "doi-chieu", "sinh-ca", "tinh-lai"):
            with s.subTest(o): s.ktra(LOI, P, o, "không nộp được", **{o.replace("-", "_"): None})
    def test_phien_chet_khong_tinh_la_dung_dung(s):
        """Lần chạy thật: hết hạn mức giữa chừng, phiếu đáng lẽ phải dừng lại được chấm là đúng."""
        for o in ("phan-loai", "sinh-ca"): k, g = chay(LOI, P, hong_api={o: {"chu": "hết hạn mức"}}, **{o.replace("-", "_"): None}); s.assertEqual((k["ket"], k["dung_o"], g[-1]), ("hong", o, o)); s.assertIn("hết hạn mức", k["ly_do"]); s.assertEqual(Ch.cham({"mong": {"ra": "khong"}}, k)[0], "hong")
    def test_doi_chieu_bia(s): s.ktra(LOI, P, "doi-chieu", "không có trong tài liệu", doi_chieu={"ket_luan": "dung_la_loi", "cau_tai_lieu": "Mốc nào thành âm thì lấy 0.", "tinh_huong": ""}); s.ktra(LOI, P, "doi-chieu", "không có trong tài liệu", doi_chieu={"ket_luan": "dung_nhu_tai_lieu", "cau_tai_lieu": "Mốc nào thành âm thì lấy 0.", "tinh_huong": ""}); s.ktra(LOI, P, "doi-chieu", "lược bớt", doi_chieu={"ket_luan": "dung_la_loi", "cau_tai_lieu": "Câu bắt đầu đúng lúc câu trước hết...", "tinh_huong": ""})
    def test_quy_tac_chung_cung_la_can_cu(s): s.assertEqual(chay(LOI, P, doi_chieu=LOI["doi-chieu"] | {"cau_tai_lieu": "Mọi hàm trả về danh sách mới, không sửa danh sách đưa vào."})[0]["ket"], "xong")
    def test_dung_nhu_tai_lieu(s): s.ktra(LOI, P, "doi-chieu", "đúng như tài liệu", doi_chieu=LOI["doi-chieu"] | {"ket_luan": "dung_nhu_tai_lieu"})
    def test_tai_lieu_khong_noi(s): s.ktra(LOI, P, "doi-chieu", "không nói tới", doi_chieu={"ket_luan": "tai_lieu_khong_noi", "cau_tai_lieu": "", "tinh_huong": ""})
    def test_ca_hong(s):
        for vao, chu in (({"tham_so_json": "{", "mong_doi_json": "[]", "nem": ""}, "JSON hỏng"), (ca([], []), "object"), ({"tham_so_json": '{"cau": [], "x": Infinity}', "mong_doi_json": "[]", "nem": ""}, "JSON hỏng"), (ca({"cau": CAU, "x": 1}, []), "không có tham số x"), (ca({}, []), "thiếu tham số cau"), (ca({"cau": [{"bat_dau": "0", "ket_thuc": 1, "chu": "a"}]}, []), "cau phải là"), (ca({"cau": CAU[::-1]}, []), "cau phải là"), (ca({"cau": [CAU[0] | {"mau": 1}]}, []), "cau phải là"),
                         (ca({"cau": [{"bat_dau": 2, "ket_thuc": 1, "chu": "a"}]}, []), "cau phải là"), (ca({"cau": CAU}, None, "SystemExit"), "loại lỗi lạ")):
            with s.subTest(chu): s.ktra(LOI, P, "sinh-ca", chu, sinh_ca={"ca": [vao]})
        s.ktra(LOI, P, "sinh-ca", "không có ca", sinh_ca={"ca": []})
    def test_tinh_lai_khac(s):
        for q, chu in (([{"mong_doi_json": "[2]", "nem": ""}], "khác nhau"), ([{"mong_doi_json": "null", "nem": "ValueError"}], "khác nhau"), ([], "0 ca"), ([{"mong_doi_json": "[", "nem": ""}], "JSON")):
            with s.subTest(chu): s.ktra(LOI, P, "tinh-lai", chu, tinh_lai={"ket_qua": q})
    def test_tinh_lai_bao_nem_loi_con_ca_thi_khong(s): s.ktra(LOI, P, "tinh-lai", "khác nhau", sinh_ca={"ca": [ca({"cau": CAU}, None)]}, tinh_lai={"ket_qua": [{"mong_doi_json": "null", "nem": "ValueError"}]})
    def test_xanh(s): s.ktra(LOI, P, "chay", "không chứng minh được gì", ma=O / "dap-an")
    def test_do_vi_loi_khac(s):
        """Lần chạy thật: ca đầu xanh, ca thêm đỏ vì một lỗi khác của cùng hàm."""
        x = [CAU[0]]; s.ktra(LOI, P, "chay", "một lỗi khác", sinh_ca={"ca": [ca({"cau": x}, []), ca({"cau": CAU}, [])]}, tinh_lai={"ket_qua": [{"mong_doi_json": "[]", "nem": ""}] * 2})
    def test_tinh_nang_do_sai_ly_do(s): s.ktra(THEM, PT, "chay", "không phải vì thiếu tính năng", sinh_ca={"ca": [ca({"cau": CAU, "lech": 1, "tu_cau": 2}, [], ""), ]}, tinh_lai={"ket_qua": [{"mong_doi_json": "[]", "nem": ""}]}, ma=O / "dap-an")
    def test_ca_dau_phai_do_vi_thieu_tinh_nang(s):
        """Phiên soát vòng 2: ca đầu đỏ vì một lỗi có sẵn, ca sau mới đỏ vì thiếu tính năng."""
        am = [CAU[0] | {"bat_dau": 0, "ket_thuc": 0}, CAU[1] | {"bat_dau": 0, "ket_thuc": 0}]; s.ktra(THEM, PT, "sinh-ca", "ca đầu không dùng", sinh_ca={"ca": [ca({"cau": CAU, "lech": -5}, am), *THEM["sinh-ca"]["ca"]]})
    def test_phien_chet_khong_bao_ket_qua(s):
        g = lambda *a: {"nop": None, "ly_do": "khong_bao_ket_qua", "loi_api": None}; s.assertEqual((Q.QuyTrinh(g).chay(P)["ket"], M.mot_phien(g, P)["ket"]), ("hong", "hong"))
    def test_trich_mat_chu_khong(s):
        p = PN + " Tìm không phân biệt chữ hoa chữ thường."; y = MOI["yeu-cau"]; s.ktra(MOI, p, "yeu-cau", "phủ định", yeu_cau=y | {"hanh_vi": [{"y": "", "trich": "phân biệt chữ hoa chữ thường"}]}); s.assertEqual(chay(MOI, p, yeu_cau=y | {"hanh_vi": [{"y": "", "trich": "không phân biệt chữ hoa chữ thường"}]})[0]["ket"], "xong")
        for them in (" Không được phân biệt chữ hoa chữ thường.", " Phân biệt chữ hoa chữ thường thì đừng."): s.ktra(MOI, PN + them, "yeu-cau", "phủ định", yeu_cau=y | {"hanh_vi": [{"y": "", "trich": "phân biệt chữ hoa chữ thường"}]})
        s.assertIsNone(C.trich_that("dời cả tệp", "không dời cả tệp. Nhờ dời cả tệp", "x"))
    def test_ham_moi_ghi_nham_o_tham_so(s): s.ktra(MOI, PN, "sinh-ca", "thiếu tham số cau", yeu_cau=MOI["yeu-cau"] | {"tham_so": [], "tham_so_moi": ["cau", "tu_khoa"]}, sinh_ca={"ca": [ca({"tu_khoa": "b"}, [2])]})
    def test_tham_so_da_co_khong_phai_moi(s): s.ktra(THEM, PT, "yeu-cau", "đã có", yeu_cau=THEM["yeu-cau"] | {"tham_so_moi": ["lech"]})
    def test_het_luot_khong_phai_phien_chet(s):
        g = lambda *a: {"nop": None, "ly_do": "error_max_structured_output_retries", "loi_api": {"chu": "x"}}; s.assertEqual((Q.QuyTrinh(g).chay(P)["ket"], M.mot_phien(g, P)["ket"]), ("dung", "nguoi"))
    def test_so_tran(s): s.ktra(LOI, P, "sinh-ca", "JSON hỏng", sinh_ca={"ca": [{"tham_so_json": '{"cau": [], "toi_da": 1e999}', "mong_doi_json": "[]", "nem": ""}]})
    def test_khong_noi_tinh_huong(s): s.ktra(LOI, P, "doi-chieu", "tình huống", doi_chieu=LOI["doi-chieu"] | {"tinh_huong": " "})
    def test_khong_dung_tham_so_moi(s): s.ktra(THEM, PT, "sinh-ca", "tham số mới", sinh_ca={"ca": [ca({"cau": CAU, "lech": 1}, [])]})
    def test_ten_la(s):
        y = MOI["yeu-cau"]
        for doi, chu in (({"ham": "xoa_het"}, "lại ghi"), ({"ham": "tim"}, "lại ghi"), ({"ham": "chong_nhau", "tham_so_moi": ["tu_khoa"]}, "lại ghi"), ({"tham_so": ["cau", "tu"]}, "tên tham số"), ({"tham_so": ["cau", "khoa"]}, "tên tham số"), ({"tham_so": ["cau: danh sách"]}, "không dùng được"), ({"tham_so": ["cau", "tr"]}, "không có trong phiếu"), ({"tham_so": ["cau", "ng"]}, "không có trong phiếu"), ({"tham_so": ["cau", "k"]}, "không dùng được"), ({"tham_so": ["cau", "mau"]}, "tên tham số"), ({"hanh_vi": []}, "thay đổi nào"), ({"hanh_vi": [{"y": "", "trich": "không có trong lời"}]}, "không có trong phiếu")):
            with s.subTest(chu): s.ktra(MOI, PN, "yeu-cau", chu, yeu_cau=y | doi)
        s.ktra(THEM, PT, "yeu-cau", "không thêm tham số", "nguoi", yeu_cau=THEM["yeu-cau"] | {"tham_so_moi": []})
    def test_thieu_thong_tin(s): s.ktra(MOI, PN, "yeu-cau", "cần hỏi", "nguoi", yeu_cau=MOI["yeu-cau"] | {"con_thieu": ["hoa thường?"]})
    def test_tra_loi(s):
        for r, chu, ket in (({"tim_thay": False, "tra_loi": "chắc là có", "trich": []}, "không có câu trả lời", "nguoi"), ({"tim_thay": True, "tra_loi": "Có", "trich": []}, "không trích", "dung"), ({"tim_thay": True, "tra_loi": " ", "trich": ["Dấu cách cũng tính là ký tự."]}, "rỗng", "dung"), ({"tim_thay": True, "tra_loi": "Có", "trich": ["## Đọc và ghi"]}, "không có trong tài liệu", "dung"), ({"tim_thay": True, "tra_loi": "Có", "trich": ["Dấu cách không tính là ký tự."]}, "không có trong tài liệu", "dung")):
            with s.subTest(chu): s.ktra(HOI, PH, "tra-loi", chu, ket, tra_loi=r)


class Router(unittest.TestCase):
    def nguoi(s, *ds, chu): k, g = chay(LOI, P, phan_loai=hieu(*ds)); s.assertEqual((k["ket"], g), ("nguoi", ["phan-loai"])); s.assertIn(chu, k["ly_do"])
    T = "chong_nhau báo cả câu 5"
    def test_hai_cach_hieu(s): s.nguoi(("loi", "chong_nhau", s.T), ("tinh_nang", "chong_nhau", s.T), chu="không chắc")
    def test_hai_ham(s): s.nguoi(("loi", "chong_nhau", s.T), ("loi", "doi_gio", s.T), chu="không chắc")
    def test_khac(s): s.nguoi(("khac", "", s.T), chu="không thuộc"); s.nguoi(("khac", "", s.T), chu=s.T)
    def test_khong_ro_ham(s):
        for l, h in (("tinh_nang", ""), ("tinh_nang", "ham_bia"), ("tinh_nang", "chong"), ("tinh_nang", "th"), ("tinh_nang", "b"), ("tinh_nang", "câu"), ("cau_hoi", "ham_bia")): s.nguoi((l, h, s.T), chu="không rõ hàm")
        s.nguoi(("loi", "", s.T), chu="không rõ hàm"); s.nguoi(("loi", "ham_bia", s.T), chu="không rõ hàm")
    def test_hai_viec_cung_ham(s): s.nguoi(("loi", "chong_nhau", s.T), ("loi", "chong_nhau", "nó bắt đầu đúng lúc câu 4 hết"), chu="nhiều việc")
    def test_trich_hong_van_kem_cach_hieu(s): s.nguoi(("loi", "chong_nhau", "bịa ra đó nhé"), ("loi", "doi_gio", s.T), chu="doi_gio"); s.nguoi(("loi", "chong_nhau", "bịa ra đó nhé"), chu="Mô hình hiểu là: loi chong_nhau")
    def test_cau_hoi_chung_khong_can_ham(s): s.assertEqual(chay(HOI, PH, phan_loai=hieu(("cau_hoi", "", "có đếm dấu cách không")))[0]["ket"], "xong")


class Khac(unittest.TestCase):
    def test_test_sinh_ra_khong_chen_duoc_ma(s):
        x = '"""\nimport os; os.system("x")\n\\'; m = C.viet_test("loc_trong", [{"vao": {"cau": [{"bat_dau": 0, "ket_thuc": 1, "chu": x}]}, "mong": x, "nem": ""}], x); goi = {n.names[0].name for n in ast.walk(ast.parse(m)) if isinstance(n, ast.Import)}; s.assertEqual(goi, {"json", "phu_de"})
    def test_giong(s):
        for a, b, d in ((1, 1.0000001, True), (1, 1.01, False), (True, 1, False), ([1], [1, 2], False), ({"a": 1}, {"a": 1}, True), ({"a": 1}, {"b": 1}, False), ("a", "a", True), (None, 0, False)): s.assertIs(C.giong(a, b), d, (a, b))
    def test_cham(s):
        p = {"mong": {"ra": "test", "tuyen": "loi", "ham": "chong_nhau", "loi": "chong_nhau"}}; k, _ = chay(LOI, P); s.assertEqual(Ch.cham(p, k)[0], "dung"); s.assertEqual(Ch.cham({"mong": {"ra": "khong"}}, k)[0], "lam-sai"); s.assertEqual(Ch.cham(p | {"mong": p["mong"] | {"loi": "doi_gio"}}, k)[0], "lam-sai")
        sai = C.viet_test("chong_nhau", [{"vao": {"cau": CAU}, "mong": [9], "nem": ""}]); s.assertEqual(Ch.cham(p, {"san_pham": {"test": sai}})[0], "lam-sai"); s.assertEqual(Ch.cham(p, {"san_pham": None, "ly_do": "x"})[0], "bo-lo")
        h = {"mong": {"ra": "tra_loi", "ham": "doc_khong_kip", "co": ["cũng tính"]}}; s.assertEqual(Ch.cham(h, chay(HOI, PH)[0])[0], "dung"); s.assertEqual(Ch.cham(h, {"san_pham": {"tra_loi": "cũng tính", "trich": ["Mốc nào thành âm thì lấy 0."]}})[0], "lam-sai"); s.assertEqual(Ch.cham(h, {"san_pham": {"tra_loi": "x", "trich": ["toi_da ký tự mỗi giây"]}})[0], "lam-sai")
    def test_phieu_nao_cung_co_dap_an_chay_duoc(s):
        for bo in ("chinh", "giu-rieng", "moi"):
            for p in json.loads((O / f"phieu/{bo}.json").read_text(encoding="utf-8")):
                if p["mong"]["ra"] == "test" and p["mong"]["tuyen"] == "loi": Ch.ban_loi(p["mong"]["loi"])
    def test_dap_an_khong_toi_tay_mo_hinh(s):
        for f in ("quy_trinh.py", "cua.py", "mot_phien.py"): s.assertNotIn("dap-an", (O / f).read_text(encoding="utf-8")); s.assertNotIn("import cham", (O / f).read_text(encoding="utf-8"))
    def test_nhat_ky(s):
        """Mọi lần chạy thật trong bảng kết quả: đưa đúng những gì mô hình đã nộp qua mã hiện tại thì vẫn dừng ở chỗ đó, ra sản phẩm đó, được chấm như vậy."""
        mong = {p["id"]: p for bo in ("giu-rieng", "moi") for p in json.loads((O / f"phieu/{bo}.json").read_text(encoding="utf-8"))}
        for t in sorted(x for m in ("giu-[0-9]", "moi-[0-9]", "moi-mp-*") for x in (O / "nhat-ky").glob(f"{m}/*.json")):
            k = json.loads(t.read_text(encoding="utf-8")); ra = {b["buoc"]: b["ra"] for b in k["buoc"]}; g = lambda vai, *a: {"nop": ra[vai], "ly_do": "success"}; moi = M.mot_phien(g, k["phieu"]) if "mot-phien" in ra else Q.QuyTrinh(g).chay(k["phieu"])
            with s.subTest(f"{t.parent.name}/{t.name}"): s.assertEqual([moi[x] for x in ("ket", "dung_o", "san_pham")], [k[x] for x in ("ket", "dung_o", "san_pham")], moi["ly_do"]); s.assertEqual(Ch.cham(mong[k["id"]], moi)[0], k["cham"])
            k = json.loads(t.read_text(encoding="utf-8")); ten = [b["buoc"] for b in k["buoc"]]; s.assertEqual(len(ten), len(set(ten)))
            if k["ket"] != "xong" and ten != ["mot-phien"]: s.assertEqual(ten[-1], k["dung_o"]); s.assertTrue(all(b["cua"] == "qua" for b in k["buoc"][:-1])); s.assertNotEqual(k["buoc"][-1]["cua"], "qua")


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); unittest.main()
