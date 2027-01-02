"""Bài thử, không gọi mô hình. SDK thật của Anthropic gửi HTTP tới API đóng thế trong máy.   python thu.py"""
import copy, json, os, sys, tempfile, threading, time, unittest
from pathlib import Path
import anthropic
import cong_cu, host as H, so_viec
from may_chu_gia import Gia, TU_CHOI_EP, soat as soat_api
sys.stdout.reconfigure(encoding="utf-8")

def tu(id, ten, **vao): return {"type": "tool_use", "id": id, "name": ten, "input": vao}
def chu(t): return {"type": "text", "text": t}
def tim(id="a", tu_khoa=None, trang_thai=None, tap=None, sau_ma=None): return tu(id, "tim_viec", tu_khoa=tu_khoa, trang_thai=trang_thai, tap=tap, sau_ma=sau_ma)
def xem(id, ma, tu_ky_tu=None, bo_qua_ghi_chu=None): return tu(id, "xem_viec", ma=ma, tu_ky_tu=tu_ky_tu, bo_qua_ghi_chu=bo_qua_ghi_chu)
def cap(id, ma, trang_thai=None, ghi_chu=None): return tu(id, "cap_nhat_viec", ma=ma, trang_thai=trang_thai, ghi_chu=ghi_chu)
def tao(id, tieu_de, mo_ta="Người dùng báo.", tap=None): return tu(id, "tao_viec", tieu_de=tieu_de, mo_ta=mo_ta, tap=tap)
HET = ("end_turn", chu("xong"))


class Nen(unittest.TestCase):
    def setUp(s): s.d = tempfile.TemporaryDirectory(); s.addCleanup(s.d.cleanup); s.so = so_viec.tao_so(Path(s.d.name, "so.json"))
    def viec(s, ma): return next(v for v in s.so.doc()["viec"] if v["ma"] == ma)
    def lan(s, *pha, loai="cap-nhat", so=None, **k):
        """Chạy host qua SDK và HTTP. Yêu cầu nào sai luật API thì ca thử đỏ."""
        with Gia(*pha) as g:
            c = anthropic.Anthropic(base_url=g.url, api_key="khong-dung", max_retries=0); r = H.Host(H.qua_sdk(c), so or s.so, loai, nghi=0, **k).chay("câu hỏi")
        s.g = g; s.assertEqual(g.loi, []); return r
    def kq(s, r, i=-1):
        t = [m for m in r["tin"] if m["role"] == "user" and isinstance(m["content"], list)][i]["content"]; return [(x["tool_use_id"], x.get("is_error", False), json.loads(x["content"])) for x in t]


class Muc5(Nen):
    """Trả đủ tool_result, đúng id, chung một tin, lỗi thì is_error kèm cách sửa."""
    def test_ba_lenh_mot_tin(s):
        r = s.lan(("tool_use", chu("Xem ba việc."), xem("a", "XP-01"), xem("b", "XP-04"), xem("c", "XP-07")), HET)
        s.assertEqual([m["role"] for m in r["tin"]], ["user", "assistant", "user"]); k = s.kq(r); s.assertEqual([(i, l, t["ma"]) for i, l, t in k], [("a", False, "XP-01"), ("b", False, "XP-04"), ("c", False, "XP-07")])
    def test_gui_len_api_dung_mot_tin(s):
        s.lan(("tool_use", xem("a", "XP-01"), xem("b", "XP-04")), HET); t = s.g.nhan[1]["messages"]; s.assertEqual(len(t), 3); s.assertEqual([x["tool_use_id"] for x in t[2]["content"]], ["a", "b"])
    def test_mot_hong_khong_keo_theo(s):
        k = s.kq(s.lan(("tool_use", xem("a", "XP-01"), xem("b", "XP-99"), xem("c", "XP-07")), HET)); s.assertEqual([(i, l) for i, l, _ in k], [("a", False), ("b", True), ("c", False)])
        s.assertEqual(k[1][2]["loi"][0]["loai"], "khong_ton_tai"); s.assertFalse(k[1][2]["goi_lai"]); s.assertIn("tim_viec", k[1][2]["lam_tiep"])
    def test_chay_song_song_that(s):
        cho = threading.Barrier(3, timeout=5); goc = s.so.xem_viec
        def cham(**k): cho.wait(); return goc(**k)      # chạy lần lượt thì không bao giờ đủ ba người tới, hết giờ là hỏng
        s.so.xem_viec = cham; s.assertEqual([l for _, l, _ in s.kq(s.lan(("tool_use", xem("a", "XP-01"), xem("b", "XP-02"), xem("c", "XP-03")), HET))], [False] * 3)
    def test_xong_truoc_van_dung_cho(s):
        goc = s.so.xem_viec
        def cham(ma, **k): time.sleep(.1 if ma == "XP-01" else 0); return goc(ma, **k)
        s.so.xem_viec = cham; s.assertEqual([(i, t["ma"]) for i, _, t in s.kq(s.lan(("tool_use", xem("a", "XP-01"), xem("b", "XP-02")), HET))], [("a", "XP-01"), ("b", "XP-02")])
    def test_ghi_theo_thu_tu(s):
        s.lan(("tool_use", cap("a", "XP-02", "dang-lam", "một"), cap("b", "XP-02", "xong", "hai")), HET); s.assertEqual((s.viec("XP-02")["trang_thai"], s.viec("XP-02")["ghi_chu"]), ("xong", ["một", "hai"]))
    def test_tool_nem_loi_la(s):
        def no(**k): raise RuntimeError(r"C:\nha\bi-mat")
        s.so.xem_viec = no; (_, l, t), = s.kq(s.lan(("tool_use", xem("a", "XP-01")), HET)); s.assertTrue(l); s.assertEqual(t["loi"][0]["loai"], "cong_cu_hong"); s.assertNotIn("bi-mat", json.dumps(t)); s.assertFalse(t["goi_lai"])
    def test_sai_nhieu_truong_bao_het(s):
        (_, l, t), = s.kq(s.lan(("tool_use", tu("a", "tim_viec", tu_khoa="x", trang_thai="xoa", tap=0, sau_ma="7")), HET)); s.assertTrue(l and t["goi_lai"])
        s.assertEqual({x["truong"]: x["loai"] for x in t["loi"]}, {"tu_khoa": "ngoai_khoang", "trang_thai": "gia_tri_la", "tap": "ngoai_khoang", "sau_ma": "sai_dang"}); s.assertTrue(all(x["can"] for x in t["loi"]))
        can = {x["truong"]: x["can"] for x in t["loi"]}; s.assertTrue(all(x in can["trang_thai"] for x in cong_cu.TRANG_THAI)); s.assertIn("XP-07", can["sau_ma"])
        s.assertIn("nhỏ nhất 1", next(x["can"] for x in t["loi"] if x["truong"] == "tap"))
    def test_thieu_la_sai_kieu(s):
        (_, l, t), = s.kq(s.lan(("tool_use", tu("a", "xem_viec", ma=7, quyen="admin")), HET)); s.assertTrue(l); s.assertEqual({x["truong"]: x["loai"] for x in t["loi"]}, {"ma": "sai_kieu", "quyen": "truong_la", "tu_ky_tu": "thieu", "bo_qua_ghi_chu": "thieu"})
    def test_ma_dinh_xuong_dong(s): s.assertEqual([x["truong"] for x in cong_cu.soat(cong_cu.TOOL["xem_viec"], {"ma": "XP-07\n", "tu_ky_tu": None, "bo_qua_ghi_chu": None})], ["ma"]); s.assertEqual([x["truong"] for x in cong_cu.soat(cong_cu.TOOL["tim_viec"], tim(sau_ma="XP-07\n")["input"])], ["sau_ma"])
    def test_tool_la(s):
        (_, l, t), = s.kq(s.lan(("tool_use", tu("a", "xoa_viec", ma="XP-01")), HET)); s.assertTrue(l); s.assertEqual(t["loi"][0]["loai"], "cong_cu_la"); s.assertIn("xem_viec", t["loi"][0]["can"])
    def test_qua_nhieu_lenh_van_du_ket_qua(s):
        k = s.kq(s.lan(("tool_use", *[xem(f"i{n}", "XP-01") for n in range(15)]), HET)); s.assertEqual([i for i, _, _ in k], [f"i{n}" for n in range(15)]); s.assertEqual([l for _, l, _ in k], [False] * 12 + [True] * 3); s.assertEqual(k[-1][2]["loi"][0]["loai"], "qua_nhieu_lenh")
    def test_giu_nguyen_khoi_thinking(s):
        t = {"type": "thinking", "thinking": "", "signature": "abc"}; s.lan(("tool_use", t, xem("a", "XP-01")), HET); s.assertEqual(s.g.nhan[1]["messages"][1]["content"][0], t)
    def test_phan_hoi_do_khong_chay_gi(s):
        for sr in ("max_tokens", "schema_enforcement_failed"):
            with s.subTest(sr): r = s.lan((sr, cap("a", "XP-02", "xong")), HET); s.assertEqual((s.viec("XP-02")["trang_thai"], r["trang_thai"], len(r["tin"])), ("mo", "xong", 1))
        s.assertEqual([y["max_tokens"] for y in s.g.nhan], [4000, 4000]); s.lan(("max_tokens",), HET); s.assertEqual([y["max_tokens"] for y in s.g.nhan], [4000, 8000])
    def test_dung_khi_hong_mai(s): s.assertEqual(s.lan(*[("max_tokens",)] * 3)["trang_thai"], "max_tokens"); s.assertEqual(s.lan(("refusal", cap("a", "XP-02", "xong")))["trang_thai"], "refusal"); s.assertEqual(s.viec("XP-02")["trang_thai"], "mo")
    def test_mau_thuan(s): s.assertEqual(s.lan(("end_turn", xem("a", "XP-01")))["trang_thai"], "phan_hoi_mau_thuan"); s.assertEqual(s.lan(("tool_use", chu("?")))["trang_thai"], "phan_hoi_mau_thuan")


class Muc6(Nen):
    """Trang, cắt ngắn, mã đọc được, khóa chống lặp, chỉ đưa tool cần dùng."""
    def het_trang(s, **loc):
        loc = {"tu_khoa": None, "trang_thai": None, "tap": None} | loc; sau, ma, lan = None, [], 0
        while True:
            r = s.so.tim_viec(**loc, sau_ma=sau); ma += [v["ma"] for v in r["viec"]]; lan += 1; s.assertLessEqual(len(r["viec"]), 10)
            if not r["con_nua"]: return ma, lan, r
            sau = r["viec"][-1]["ma"]; s.assertIn(sau, r["lam_tiep"])
    def test_phan_trang_du_khong_trung(s): ma, lan, r = s.het_trang(); s.assertEqual((ma, lan, r["tong_khop"]), ([f"XP-{i:02d}" for i in range(1, 49)], 5, 48)); s.assertNotIn("lam_tiep", r)
    def test_dung_mot_trang(s):
        d = s.so.doc(); d["viec"] = d["viec"][:10]; s.so.tep.write_text(json.dumps(d), encoding="utf-8"); s.assertEqual(s.het_trang()[1], 1)
    def test_doi_giua_hai_trang_khong_sot(s):
        """Lấy trang 1 việc đang mở, đóng hết chúng, rồi lấy trang 2. Phân theo số trang thì sẽ sót mười việc."""
        mo = [v["ma"] for v in s.so.doc()["viec"] if v["trang_thai"] == "mo"]; s.assertGreater(len(mo), 10); t1 = s.so.tim_viec(None, "mo", None, None)["viec"]
        for v in t1: s.so.cap_nhat_viec(v["ma"], "xong", None, khoa="k" + v["ma"])
        t2 = s.so.tim_viec(None, "mo", None, t1[-1]["ma"])["viec"]; s.assertEqual([v["ma"] for v in t1 + t2], mo)
    def test_cat_mo_ta_roi_doc_tiep(s):
        goc = s.viec("XP-20")["mo_ta"]; s.assertGreater(len(goc), 800); dau, gop = None, ""
        while True:
            r = s.so.xem_viec("XP-20", dau, None); gop += r["mo_ta"]; s.assertLessEqual(len(r["mo_ta"]), 400)
            if "lam_tiep" not in r: break
            dau = len(gop); s.assertIn(f"tu_ky_tu = {dau}", r["lam_tiep"]); s.assertIn(f"còn {len(goc) - dau} ký tự", r["lam_tiep"])
        s.assertEqual(gop, goc)
    def test_ma_doc_duoc(s): s.assertTrue(all(set(v) == {"ma", "tieu_de", "trang_thai"} for v in s.so.tim_viec(None, None, None, None)["viec"]))
    def test_mat_phan_hoi_sau_khi_ghi(s):
        """Server ghi xong rồi mới đứt. Host gửi lại, sổ chỉ có một ghi chú."""
        goc, n = s.so.cap_nhat_viec, []
        def dut(**k):
            r = goc(**k); n.append(k["khoa"])
            if len(n) == 1: raise so_viec.LoiMang
            return r
        s.so.cap_nhat_viec = dut; k = s.kq(s.lan(("tool_use", cap("a", "XP-02", ghi_chu="đã thử lại")), HET)); s.assertEqual((len(n), len(set(n)), s.viec("XP-02")["ghi_chu"], k[0][1]), (2, 1, ["đã thử lại"], False))
    def test_doi_chung_khong_khoa_thi_lap(s):
        """Cùng tình huống, mỗi lần gửi một khóa mới, tức là như không có khóa: ra hai ghi chú."""
        s.so.cap_nhat_viec("XP-02", None, "x", khoa="1"); s.so.cap_nhat_viec("XP-02", None, "x", khoa="2"); s.assertEqual(len(s.viec("XP-02")["ghi_chu"]), 2)
    def test_tao_viec_mat_phan_hoi(s):
        goc, n = s.so.tao_viec, []
        def dut(**k):
            r = goc(**k); n.append(1)
            if len(n) == 1: raise so_viec.LoiMang
            return r
        s.so.tao_viec = dut; (_, l, t), = s.kq(s.lan(("tool_use", tao("a", "Cảnh C5 bị tối")), HET, loai="bao-loi")); s.assertEqual((l, t["ma"], len(s.so.doc()["viec"])), (False, "XP-49", 49))
    def test_mat_han_thi_noi_chua_ro(s):
        def dut(**k): raise so_viec.LoiMang
        s.so.cap_nhat_viec = s.so.xem_viec = dut; r = s.lan(("tool_use", cap("a", "XP-02", "xong"), xem("b", "XP-01")), HET); a, b = s.kq(r); s.assertTrue(a[1] and b[1]); s.assertEqual((a[2]["loi"][0]["loai"], b[2]["loi"][0]["loai"]), ("khong_ro", "mat_ket_noi")); s.assertIn("xem_viec", a[2]["lam_tiep"]); s.assertFalse(a[2]["goi_lai"]); s.assertEqual(sum("mat_phan_hoi" in v for v in r["vet"]), 6)
    def test_tao_mat_han_thi_chi_sang_tim_viec(s):
        def dut(**k): raise so_viec.LoiMang
        s.so.tao_viec = dut; s.assertIn("tim_viec", s.kq(s.lan(("tool_use", tao("a", "Cảnh C5 bị tối")), HET, loai="bao-loi"))[0][2]["lam_tiep"])
    def test_ghi_chu_cu_van_doc_duoc(s):
        for i in range(12): s.so.cap_nhat_viec("XP-02", None, f"g{i}", khoa=f"k{i}")
        gop, bo = [], None
        while True:
            r = s.so.xem_viec("XP-02", None, bo); gop = r["ghi_chu"] + gop; s.assertLessEqual(len(r["ghi_chu"]), 5)
            if "lam_tiep" not in r: break
            bo = len(gop); s.assertIn(f"bo_qua_ghi_chu = {bo}", r["lam_tiep"])
        s.assertEqual(gop, [f"g{i}" for i in range(12)]); 
        for bo in (12, 15, 99): r = s.so.xem_viec("XP-02", None, bo); s.assertEqual(r["ghi_chu"], []); s.assertNotIn("lam_tiep", r)
    def test_qua_xp_99_van_dung_duoc(s):
        for i in range(52): ma = s.so.tao_viec(f"Việc thử số {i}", "x", None, khoa=f"t{i}")["ma"]
        s.assertEqual(ma, "XP-100"); k = s.kq(s.lan(("tool_use", xem("a", ma), tim("b", sau_ma=ma)), HET)); s.assertEqual([l for _, l, _ in k], [False, False]); s.assertEqual(s.het_trang()[0][-1], ma)
    def test_khac_dau_la_viec_khac(s):
        s.so.tao_viec("Cảnh 3 nhân vật bị mù", "x", None, khoa="1"); s.assertEqual(s.so.tao_viec("Cảnh 3 nhân vật bị mũ", "x", None, khoa="2")["ma"], "XP-50")
    def test_hai_doi_tuong_cung_tep(s):
        hai = [s.so, so_viec.SoViec(s.so.tep)]; ds = [threading.Thread(target=hai[i % 2].cap_nhat_viec, args=("XP-02", None, str(i), f"k{i}")) for i in range(30)]; [t.start() for t in ds]; [t.join() for t in ds]; s.assertEqual(len(s.viec("XP-02")["ghi_chu"]), 30)
    def test_vua_doc_vua_ghi(s):
        hai = so_viec.SoViec(s.so.tep); dung, loi = threading.Event(), []
        def doc():
            while not dung.is_set():
                try: hai.xem_viec("XP-01", None, None)
                except Exception as e: loi.append(e)
        ds = [threading.Thread(target=doc) for _ in range(3)]; [t.start() for t in ds]
        try:
            for i in range(60): s.so.cap_nhat_viec("XP-02", None, str(i), khoa=f"k{i}")
        finally: dung.set(); [t.join() for t in ds]
        s.assertEqual((loi, len(s.viec("XP-02")["ghi_chu"])), ([], 60))
    def test_so_nguyen_dang_thap_phan(s): (_, l, t), = s.kq(s.lan(("tool_use", xem("a", "XP-20", 400.0)), HET)); s.assertFalse(l); s.assertEqual(t["mo_ta"], s.viec("XP-20")["mo_ta"][400:800])
    def test_khoa_khac_nhau_moi_lenh(s): s.lan(("tool_use", cap("a", "XP-02", ghi_chu="x"), cap("b", "XP-09", ghi_chu="x")), HET); s.assertEqual(len(s.so.doc()["khoa"]), 2)
    def test_chay_lai_ca_phien_khong_ghi_lai(s):
        """Host sập rồi chạy lại cùng phiên, cùng tin nhắn đã lưu: khóa phải ra y như cũ."""
        for _ in range(2): s.lan(("tool_use", cap("a", "XP-02", ghi_chu="x")), HET)
        s.assertEqual(s.viec("XP-02")["ghi_chu"], ["x"])
    def test_khoa_khac_phien(s):
        for p in ("p1", "p2"): s.lan(("tool_use", cap("a", "XP-02", ghi_chu=p)), HET, phien=p)
        s.assertEqual(s.viec("XP-02")["ghi_chu"], ["p1", "p2"])
    def test_doi_qua_doi_lai_khong_bi_nuot(s):
        """Khóa theo id lệnh, không theo nội dung: mở lại rồi đóng lại là hai lần đổi thật."""
        s.lan(("tool_use", cap("a", "XP-02", "xong")), ("tool_use", cap("b", "XP-02", "mo")), ("tool_use", cap("c", "XP-02", "xong")), HET); s.assertEqual(s.viec("XP-02")["trang_thai"], "xong")
    def test_khoa_thieu_hay_dung_lai(s):
        with s.assertRaises(ValueError): s.so.cap_nhat_viec("XP-02", "xong", None, khoa="")
        s.so.cap_nhat_viec("XP-02", "xong", None, khoa="k")
        with s.assertRaises(ValueError): s.so.cap_nhat_viec("XP-03", "xong", None, khoa="k")
        s.assertEqual(s.viec("XP-03")["trang_thai"], "cho-duyet")
    def test_moi_lenh_ghi_deu_doi_khoa(s):
        for t in cong_cu.TOOL: s.assertEqual("khoa" in getattr(so_viec.SoViec, t).__code__.co_varnames[:getattr(so_viec.SoViec, t).__code__.co_argcount], t in cong_cu.GHI, t)
    def test_ghi_cung_luc_khong_mat(s):
        ds = [threading.Thread(target=s.so.cap_nhat_viec, args=("XP-02", None, str(i), f"k{i}")) for i in range(20)]; [t.start() for t in ds]; [t.join() for t in ds]; s.assertEqual(len(s.viec("XP-02")["ghi_chu"]), 20)
    def test_lenh_ghi_rong(s): s.assertEqual(s.kq(s.lan(("tool_use", cap("a", "XP-02")), HET))[0][2]["loi"][0]["loai"], "thieu"); s.assertEqual(s.so.doc()["khoa"], {})
    def test_trung_tieu_de(s): (_, l, t), = s.kq(s.lan(("tool_use", tao("a", "miệng nhân vật CHƯA khớp lời nói")), HET, loai="bao-loi")); s.assertTrue(l and "XP-01" in t["lam_tiep"]); s.assertEqual(len(s.so.doc()["viec"]), 48)
    def test_chi_dua_tool_can(s):
        for loai, co in cong_cu.BO.items():
            s.lan(HET, loai=loai); s.assertEqual([t["name"] for t in s.g.nhan[0]["tools"]], list(co))
        s.assertFalse(set(cong_cu.BO["tra-cuu"]) & cong_cu.GHI)
    def test_tool_ngoai_bo_khong_chay(s): (_, l, _), = s.kq(s.lan(("tool_use", cap("a", "XP-02", "xong")), HET, loai="tra-cuu")); s.assertTrue(l); s.assertEqual(s.viec("XP-02")["trang_thai"], "mo")


class Muc7(Nen):
    """auto hoặc none, tool nào cũng strict."""
    def test_auto_va_strict(s):
        for m in ("claude-opus-5-5", "claude-sonnet-5-5"):
            s.lan(("tool_use", tim()), HET, model=m)
            for y in s.g.nhan: s.assertEqual((y["model"], y["tool_choice"]), (m, {"type": "auto"})); s.assertTrue(y["tools"] and all(t["strict"] is True for t in y["tools"]))
    def test_luot_cuoi_la_none(s):
        r = s.lan(("tool_use", tim()), HET, luot=2); s.assertEqual([y["tool_choice"]["type"] for y in s.g.nhan], ["auto", "none"]); s.assertEqual(r["trang_thai"], "het_luot_tra_cuu"); s.assertTrue(s.g.nhan[1]["tools"])
        s.assertEqual([k["type"] for k in s.g.nhan[1]["messages"][-1]["content"]], ["tool_result", "text"]); s.lan(("tool_use", tim()), HET, luot=3); s.assertEqual(len(s.g.nhan[1]["messages"][-1]["content"]), 1)
    def test_nhac_khi_chi_co_mot_luot(s): s.lan(HET, ("tool_use", tim()), HET, luot=1, phai_goi=True); s.assertEqual([y["tool_choice"]["type"] for y in s.g.nhan], ["none", "auto", "none"])
    def test_phan_hoi_hong_khong_an_luot(s):
        """Trước lượt none lúc nào cũng phải có lời báo hết lượt, kể cả khi có phản hồi bị cắt chen vào."""
        for pha in ([("max_tokens",), ("tool_use", tim()), HET], [("tool_use", tim()), ("max_tokens",), HET], [("tool_use", tim()), ("schema_enforcement_failed",), ("max_tokens",), HET]):
            r = s.lan(*pha, luot=2); s.assertEqual(r["trang_thai"], "het_luot_tra_cuu"); y = [y for y in s.g.nhan if y["tool_choice"]["type"] == "none"]; s.assertTrue(y and all("Hết lượt tra cứu" in str(x["messages"][-1]) for x in y))
    def test_khong_goi_thi_nhac_mot_lan(s):
        r = s.lan(HET, ("tool_use", cap("a", "XP-02", "xong")), HET, phai_goi=True); s.assertEqual(s.viec("XP-02")["trang_thai"], "xong"); s.assertIn("cap_nhat_viec", s.g.nhan[1]["messages"][-1]["content"]); s.assertTrue(all(y["tool_choice"] == {"type": "auto"} for y in s.g.nhan))
        s.lan(HET, HET, phai_goi=True); s.assertEqual(len(s.g.nhan), 2); s.lan(HET); s.assertEqual(len(s.g.nhan), 1)
    def test_nhac_o_luot_cuoi_van_goi_duoc(s):
        """Hỏng thật ở nhat-ky/lan-1: mô hình không gọi gì, mà lượt sau đã là none."""
        r = s.lan(HET, ("tool_use", tim()), HET, luot=2, phai_goi=True); s.assertEqual([y["tool_choice"]["type"] for y in s.g.nhan], ["auto", "auto", "none"]); s.assertEqual(r["trang_thai"], "het_luot_tra_cuu")
        s.lan(("max_tokens",), HET, ("tool_use", tim()), HET, luot=2, phai_goi=True); i = next(i for i, y in enumerate(s.g.nhan) if "Chưa có tool nào" in str(y["messages"][-1])); s.assertEqual(s.g.nhan[i]["tool_choice"]["type"], "auto")
        s.assertEqual(s.lan(HET, HET, phai_goi=True)["trang_thai"], "khong_goi_tool")
    def test_nhac_khi_phan_hoi_rong(s): s.lan(("end_turn",), HET, phai_goi=True); s.assertEqual([m["role"] for m in s.g.nhan[1]["messages"]], ["user", "user"])
    def test_schema_strict(s):
        t = cong_cu.strict(cong_cu.TOOL["tim_viec"]); p = t["input_schema"]["properties"]; s.assertEqual(p["tap"]["anyOf"], [{"type": "integer"}, {"type": "null"}]); s.assertIn("nhỏ nhất 1, lớn nhất 99", p["tap"]["description"]); s.assertIn("minimum", cong_cu.TOOL["tim_viec"]["input_schema"]["properties"]["tap"]["anyOf"][0])
        for hong in ({"oneOf": []}, {"type": "string", "nullable": True}):
            x = copy.deepcopy(cong_cu.TOOL["xem_viec"]); x["input_schema"]["properties"]["ma"] = hong
            with s.assertRaises(ValueError): cong_cu.strict(x)
        for doi in ({"additionalProperties": True}, {"required": ["ma"]}):
            x = copy.deepcopy(cong_cu.TOOL["xem_viec"]); x["input_schema"] |= doi
            with s.assertRaises(ValueError): cong_cu.strict(x)
    def test_host_van_kiem_dieu_strict_khong_ep(s): s.assertTrue(s.kq(s.lan(("tool_use", tim(tap=100)), HET))[0][1])


class DongThe(Nen):
    """Đối chứng: API đóng thế phải bắt được yêu cầu sai, không thì các ca trên xanh cũng vô nghĩa."""
    def yc(s, **k): return H.Host(None, s.so, "tra-cuu").yeu_cau([{"role": "user", "content": "x"}]) | k
    def test_dung_thi_qua(s): s.assertIsNone(soat_api(s.yc()))
    def test_ep_goi_bi_400(s):
        for m in TU_CHOI_EP:
            for tc in ({"type": "any"}, {"type": "tool", "name": "tim_viec"}):
                with Gia() as g, s.assertRaises(anthropic.BadRequestError) as e: anthropic.Anthropic(base_url=g.url, api_key="khong-dung", max_retries=0).messages.create(**s.yc(model=m, tool_choice=tc))
                s.assertIn("not supported for this model", str(e.exception))
        s.assertIsNone(soat_api(s.yc(model="claude-opus-5", tool_choice={"type": "any"})))
    def test_ket_qua_sai(s):
        a = {"role": "assistant", "content": [xem("a", "XP-01"), xem("b", "XP-02")]}; r = lambda i: {"type": "tool_result", "tool_use_id": i, "content": "{}"}; u = lambda *k: {"role": "user", "content": list(k)}
        for ten, sau in {"thiếu một": [u(r("a"))], "tách hai tin": [u(r("a")), u(r("b"))], "sai id": [u(r("a"), r("c"))], "chữ đứng trước": [u(chu("x"), r("a"), r("b"))], "không trả": [u(chu("x"))], "trùng": [u(r("a"), r("b"), r("b"))], "dứt ở tool_use": []}.items():
            with s.subTest(ten): s.assertIsNotNone(soat_api(s.yc(messages=[{"role": "user", "content": "x"}, a, *sau])))
        s.assertIsNone(soat_api(s.yc(messages=[{"role": "user", "content": "x"}, a, u(r("b"), r("a"), chu("x"))]))); s.assertIsNotNone(soat_api(s.yc(messages=[u(r("z"))])))
    def test_schema_sai(s):
        y = s.yc(); y["tools"][0]["input_schema"]["properties"]["tap"]["anyOf"][0]["minimum"] = 1; s.assertIsNotNone(soat_api(y)); y = s.yc(); y["tools"][0]["input_schema"]["additionalProperties"] = True; s.assertIsNotNone(soat_api(y))


if __name__ == "__main__": unittest.main()
