"""Bài thử: làm hỏng sổ quyết định hay bản gộp đủ kiểu, xem có bị bắt không. Không gọi mô hình."""
import copy, json, shutil, sys, tempfile, unittest
from pathlib import Path
import doi_chieu as D
SO = json.loads(D.doc(D.SO)); TIM = None
def dem_tim(goc=D.GOC, that=D.tim):
    global TIM
    if goc != D.GOC: return that(goc)
    TIM = TIM or that(goc); return dict(TIM)
D.tim = dem_tim      # dò mâu thuẫn một lần rồi dùng lại


class So(unittest.TestCase):
    def sai(s, chu, f): h = copy.deepcopy(SO); f(h, h["mau_thuan"]); s.assertIn(chu, "\n".join(D.kiem_so(h)[0]) or "KHÔNG BÁO GÌ")
    def test_so_that_dat(s): s.assertEqual(D.kiem_so(SO)[0], [])
    def test_mot_nguoi_tich_hop(s):
        for v in ("", "  ", None, ["a", "b"], "an và bình", "an, bình", "an/bình", "pthanhle0603-tech + Claude", "An and Bình", "review-api "):
            with s.subTest(v): s.sai("đúng một người", lambda h, m: h.update(nguoi_tich_hop=v))
    def test_nguoi_tich_hop_la_mot_ben(s): [s.sai("một trong các phiên", lambda h, m: h.update(nguoi_tich_hop=v)) for v in ("review-api", "Review-API")]
    def test_nguoi_tich_hop_la_may(s): [s.sai("không phải người", lambda h, m: h.update(nguoi_tich_hop=v)) for v in ("Claude", "claude-sonnet-5-6", "de16bcbe-a5af-442a-861e-cdc504528601")]
    def test_xac_nhan(s):
        tot = {"nguoi": SO["nguoi_tich_hop"], "luc": "2027-01-02 10:00", "loi": "đồng ý"}; h = copy.deepcopy(SO); h["xac_nhan"] = tot; s.assertEqual(D.kiem_so(h)[0], [])
        for doi in ({"nguoi": "claude"}, {"loi": " "}, {"luc": ""}):
            with s.subTest(doi): s.sai("do chính người tích hợp", lambda h, m: h.update(xac_nhan={**tot, **doi}))
    def test_bo_sot_mau_thuan(s): s.sai("chưa quyết: đề xuất 10", lambda h, m: m.pop(1))
    def test_quyet_cho_khong_co(s): s.sai("không có mâu thuẫn: đề xuất 9", lambda h, m: m.append({**copy.deepcopy(m[0]), "id": "thua", "de_xuat": 9}))
    def test_quyet_hai_lan(s): s.sai("quyết hai lần", lambda h, m: m.append(copy.deepcopy(m[0])))
    def test_bo_sot_mot_ben(s): s.sai("bỏ sót một bên máy đã tìm ra: test", lambda h, m: m[1].update(hai_ben=[b for b in m[1]["hai_ben"] if b["ben"] != "test"]))
    def test_trich_ben_sai(s):
        for doi in ({"dong": 1}, {"dong": 0}, {"dong": 9999}, {"nguyen_van": "bịa"}):
            with s.subTest(doi): s.sai("không có câu đã trích", lambda h, m: m[0]["hai_ben"][0].update(doi))
    def test_khong_xet_mot_ben(s): s.sai("cả hai bên", lambda h, m: m[1].update(phuong_an=["de-xuat-10", "cung-hien"])); s.sai("cả hai bên", lambda h, m: m[2].update(phuong_an=["giu-nguyen", "chi-giu-truoc-loi-thoai"]))
    def test_chon_ngoai_danh_sach(s): s.sai("chọn một trong số đó", lambda h, m: m[0].update(chon="chi-giu-truoc-loi-thoai"))
    def test_khong_ly_do(s): s.sai("chưa ghi lý do", lambda h, m: m[0].update(ly_do="nghe hợp lý hơn"))
    def test_khong_noi_vi_sao_bo(s): s.sai("vì sao bỏ de-xuat-5", lambda h, m: m[2]["vi_sao_bo"].pop("de-xuat-5"))
    def test_chon_phuong_an_truot(s):
        s.sai("được chọn trượt bằng chứng 1", lambda h, m: m[1].update(chon="giu-nguyen", vi_sao_bo=dict.fromkeys(("de-xuat-10", "cung-hien"), "hai bên kia đông hơn nên theo số đông")))
        s.sai("được chọn trượt bằng chứng 2", lambda h, m: m[1].update(chon="de-xuat-10", vi_sao_bo=dict.fromkeys(("giu-nguyen", "cung-hien"), "review nói sao thì làm đúng như vậy")))
    def test_bo_ma_khong_co_bang_chung(s): s.sai("bỏ giu-nguyen mà không bằng chứng nào loại được", lambda h, m: m[0]["bang_chung"].pop(0)); s.sai("bỏ giu-nguyen", lambda h, m: m[0].update(bang_chung=[]))
    def test_lay_loi_mot_ben_lam_can_cu(s):
        for t, d in (("thu/test_api.py", 89), ("API.md", 79), ("REVIEW-API.md", 133), ("ma/soat.py", 6)):
            with s.subTest(t): s.sai("là lời của một bên", lambda h, m: m[0]["bang_chung"][0].update(can_cu={"loai": "quy-uoc", "tep": t, "dong": d, "nguyen_van": D.doc(D.GOC / t).splitlines()[d - 1].strip()}))
    def test_duong_vong_toi_loi_mot_ben(s):
        s.sai("không nằm thẳng trong quy-uoc/", lambda h, m: m[0]["bang_chung"][0].update(can_cu={"loai": "quy-uoc", "tep": "quy-uoc/../API.md", "dong": 93, "nguyen_van": D.doc(D.GOC / "API.md").splitlines()[92].strip()}))
        s.sai("trỏ về chính kho này", lambda h, m: m[2]["bang_chung"][0]["can_cu"].update(url="https://github.com/pthanhle0603-tech/Movie-AI/blob/main/bai-tap/M01/du-an/REVIEW-API.md"))
    def test_can_cu_bia(s):
        for doi in ({"dong": 9}, {"dong": 999}, {"nguyen_van": "Đếm cả dấu xuống dòng."}, {"tep": "quy-uoc/khac.md"}):
            with s.subTest(doi): s.sai("không có câu đã trích", lambda h, m: m[0]["bang_chung"][0]["can_cu"].update(doi))
        for doi in ({"url": "nghe nói"}, {"nguyen_van": "ngắn"}, {"ngay_doc": "hôm qua"}): s.sai("nguồn ngoài thiếu", lambda h, m: m[2]["bang_chung"][0]["can_cu"].update(doi))
        s.sai("không nói đo thế nào", lambda h, m: m[1]["bang_chung"][0]["can_cu"].update(cach_do="đã đo")); s.sai("không có loại căn cứ", lambda h, m: m[0]["bang_chung"][0].update(can_cu={"loai": "biểu quyết"}))
    def test_bang_chung_khong_goi_ham(s): s.sai("không gọi soat.doc_khong_kip", lambda h, m: m[0]["bang_chung"][1].update(ca=">>> 1\n1\n"))


class Tim(unittest.TestCase):
    def test_du_ba_cho(s): s.assertEqual({k: v for k, v in D.tim().items() if v}, {4: ["tai-lieu"], 5: ["test"], 10: ["test", "tai-lieu"]})
    def ban(s, tep, cu, moi):
        t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.addCleanup(t.cleanup); g = Path(t.name).resolve() / "g"; shutil.copytree(D.GOC, g, ignore=shutil.ignore_patterns("__pycache__")); D.va(g, [(tep, cu, moi)]); return g
    def test_de_xuat_moi_chua_co_ban_va(s):
        with s.assertRaisesRegex(ValueError, "chưa có bản vá"): D.tim(s.ban("REVIEW-API.md", "## 12. ", "## 13. "))
    def test_ban_va_khong_doi_gi(s):
        cu = D.DE_XUAT[9]; s.addCleanup(D.DE_XUAT.__setitem__, 9, cu); D.DE_XUAT[9] = [("ma/gio.py", "    nguyen, le =", "    nguyen,  le =")]
        with s.assertRaisesRegex(ValueError, "không làm đổi ví dụ"): D.tim(s.ban("REVIEW-API.md", "# Review API", "# Review"))
    def test_cho_va_khong_con(s):
        with s.assertRaisesRegex(ValueError, "xuất hiện 0 lần"): D.Ban([("ma/gio.py", "không có", "x")]).__enter__()


class Gop(unittest.TestCase):
    def gop(s, *sua): t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.addCleanup(t.cleanup); g = Path(t.name).resolve() / "g"; shutil.copytree(D.GOP, g, ignore=shutil.ignore_patterns("__pycache__")); D.va(g, sua); return g
    def test_ban_gop_that_dat(s): s.assertEqual(D.kiem_gop(SO), [])
    def test_lam_hon_dieu_da_quyet(s): s.assertIn("ma/gio.py: bản gộp khác", "\n".join(D.kiem_gop(SO, gop=s.gop(("ma/gio.py", "nguyen, le =", "nguyen,  le ="))))); g = s.gop(); (g / "ma/them.py").write_text("X = 1\n", encoding="utf-8"); s.assertIn("ma/them.py: bản gộp khác", "\n".join(D.kiem_gop(SO, gop=g)))
    def test_sua_len_tep_cua_cac_ben(s):
        """Sửa bài thử, tài liệu, bản review ngoài sổ, dù ba bài kiểm vẫn đạt."""
        for tep, cu in (("API.md", "Hàm không kiểm tra số âm."), ("thu/test_api.py", '    def test_rong(self):\n        self.assertEqual(vtt.xuat([]), "WEBVTT\\n\\n")\n')):
            with s.subTest(tep): s.assertEqual(D.kiem_gop(SO, gop=s.gop((tep, cu, ""))), [f"{tep}: bản gộp khác với quyết định trong sổ"])
        g = s.gop(); (g / "REVIEW-API.md").write_text("Không có phát hiện nào.\n", encoding="utf-8"); s.assertEqual(D.kiem_gop(SO, gop=g), ["REVIEW-API.md: bản gộp khác với quyết định trong sổ"])
    def test_so_lach_sang_sua_ma(s): h = copy.deepcopy(SO); h["mau_thuan"][0]["sua_theo"].append(["ma/gio.py", "3600", "3601"]); s.assertIn("chỉ được sửa bài thử và tài liệu", D.kiem_gop(h)[0])
    def test_sua_quy_uoc_cho_khop(s): s.assertIn("quy-uoc/toc-do-doc.md: bản gộp khác", "\n".join(D.kiem_gop(SO, gop=s.gop(("quy-uoc/toc-do-doc.md", "không gồm dấu xuống dòng", "gồm dấu xuống dòng")))))
    def test_tai_lieu_con_noi_kieu_cu(s): s.assertIn("CHƯA ĐẠT tai-lieu", "\n".join(D.kiem_gop(SO, gop=s.gop(("API.md", ">>> chong_nhau(cau)\n[2, 3]", ">>> chong_nhau(cau)\n[2]")))))
    def test_quyet_dinh_khong_duoc_khoa(s):
        g = s.gop(("thu/test_api.py", "        self.assertEqual(chong_nhau([c(0, 10), c(1, 2), c(3, 4)]), [2, 3])\n", ""), ("thu/test_api.py", "        self.assertEqual(chong_nhau([c(100, 101), c(0, 1), c(2, 3)]), [])\n", "")); s.assertIn("chong-cau-truoc-nua: quay lại giu-nguyen mà bài thử sau gộp vẫn xanh", "\n".join(D.kiem_gop(SO, gop=g)))
    def test_bai_thu_cu_con_bat_loi(s):
        """Người tích hợp không được làm yếu bài thử: mọi lỗi cấy của M01 còn cấy được vào mã mới thì vẫn phải bị bắt."""
        import cham as C; bang = {}
        for t, x in C.HONG.items():
            try:
                with D.Ban(x, D.GOP): bang[t] = x
            except ValueError: pass      # dòng mã đó đã đổi khi gộp
        s.assertGreaterEqual(len(bang), 15); s.assertEqual([t for t, x in C.doi(D.GOP, "test", D.VAI["test"], bang).items() if not x], [])
    def test_trang_khop_so(s): s.assertEqual(D.doc(D.O / "QUYET-DINH.md"), D.trang(SO, D.kiem_so(SO)[1])); h = copy.deepcopy(SO); h["xac_nhan"] = None; s.assertIn("Chưa xác nhận", D.trang(h, D.chay_bang(h)))


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); unittest.main()
