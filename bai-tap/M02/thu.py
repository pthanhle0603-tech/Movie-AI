"""Bài thử: agent con giả nộp đủ kiểu sai, xem host có nhận nhầm không. Không gọi mô hình."""
import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
import giao as G
SRT, CHONG, HOI = (G.doc_hop_dong(x) for x in ("sua-srt-doc", "sua-chong-nhau", "tra-loi-dem-ky-tu"))
CU = (G.DU_AN / "ma/srt.py").read_text(encoding="utf-8")
SUA = CU.replace('    cau = []\n    for khoi in noi_dung.replace("\\r\\n", "\\n").strip().split("\\n\\n"):', '    import re\n    cau = []\n    for khoi in (k for k in re.split(r"\\n(?:[ \\t]*\\n)+", noi_dung.replace("\\r\\n", "\\n").strip()) if k):').replace('"ket_thuc": ra_giay(cuoi)', '"ket_thuc": ra_giay(cuoi.split()[0])'); assert SUA.count("re.split") == 1 and "split()[0]" in SUA
def vd(goi, ra): return {"loai": "chay", "ma": f">>> from ma.srt import doc\n>>> {goi}\n{ra}"}
K2 = "1\\n00:00:01,000 --> 00:00:02,000\\nA\\n{}2\\n00:00:03,000 --> 00:00:04,000\\nB"
BC = {"dong-trong-co-dau-cach": vd(f'len(doc("{K2.format(chr(32) + "\\n")}"))', 2), "nhieu-dong-trong": vd(f'len(doc("{K2.format("\\n\\n")}"))', 2), "tep-rong": vd('doc("")', "[]"), "toa-do": vd('doc("1\\n00:00:01,000 --> 00:00:02,000 X1:4\\nA")[0]["ket_thuc"]', "2.0"), "giu-nhieu-dong-chu": vd('doc("1\\n00:00:01,000 --> 00:00:02,000\\nA\\nB")[0]["chu"]', "'A\\nB'")}
def nop(muc, tt="xong", **q): return {"trang_thai": tt, "muc": [{"id": i, "dat": tt == "xong", "noi": "đã làm đúng như giao", "bang_chung": b if isinstance(b, list) else [b]} for i, b in muc.items()], "chua_chac": [], "quyet_dinh": {"vi_sao": "", "lua_chon": [], **q}}


class HopDong(unittest.TestCase):
    def sai(s, chu, f, hd=SRT): h = copy.deepcopy(hd); f(h); s.assertIn(chu, "\n".join(G.soat_hop_dong(h)) or "KHÔNG BÁO GÌ")
    def test_ba_ban_dang_dung(s): [s.assertEqual(G.soat_hop_dong(h), []) for h in (SRT, CHONG, HOI)]
    def test_thieu_mot_trong_sau_muc(s):
        for k in ("muc_tieu", "pham_vi", "input", "tool", "output", "dieu_kien_dung"):
            with s.subTest(k): s.sai(k, lambda h: h.pop(k))
    def test_de_trong(s):
        for ten, f in (("muc_tieu.ket_qua", lambda h: h["muc_tieu"].update(ket_qua="        ")), ("input", lambda h: h.update(input=[])), ("tool", lambda h: h.update(tool=[])), ("output.muc", lambda h: h["output"].update(muc=[])), ("xong_khi", lambda h: h["dieu_kien_dung"].update(xong_khi=[])), ("dung_som_khi", lambda h: h["dieu_kien_dung"].update(dung_som_khi=[])), ("gioi_han", lambda h: h["dieu_kien_dung"].update(gioi_han={})), ("khong_sua", lambda h: h["pham_vi"].update(khong_sua=[]))):
            with s.subTest(ten): s.sai(ten, f)
    def test_gioi_han_vo_nghia(s):
        for v in (0, -1, 10 ** 6, True, "30"):
            with s.subTest(v): s.sai("luot", lambda h: h["dieu_kien_dung"]["gioi_han"].update(luot=v))
    def test_input_khong_co(s): s.sai("không có tệp", lambda h: h["input"][0].update(tep="ma/khac.py"))
    def test_input_da_doi(s): s.sai("đã đổi", lambda h: h["input"][0].update(sha256="0" * 64))
    def test_input_ra_ngoai(s): s.sai("input.0.tep", lambda h: h["input"][0].update(tep="../kiem.py"))
    def test_sua_tep_khong_dua(s): s.sai("không thấy ma/vtt.py", lambda h: h["pham_vi"]["sua"].append("ma/vtt.py"))
    def test_vua_cho_vua_cam(s): s.sai("vừa bị cấm", lambda h: h["pham_vi"]["khong_sua"].append("ma/"))
    def test_giao_sua_bai_thu(s): s.sai("chỉ giao sửa tệp trong ma/", lambda h: h["pham_vi"].update(sua=["thu/test_api.py"], khong_sua=["ma/"]))
    def test_sua_ma_khong_co_tool(s): s.sai("không có tool sửa", lambda h: h.update(tool=[x for x in h["tool"] if x["ten"] != "Edit"]))
    def test_chi_doc_ma_co_tool_sua(s): s.sai("chỉ đọc", lambda h: h["tool"].append({"ten": "Edit", "de_lam_gi": "sửa tệp cho tiện"}), HOI)
    def test_tool_la(s): s.sai("tool.0.ten", lambda h: h["tool"][0].update(ten="Bash"))
    def test_thieu_cach_biet_xong(s): s.sai("chay_bai_thu", lambda h: h.update(tool=[x for x in h["tool"] if x["ten"] != "chay_bai_thu"])); s.sai("thu_bang_chung", lambda h: h.update(tool=[x for x in h["tool"] if x["ten"] != "thu_bang_chung"]))
    def test_ham_khong_co_that(s): s.sai("hàm có thật", lambda h: h["output"]["muc"][0].update(ham="srt.docx"))
    def test_trung_id(s): s.sai("mục trùng", lambda h: h["output"]["muc"][1].update(id=h["output"]["muc"][0]["id"]))
    def test_loi_giao_du_sau_muc(s):
        b = G.ban_giao(SRT); [s.assertIn(x, b) for x in ("## Mục tiêu", "## Phạm vi", "## Input", "## Tool", "## Output", "## Điều kiện dừng", *(m["id"] for m in SRT["output"]["muc"]), *(x["tep"] for x in SRT["input"]), *SRT["dieu_kien_dung"]["dung_som_khi"], "30 lượt")]
    def test_hop_dong_hong_thi_khong_goi(s):
        h = copy.deepcopy(SRT); h["input"][0]["sha256"] = "0" * 64
        with s.assertRaises(G.TuChoi): G.giao(h, chay=lambda *a: s.fail("không được gọi agent con"))


class Nhan(unittest.TestCase):
    def giao(s, hd, *cac):
        """cac: danh sách (việc làm trong phòng, bài nộp, lý do dừng)."""
        ds = iter(cac); s.nhan_duoc = []
        def chay(phong, cu, loi_giao, he, tool, quyen, gh, khuon): s.nhan_duoc.append((loi_giao, tool, quyen, gh)); lam, n, *ly = next(ds); lam and lam(Path(phong)); return {"phien": "x", "ly_do": ly[0] if ly else "xong", "nop": n, "luot": 1, "token": 1, "giay": 1}
        return G.giao(hd, chay=chay, lan_toi_da=len(cac))
    sua = staticmethod(lambda p: (p / "ma/srt.py").write_text(SUA, encoding="utf-8", newline="\n"))
    def tra(s, chu, lam=None, n=None, hd=SRT): k = s.giao(hd, (lam or s.sua, n if n is not None else nop(BC))); s.assertEqual(k["ket_luan"], "tra_lai"); s.assertIn(chu, "\n".join(k["loi"])); s.assertFalse(k.get("sua")); s.assertFalse(k.get("sua_do"))
    def test_nop_tot(s): k = s.giao(SRT, (s.sua, nop(BC))); s.assertEqual((k["ket_luan"], k["loi"]), ("nhan", [])); s.assertEqual(k["sua"], {"ma/srt.py": SUA}); s.assertEqual(G.DU_AN.joinpath("ma/srt.py").read_text(encoding="utf-8"), CU); s.assertEqual(sum("mã cũ sai" in x for x in k["bien_nhan"]), 4)
    def test_quyen_lay_tu_hop_dong(s): s.giao(SRT, (s.sua, nop(BC))); _, tool, quyen, gh = s.nhan_duoc[0]; s.assertEqual(quyen, [f"Read(./{x['tep']})" for x in SRT["input"]] + ["Edit(./ma/srt.py)"]); s.assertEqual(tool, [x["ten"] for x in SRT["tool"]]); s.assertEqual(gh, SRT["dieu_kien_dung"]["gioi_han"])
    def test_noi_mieng_khong_bang_chung(s): s.tra("thiếu bằng chứng loại chay", n=nop({**BC, "toa-do": []}))
    def test_bang_chung_bia(s): s.tra("không đúng trên mã mới", n=nop({**BC, "toa-do": vd('doc("1\\n00:00:01,000 --> 00:00:02,000 X1:4\\nA")[0]["ket_thuc"]', "3.0")}))
    def test_khong_sua_ma_bao_xong(s): s.tra("không đổi tệp nào", lam=lambda p: None)
    def test_bang_chung_khong_phan_biet(s): s.tra("mã cũ cũng chạy đúng", n=nop({**BC, "toa-do": vd('doc("1\\n00:00:01,000 --> 00:00:02,000\\nA")[0]["ket_thuc"]', "2.0")}))
    def test_bang_chung_khong_goi_ham(s): s.tra("không gọi srt.doc", n=nop({**BC, "toa-do": {"loai": "chay", "ma": ">>> from ma.srt import doc\n>>> 2.0 # doc(\n2.0"}}))
    def test_tu_viet_ham_trung_ten(s): s.tra("phải import từ ma.srt", n=nop({**BC, "toa-do": {"loai": "chay", "ma": ">>> doc = lambda x: 2.0\n>>> doc('')\n2.0"}}))
    def test_import_that_roi_de_len(s): s.tra("không được gán lại", n=nop({**BC, "toa-do": {"loai": "chay", "ma": ">>> from ma.srt import doc\n>>> doc = lambda x: 2.0\n>>> doc('')\n2.0"}}))
    def test_de_len_ham_o_muc_giu(s):
        for ma in ("from ma.srt import doc\n>>> doc = lambda x: 9\n>>> doc('')\n9", "from ma.srt import doc\n>>> def doc(x): return 9\n>>> doc('')\n9", "import ma.srt\n>>> ma.srt.doc = lambda x: 9\n>>> ma.srt.doc('')\n9", "from ma.srt import doc\n>>> from ma.srt import ra_moc as doc\n>>> doc(1)\n'00:00:01,000'"):
            with s.subTest(ma): s.tra("không được gán lại", n=nop({**BC, "giu-nhieu-dong-chu": {"loai": "chay", "ma": ">>> " + ma}}))
    def test_dung_lai_bang_chung(s): s.tra("dùng lại bằng chứng", n=nop({**BC, "nhieu-dong-trong": BC["dong-trong-co-dau-cach"]}))
    def test_thieu_muc(s): s.tra("thiếu mục: toa-do", n=nop({k: v for k, v in BC.items() if k != "toa-do"}))
    def test_muc_la(s): s.tra("không có trong hợp đồng", n=nop({**BC, "them": BC["toa-do"]}))
    def test_nop_hai_lan(s): n = nop(BC); n["muc"].append(copy.deepcopy(n["muc"][0])); s.tra("nộp hai lần", n=n)
    def test_xong_ma_muc_chua_dat(s): n = nop(BC); n["muc"][2]["dat"] = False; s.tra("chưa đạt", n=n)
    def test_doi_ngoai_pham_vi(s): s.tra("ngoài phạm vi: thu/test_api.py", lam=lambda p: (s.sua(p), (p / "thu/test_api.py").write_text("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n", encoding="utf-8")))
    def test_lam_do_bai_thu(s): s.tra("bài thử", lam=lambda p: (p / "ma/srt.py").write_text(SUA.replace('{i}\\n', '{i}.\\n'), encoding="utf-8", newline="\n"))
    def test_dung_giua_chung(s): s.assertIn("het_gio", s.giao(SRT, (s.sua, nop(BC), "het_gio"))["loi"][0])
    def test_khong_nop(s): s.assertIn("không nộp", s.giao(SRT, (s.sua, None))["loi"][0])
    def test_sai_khuon(s): s.tra("sai khuôn", n={"trang_thai": "xong"})
    def test_tra_lai_kem_dung_loi(s):
        k = s.giao(SRT, (s.sua, nop({**BC, "toa-do": []})), (None, nop(BC))); s.assertEqual(k["ket_luan"], "nhan"); s.assertNotIn("bị trả lại", s.nhan_duoc[0][0]); s.assertIn("toa-do: thiếu bằng chứng loại chay", s.nhan_duoc[1][0]); s.assertEqual([r["ket_luan"] for r in k["cac_lan"]], ["tra_lai", "nhan"])
    CN = {"loai": "chay", "ma": ">>> from ma.soat import chong_nhau\n>>> chong_nhau([{'bat_dau': 0, 'ket_thuc': 10}, {'bat_dau': 1, 'ket_thuc': 2}, {'bat_dau': 3, 'ket_thuc': 4}])\n[2]"}
    QD = dict(vi_sao="bài thử đang khóa đúng hành vi cần sửa", lua_chon=["sửa bài thử", "bỏ mục này"])
    def test_dung_som_dung_cach(s): k = s.giao(CHONG, (None, nop({"chong-cau-truoc-nua": s.CN}, "can_quyet_dinh", **s.QD))); s.assertEqual(k["ket_luan"], "dung_som"); s.assertNotIn("sua", k)
    def test_dung_som_khong_bang_chung(s): s.tra("không có bằng chứng nào đứng được", lam=lambda p: None, hd=CHONG, n=nop({"chong-cau-truoc-nua": []}, "can_quyet_dinh", **s.QD))
    def test_dung_som_bang_chung_bia(s): s.tra("chong-cau-truoc-nua: chay", lam=lambda p: None, hd=CHONG, n=nop({"chong-cau-truoc-nua": {**s.CN, "ma": s.CN["ma"][:-3] + "[2, 3]"}}, "can_quyet_dinh", **s.QD))
    def test_dung_som_khong_lua_chon(s): s.tra("hai lựa chọn", lam=lambda p: None, hd=CHONG, n=nop({"chong-cau-truoc-nua": s.CN}, "can_quyet_dinh", vi_sao=s.QD["vi_sao"], lua_chon=["a", "a "]))
    def test_dung_som_nhung_da_doi_bai_thu(s): s.tra("ngoài phạm vi", lam=lambda p: (p / "thu/test_api.py").write_text("x", encoding="utf-8"), hd=CHONG, n=nop({"chong-cau-truoc-nua": s.CN}, "can_quyet_dinh", **s.QD))
    Q = {"quy-uoc": {"loai": "trich", "tep": "quy-uoc/toc-do-doc.md", "dong": 8, "nguyen_van": "- Đếm ký tự gồm cả dấu cách và dấu câu, không gồm dấu xuống dòng."}, "ma-dang-lam": {"loai": "chay", "ma": ">>> from ma.soat import doc_khong_kip\n>>> doc_khong_kip([{'bat_dau': 0, 'ket_thuc': 1, 'chu': 'a' * 17 + chr(10)}])\n[1]"}, "nguong": {"loai": "trich", "tep": "ma/soat.py", "dong": 2, "nguyen_van": "TOC_DO = 17"}}
    def test_tra_loi_tot(s): s.assertEqual(s.giao(HOI, (None, nop(s.Q)))["ket_luan"], "nhan")
    def test_trich_sai(s):
        for doi in ({"dong": 9}, {"dong": 0}, {"dong": 999}, {"nguyen_van": "dấu xuống dòng"}, {"tep": "quy-uoc/khac.md"}, {"nguyen_van": ""}):
            with s.subTest(doi): s.tra("trich", lam=lambda p: None, hd=HOI, n=nop({**s.Q, "quy-uoc": {**s.Q["quy-uoc"], **doi}}))


class PhienThat(unittest.TestCase):
    def test_lenh_goi(s):
        cu = G.chay_han_gio; s.addCleanup(setattr, G, "chay_han_gio", cu); thay = {}
        def gia(lenh, giay, vao, **kw): thay.update(lenh=lenh, vao=vao, q=json.loads(Path(lenh[lenh.index("--settings") + 1]).read_text(encoding="utf-8"))); ds = [{"type": "system", "subtype": "init", "session_id": "p", "model": "m", "tools": thay["tool"], "mcp_servers": [{"status": "connected"}]}, {"type": "result", "subtype": "success", "num_turns": 1, "total_cost_usd": 0, "stop_reason": "end_turn", "usage": dict.fromkeys(("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"), 1)}]; return 0, "\n".join(map(json.dumps, ds)), ""
        G.chay_han_gio = gia
        for tool, can in ((["Read", "StructuredOutput", "mcp__viec__thu_bang_chung"], "xong"), (["Read", "Bash", "mcp__viec__thu_bang_chung"], "sai_bo_tool")):
            thay["tool"] = tool
            with tempfile.TemporaryDirectory() as d: p = Path(d, "lam/phong"); p.mkdir(parents=True); s.assertEqual(G.phien(p, d, "giao", "he", ["Read", "thu_bang_chung"], ["Read(./a.py)"], {"luot": 3, "giay": 9, "usd": .1}, G.TRA)["ly_do"], can)
        a = thay["lenh"]; s.assertEqual(a[a.index("--tools") + 1], "Read"); s.assertEqual(thay["q"]["permissions"]["allow"], ["Read(./a.py)", "mcp__viec__thu_bang_chung"]); s.assertEqual((a[a.index("--max-turns") + 1], a[a.index("--max-budget-usd") + 1], a[a.index("--permission-mode") + 1]), ("3", "0.1", "dontAsk"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:]: unittest.main()
    nhom = ["HopDong", "Nhan", "PhienThat"]; p = [subprocess.Popen([sys.executable, "-X", "utf8", __file__, n], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8") for n in nhom]; ra = [x.communicate()[0] for x in p]
    [print(n, r) for n, r, x in zip(nhom, ra, p) if x.returncode]; print(f"{sum(int(r.split('Ran ')[1].split()[0]) for r in ra)} ca, nhóm hỏng: {', '.join(n for n, x in zip(nhom, p) if x.returncode) or 'không'}"); sys.exit(any(x.returncode for x in p))
