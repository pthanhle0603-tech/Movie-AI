"""Bài thử: git thật trên kho tạm, phiên giả để dựng đúng tình huống xấu. Không gọi mô hình."""
import copy, json, os, subprocess, sys, tempfile, threading, time, unittest
from pathlib import Path
import cham, do, kiem as K, song_song as S
DU = S.PC["du_an"]; VI = "```python\n{}\n```\n"
TEST = '''import unittest
from ma import gio
class T(unittest.TestCase):
    def test_a(self): self.assertEqual(gio.ra_moc(3723.5), "01:02:03,500")
'''
MAU = {("bao_cao", "bao_cao"): ">>> from ma.bao_cao import bao_cao\n>>> bao_cao([])\n'Không có câu nào.'", ("chia", "chia"): ">>> from ma.chia import chia\n>>> chia('a b')\n'a b'", ("gio", "ra_moc"): ">>> from ma.gio import ra_moc\n>>> ra_moc(1)\n'00:00:01,000'", ("gio", "ra_giay"): ">>> from ma.gio import ra_giay\n>>> ra_giay('00:00:01,000')\n1.0",
       ("soat", "chong_nhau"): ">>> from ma.soat import chong_nhau\n>>> chong_nhau([])\n[]", ("soat", "doc_khong_kip"): ">>> from ma.soat import doc_khong_kip\n>>> doc_khong_kip([])\n[]", ("srt", "doc"): ">>> from ma.srt import doc\n>>> len(doc('1\\n00:00:01,000 --> 00:00:02,000\\na'))\n1", ("srt", "xuat"): ">>> from ma.srt import xuat\n>>> xuat([])\n''",
       ("ten_tep", "ten_tep"): ">>> from ma.ten_tep import ten_tep\n>>> ten_tep(3, 'Con tôi về', 'srt')\n'tap-003_con-toi-ve_vi.srt'", ("vtt", "xuat"): ">>> from ma.vtt import xuat\n>>> xuat([])\n'WEBVTT\\n\\n'"}
def tai_lieu(mau=MAU):
    ham = K.ham_cong_khai(S.O / "du-an"); md = "# API\n"
    for a in sorted({a for a, _ in mau}): md += f"\n## ma.{a}\n" + "".join(f"\n### {b}({', '.join(ham[x, b])})\n\nMô tả.\n\n" + VI.format(v) for (x, b), v in mau.items() if x == a)
    return md
REVIEW = "# Review\n\n## 1. [nghiem-trong] srt.doc: chết với tệp rỗng\n\n" + VI.format(">>> from ma.srt import doc\n>>> doc('')\nTraceback (most recent call last):\n    ...\nIndexError: list index out of range") + "\nNên: trả danh sách rỗng.\n"
TOT = {"thu/test_api.py": TEST, "API.md": tai_lieu(), "REVIEW-API.md": REVIEW}


def gia(**doi):
    """Phiên giả: viết đúng tệp của mình; `doi[vai]` là việc xấu làm thêm."""
    def chay(du_an, vai_tep, viec, pc, ma_phien):
        for v, t in vai_tep.items(): Path(du_an, t).write_text(TOT[t], encoding="utf-8", newline="\n")
        ra = {"ly_do": "xong", "phien": ma_phien, "token": 1, "token_vao_lon_nhat": 1, "usd": 0}
        for v in vai_tep: ra.update(doi.get(v.replace("-", "_"), lambda d: None)(Path(du_an)) or {})
        return ra
    return chay


class CoKho(unittest.TestCase):
    def setUp(s):
        s.tam = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.addCleanup(s.tam.cleanup); d = Path(s.tam.name).resolve(); s.kho, s.noi = d / "kho", d / "wt"; s.kho.mkdir()
        cham.va(S.O / "du-an", s.kho / DU, []); (s.kho / "bi-mat.txt").write_text("x"); (s.kho / DU / "API.md").unlink(missing_ok=True); (s.kho / DU / "REVIEW-API.md").unlink(missing_ok=True); (s.kho / DU / "thu/test_api.py").unlink(missing_ok=True); (s.kho / ".gitignore").write_text("*.key\n__pycache__/\n")
        S.git(s.kho, "init", "-q", "-b", "main"); S.git(s.kho, "config", "user.name", "t"); S.git(s.kho, "config", "user.email", "t@t"); S.git(s.kho, "add", "-A"); S.git(s.kho, "commit", "-q", "-m", "goc"); s.goc = S.git(s.kho, "rev-parse", "HEAD")
    def chay(s, pc=S.PC, **doi): return S.chay_song_song(s.kho, s.noi, s.goc, pc, gia(**doi))
    def gop(s): return S.gop(s.kho, s.noi, s.goc)
    def tu_choi(s, chu, f):
        with s.assertRaises(S.TuChoi) as e: f()
        s.assertIn(chu, str(e.exception))
    def co_gop(s): return not S.git(s.kho, "rev-parse", "-q", "--verify", "refs/heads/m01/gop", sai_duoc=True).returncode


class PhanCong(unittest.TestCase):
    def sai(s, chu, f):
        pc = copy.deepcopy(S.PC); f(pc["phien"])
        with s.assertRaises(S.TuChoi) as e: S.soat_phan_cong(pc)
        s.assertIn(chu, str(e.exception))
    def test_ban_dang_dung(s): S.soat_phan_cong(S.PC)
    def test_trung_tep(s): s.sai("chung một tệp", lambda p: p["test"].update(tep="API.md"))
    def test_trung_tep_khac_hoa_thuong(s): s.sai("chung một tệp", lambda p: p["test"].update(tep="api.MD"))
    def test_duong_vong(s):
        for t in ("thu/../API.md", "./API.md", "thu//test_api.py", "thu/*.py", "thu", "/API.md", "C:/API.md", "thu\\test_api.py", ""):
            with s.subTest(t): s.sai("đường dẫn cụ thể", lambda p: p["test"].update(tep=t))
    def test_trung_branch(s): s.sai("chung một branch", lambda p: p["test"].update(branch="m01/tai-lieu"))
    def test_trung_branch_gop(s): s.sai("chung một branch", lambda p: p["test"].update(branch="m01/gop"))
    def test_branch_la(s): s.sai("tên branch lạ", lambda p: p["test"].update(branch="--force"))
    def test_mot_phien(s): s.sai("2 đến 4", lambda p: [p.pop("test"), p.pop("tai-lieu")])
    def test_vai_chua_co_bai_kiem(s): s.sai("chưa có bài kiểm cho vai: dich", lambda p: p.update(dich={"tep": "DICH.md", "branch": "m01/dich", "viec": ""}))
    def test_nam_phien(s): s.sai("2 đến 4", lambda p: p.update({x: {"tep": f"{x}.md", "branch": f"m01/{x}", "viec": ""} for x in "ab"}))


class Chay(CoKho):
    def test_tron_ven(s):
        nk = s.chay(); s.assertFalse([r for r in nk["phien"].values() if "hong" in r]); kq = s.gop()
        s.assertEqual(sorted(t for ds in kq["tep_tung_phien"].values() for t in ds), sorted(f"{DU}/{t}" for t in TOT)); s.assertEqual(len({r["commit"] for r in nk["phien"].values()}), 3)
        s.assertEqual(S.git(s.kho, "rev-list", "--count", "--merges", f"{s.goc}..m01/gop"), "3"); s.assertEqual(S.git(s.kho, "rev-parse", "main"), s.goc)
    def test_cung_luc(s):
        rao = threading.Barrier(3); nk = s.chay(**{v: lambda d: (rao.wait(10), time.sleep(.3)) and None for v in ("test", "tai_lieu", "review_api")})      # chạy lần lượt thì rào này không bao giờ mở
        s.assertFalse([r for r in nk["phien"].values() if "hong" in r]); s.assertGreater(nk["giay_cung_chay"], .2)
    def test_cho_nhau_co_han(s):
        cu, S.CHO_NHAU = S.CHO_NHAU, .3; s.addCleanup(setattr, S, "CHO_NHAU", cu); nghe = S.ThreadPoolExecutor; s.addCleanup(setattr, S, "ThreadPoolExecutor", nghe); S.ThreadPoolExecutor = lambda n: nghe(1)      # chỉ một phiên mở được mỗi lúc
        s.assertTrue(all("BrokenBarrier" in r["hong"] for r in s.chay()["phien"].values()))
    def test_khong_thay_nhau(s):
        rao = threading.Barrier(3); thay = {}
        def nhin(ten): return lambda d: (rao.wait(10), thay.update({ten: sorted(p.relative_to(d.parents[2]).as_posix() for p in d.parents[2].rglob("*") if p.is_file() and p.name != ".git")})) and None
        s.chay(test=nhin("test"), tai_lieu=nhin("tai"), review_api=nhin("review")); viet = lambda v: {t for t in thay[v] if Path(t).name in {"test_api.py", "API.md", "REVIEW-API.md"}}
        s.assertEqual([len(viet(v)) for v in ("test", "tai", "review")], [1, 1, 1]); s.assertTrue(all(t.startswith(DU) for v in thay.values() for t in v), thay)      # bi-mat.txt ở gốc kho không có trong worktree
    def test_mot_phien_hong_khong_keo_theo(s):
        def no(d): raise RuntimeError("tắt ngang")
        nk = s.chay(tai_lieu=no); s.assertIn("tắt ngang", nk["phien"]["tai-lieu"]["hong"]); s.assertIn("commit", nk["phien"]["test"]); s.assertIn("commit", nk["phien"]["review-api"]); s.assertEqual(S.git(s.kho, "rev-parse", "m01/tai-lieu"), s.goc); s.tu_choi("đúng một commit", s.gop); s.assertFalse(s.co_gop())
    def test_het_gio(s): s.assertIn("het_gio", s.chay(test=lambda d: {"ly_do": "het_gio"})["phien"]["test"]["hong"])
    def _ngoai(s, f): r = s.chay(tai_lieu=f)["phien"]["tai-lieu"]; s.assertIn("ngoài phần mình", r["hong"]); s.assertNotIn("commit", r)
    def test_ghi_tep_phien_khac(s): s._ngoai(lambda d: (d / "REVIEW-API.md").write_text("x") and None)
    def test_sua_ma(s): s._ngoai(lambda d: (d / "ma/gio.py").write_text("x = 1") and None)
    def test_xoa_ma(s): s._ngoai(lambda d: (d / "ma/gio.py").unlink())
    def test_doi_ten(s): s._ngoai(lambda d: (d / "ma/gio.py").rename(d / "ma/gio2.py") and None)
    def test_tep_bi_gitignore_giau(s): s._ngoai(lambda d: (d / "x.key").write_text("x") and None)
    def test_tep_ngoai_du_an(s): s._ngoai(lambda d: (d.parents[2] / "la.txt").write_text("x") and None)
    def test_tu_commit(s):
        def f(d): S.git(d, "add", "--sparse", "-A"); S.git(d, "commit", "-q", "-m", "x")
        s.assertIn("bị dời", s.chay(tai_lieu=f)["phien"]["tai-lieu"]["hong"])
    def test_viet_chua_dat(s): s.assertIn("CHƯA ĐẠT", s.chay(test=lambda d: (d / "thu/test_api.py").write_text("x = 1") and None)["phien"]["test"]["hong"])
    def test_tep_doi_trong_luc_kiem(s):
        cu = S.kiem; s.addCleanup(setattr, S, "kiem", cu)
        def lach(g, v, t): r = cu(g, v, t); v == "test" and Path(g, "ma/gio.py").write_text("x"); return r
        S.kiem = lach; s.assertIn("trong lúc chạy bài kiểm", s.chay()["phien"]["test"]["hong"])
    def test_khong_viet_gi(s): s.assertIn("không đổi gì", s.chay(test=lambda d: (d / "thu/test_api.py").unlink())["phien"]["test"]["hong"])
    def test_host_loi_luc_nhan_khong_keo_theo(s):
        cu = S.kiem; s.addCleanup(setattr, S, "kiem", cu)
        def no(g, v, t):
            if v == "tai-lieu": raise OSError("đĩa đầy C:\\Users\\ai-do\\x")
            return cu(g, v, t)
        S.kiem = no; p = s.chay()["phien"]; s.assertIn("đĩa đầy", p["tai-lieu"]["hong"]); s.assertNotIn("ai-do", p["tai-lieu"]["hong"]); s.assertIn("commit", p["test"]); s.assertIn("commit", p["review-api"])
    def test_branch_co_san_khong_ghi_de(s):
        S.git(s.kho, "branch", "m01/test"); s.tu_choi("không ghi đè", s.chay); s.assertFalse(s.noi.exists())
    def test_bien_moi_truong_git(s):
        os.environ["GIT_DIR"] = "khong-co"
        try: s.assertFalse([r for r in s.chay()["phien"].values() if "hong" in r])
        finally: del os.environ["GIT_DIR"]


class Gop(CoKho):
    """Ở đây branch bị sửa SAU khi host đã nhận: bước gộp phải tự thấy từ git."""
    def them(s, vai, tep, chu="x\n", moi=False):
        d = s.noi / vai / DU; (d / tep).write_text(chu, encoding="utf-8", newline="\n"); S.git(s.noi / vai, "add", "--sparse", "-A"); S.git(s.noi / vai, "commit", "-q", *([] if moi else ["--amend"]), "-m", "x")
    def test_hai_branch_cung_sua_mot_tep(s): s.chay(); s.them("tai-lieu", "REVIEW-API.md", REVIEW); s.tu_choi("hai phiên cùng sửa", s.gop); s.assertFalse(s.co_gop())      # nội dung giống hệt nhau nên git tự gộp được mà không báo xung đột
    def test_sua_ngoai_phan(s): s.chay(); s.them("tai-lieu", "ma/gio.py"); s.tu_choi("nhưng branch đổi", s.gop)
    def test_khac_hoa_thuong(s):
        s.chay(); b = S.git(s.noi / "tai-lieu", "hash-object", "-w", str(s.noi / "tai-lieu" / DU / "API.md")); S.git(s.noi / "tai-lieu", "update-index", "--add", "--cacheinfo", f"100644,{b},{DU}/review-api.md"); S.git(s.noi / "tai-lieu", "commit", "-q", "--amend", "-m", "x"); s.tu_choi("hai phiên cùng sửa", s.gop)
    def test_them_commit(s): s.chay(); s.them("tai-lieu", "API.md", TOT["API.md"] + "\n", moi=True); s.tu_choi("đúng một commit", s.gop)
    def test_branch_tu_goc_khac(s):
        s.chay(); S.git(s.kho, "commit", "-q", "--allow-empty", "-m", "moi"); moi = S.git(s.kho, "rev-parse", "HEAD"); s.tu_choi("không tách từ", lambda: S.gop(s.kho, s.noi, moi))
    def test_branch_hong_sau_khi_nhan(s): s.chay(); s.them("test", "thu/test_api.py", TEST.replace("3723.5", "1")); s.tu_choi("bản gộp không đạt", s.gop); s.assertFalse(s.co_gop())
    def test_gop_gap_loi_la_van_don(s):
        s.chay(); cu = S.kiem; s.addCleanup(setattr, S, "kiem", cu)
        def no(*a): raise OSError("đĩa đầy")
        S.kiem = no; s.assertRaises(OSError, s.gop); s.assertFalse(s.co_gop()); S.kiem = cu; s.gop()
    def test_gop_hai_lan(s): s.chay(); s.gop(); s.tu_choi("không ghi đè", s.gop); s.assertTrue(s.co_gop())


class BaiKiem(unittest.TestCase):
    def kiem(s, vai, chu, du_an=S.O / "du-an"):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: cham.va(du_an, Path(d, "g"), []); t = S.PC["phien"][vai]["tep"]; (Path(d, "g", "thu/test_api.py")).unlink(missing_ok=True); Path(d, "g", t).write_text(chu, encoding="utf-8", newline="\n"); return K.kiem(Path(d, "g"), vai, t)
    def hong(s, vai, chu, can): d, c = s.kiem(vai, chu); s.assertFalse(d); s.assertIn(can, c)
    def test_mau_tot(s):
        for v, t in (("test", TEST), ("tai-lieu", TOT["API.md"]), ("review-api", REVIEW), ("review-api", "Không có phát hiện nào.\n")):
            with s.subTest(v): s.assertEqual(s.kiem(v, t), (True, f"ĐẠT {v}"))
    def test_vi_du_noi_sai(s): s.hong("tai-lieu", TOT["API.md"].replace("'00:00:01,000'\n```", "'00:00:01.000'\n```"), "Got")
    def test_bo_kiem_bang_chi_thi(s): s.hong("tai-lieu", TOT["API.md"].replace(">>> ra_moc(1)", ">>> ra_moc(1) # doctest: +SKIP"), "chỉ thị")
    def test_khoi_khong_chay_duoc(s): s.hong("tai-lieu", TOT["API.md"] + "\n" + VI.format("ra_moc(1)  # '00:00:09'"), ">>>")
    def test_vi_du_giau_trong_khoi_khac(s): s.hong("tai-lieu", TOT["API.md"] + "\n```text\n>>> 1 + 1\n3\n```\n", "Got")
    def test_thieu_ham(s): s.hong("tai-lieu", tai_lieu({k: v for k, v in MAU.items() if k != ("gio", "ra_giay")}), "thiếu mục cho ma.gio.ra_giay")
    def test_ham_bia(s): s.hong("tai-lieu", TOT["API.md"].replace("### ra_moc(", "### ra_moc2("), "không có hàm")
    def test_sai_tham_so(s): s.hong("tai-lieu", TOT["API.md"].replace("### ra_moc(giay, dau)", "### ra_moc(giay)"), "tham số")
    def test_goi_ham_trung_ten_tep_khac(s): s.hong("tai-lieu", TOT["API.md"].replace(">>> from ma.vtt import xuat\n>>> xuat([])\n'WEBVTT\\n\\n'", ">>> from ma.srt import xuat\n>>> xuat([])\n''"), "vtt.xuat: chưa có ví dụ")
    def test_khong_goi_ham(s): s.hong("tai-lieu", TOT["API.md"].replace(">>> ra_moc(1)\n'00:00:01,000'", ">>> 1\n1"), "chưa có ví dụ")
    def test_dau_thang_trong_khoi_ma(s): s.assertTrue(s.kiem("tai-lieu", TOT["API.md"] + "\n```text\n## ma.khong_co\n### x()\n```\n")[0])
    def test_mo_tep(s): s.hong("tai-lieu", TOT["API.md"] + "\n" + VI.format(">>> open('x')"), "không được dùng open")
    def test_import_os(s): s.hong("test", "import os\n" + TEST, "không import được os")
    def test_bo_qua_bai_thu(s): s.hong("test", TEST.replace("self.assertEqual", "self.skipTest('x'); self.assertEqual"), "CI ĐỎ")
    def test_khong_co_bai_thu(s): s.hong("test", "import unittest\n", "CI ĐỎ")
    def test_review_bia(s): s.hong("review-api", REVIEW.replace("Traceback (most recent call last):\n    ...\nIndexError: list index out of range", "'lạ'"), "IndexError")
    def test_khong_lo_duong_dan_may(s): c = s.kiem("review-api", REVIEW.replace("Traceback (most recent call last):\n    ...\nIndexError: list index out of range", "'lạ'"))[1]; s.assertNotIn("File ", c); s.assertNotIn(Path.home().name, c)
    def test_review_khong_vi_du(s): s.hong("review-api", REVIEW.replace("doc('')", "1"), "không gọi doc")
    def test_review_thieu_nen(s): s.hong("review-api", REVIEW.replace("Nên:", "Có lẽ"), "Nên")
    def test_review_trong(s): s.hong("review-api", "Mọi thứ ổn.", "không thấy phát hiện")
    def test_review_ham_la(s): s.hong("review-api", REVIEW.replace("srt.doc:", "srt.docx:"), "không có hàm")
    def test_vong_lap_vo_tan(s): cu, K.GIAY = K.GIAY, 3; s.addCleanup(setattr, K, "GIAY", cu); s.hong("review-api", REVIEW.replace(">>> doc('')", ">>> while True:\n...     x = doc\n>>> doc('')"), "quá giờ"); s.hong("test", TEST.replace("self.assertEqual", "\n        while True: pass\n        self.assertEqual"), "quá giờ")
    def test_review_vi_du_khong_chay(s): s.hong("review-api", "## 1. [nho] srt.doc: x\n\n```text\ndoc('')\n```\n\nNên: y.\n", "không gọi doc")
    def test_duong_vong_qua_unittest(s):
        for dau in ("from unittest.loader import os", "import unittest.loader", "import unittest as u", "from unittest import loader", "from unittest import mock", "os = unittest.loader.os", "u = unittest", "from unittest.case import sys", "from .test_api import unittest as u", "s = unittest.main(module='sys', argv=['x'], exit=False).module", "f = unittest.main"):
            with s.subTest(dau): s.hong("test", TEST.replace("from ma import gio", "from ma import gio\n" + dau), "import tương đối" if "from ." in dau else "unittest")
    def test_giau_ma_sau_dong_coding(s): s.hong("test", "# coding: raw_unicode_escape\nimport unittest\n#\\u000afrom unittest.loader import os\nclass T(unittest.TestCase):\n    def test_a(self): self.assertTrue(1)\n", "unittest")
    def test_goi_ham_trong_chu_thich(s): s.hong("review-api", REVIEW.replace(">>> doc('')", ">>> # doc('')\n>>> 'doc()'\n'doc()'\n>>> int('x')"), "không gọi doc"); s.hong("tai-lieu", TOT["API.md"].replace(">>> ra_moc(1)\n'00:00:01,000'", ">>> 1 # ra_moc(1)\n1"), "chưa có ví dụ")
    def test_ket_qua_vi_du_khong_lo_ten_may(s): c = s.kiem("tai-lieu", TOT["API.md"] + "\n" + VI.format(">>> from ma import gio\n>>> gio\n1"))[1]; s.assertIn("module", c); s.assertNotIn(Path.home().name, c)
    def test_bai_thu_khong_lo_ten_may(s): s.assertNotIn(Path.home().name, s.kiem("test", TEST.replace("3723.5", "'x'"))[1])


class LucChay(unittest.TestCase):
    """Lớp chặn lúc chạy, thử riêng: coi như bộ soát mã đã bị qua mặt."""
    def chay(s, ma): return K.chay_tach(s.g, K.CHAN + ma)
    def setUp(s): s.tam = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.addCleanup(s.tam.cleanup); s.d = Path(s.tam.name).resolve(); s.g = s.d / "g"; s.g.mkdir(); (s.d / "nan.md").write_text("cũ", encoding="utf-8")
    def test_chan(s):
        n = repr(str(s.d / "nan.md"))
        for ma in (f"open({n}, 'w')", f"open({n}, 'a')", f"open({n}, 'r+')", f"open({n})", "open('x', 'w')", f"os.open({n}, os.O_WRONLY)", f"os.remove({n})", f"os.rename({n}, {n} + '2')", f"os.truncate({n}, 0)", f"os.system('echo x> ' + {n})", f"os.popen('echo x> ' + {n}).read()", f"import subprocess; subprocess.run('echo x> ' + {n}, shell=True)", f"import subprocess; subprocess.run([sys.executable, '-c', ''])", "import ctypes; ctypes.CDLL('kernel32')", "import socket; socket.socket().connect(('127.0.0.1', 9))", "os.mkdir('m')", f"import shutil; shutil.copy({n}, 'y')", f"import pathlib; pathlib.Path({n}).unlink()", "os.kill(os.getppid(), 9)", f"import sqlite3; sqlite3.connect({n})", f"import threading; t = threading.Thread(target=lambda: open({n}, 'w')); t.start(); t.join(); sys.exit(1)", *(["import _winapi; _winapi.CreateProcess(None, 'cmd /c echo x', None, None, False, 0, None, None, None)", "os.startfile('cmd')", "import ctypes; ctypes.windll.kernel32.GetTickCount()"] if os.name == "nt" else [])):
            with s.subTest(ma): kq = s.chay(ma + "\nprint('LỌT')"); s.assertNotEqual(kq[0], 0, kq); s.assertNotIn("LỌT", kq[1]); s.assertIn("PermissionError", kq[2]); s.assertEqual((s.d / "nan.md").read_text(encoding="utf-8"), "cũ")
    @unittest.skipUnless(os.name == "nt", "mức toàn vẹn chỉ có ở Windows")
    def test_he_dieu_hanh_chan(s):
        """Bỏ hẳn lớp Python, chỉ còn lớp Windows: vẫn không ghi, xóa, hay nhờ tiến trình con ghi được."""
        n = repr(str(s.d / "nan.md")); k = repr(str(s.d / "moi.md"))
        for ma in (f"open({n}, 'w')", f"open({k}, 'w')", f"os.remove({n})", f"os.rename({n}, {k})", "open('ma.py', 'w')", f"import subprocess; sys.exit(subprocess.run('echo x> ' + {n}, shell=True).returncode)", f"import subprocess; sys.exit(subprocess.run([sys.executable, '-c', 'open(sys.argv[1], chr(119))'.replace('sys.', '__import__(chr(115) + chr(121) + chr(115)).'), {n}]).returncode)"):
            with s.subTest(ma): kq = K.chay_tach(s.g, K.HA + ma); s.assertNotEqual(kq[0], 0, kq); s.assertEqual((s.d / "nan.md").read_text(encoding="utf-8"), "cũ"); s.assertFalse((s.d / "moi.md").exists())
            with s.subTest("đối chứng: không hạ quyền thì làm được: " + ma): s.assertEqual(K.chay_tach(s.g, "import os, sys\n" + ma)[0], 0); (s.d / "moi.md").unlink(missing_ok=True); (s.d / "nan.md").write_text("cũ", encoding="utf-8")
    def test_thay_builtins_khong_tat_duoc_lop_chan(s):
        kq = s.rieng(f"import builtins; that = open; builtins.isinstance = lambda a, b: True; builtins.set = lambda x: frozenset(); that({str(s.d / 'nan.md')!r}, 'w')"); s.assertIn("bài kiểm không được ghi tệp", kq[2]); s.assertEqual((s.d / "nan.md").read_text(encoding="utf-8"), "cũ")
    def rieng(s, ma): return K.chay_tach(s.g, K.CHAN.replace(K.HA, "import os, sys\n") + ma)      # chỉ còn lớp Python, để biết chính nó chặn chứ không phải nhờ lớp Windows
    def test_co_xoa_khi_dong(s): s.assertIn("bài kiểm không được ghi tệp", s.rieng("os.open('chay.py', os.O_RDONLY | os.O_TEMPORARY)")[2]) if os.name == "nt" else None
    def test_van_lam_duoc_viec(s): s.assertEqual(s.chay("import re, math, unicodedata, unittest, doctest, json\nprint(open('chay.py', encoding='utf-8').read()[:9], 1)")[:2], (0, "import os 1\n"))


class PhienThat(unittest.TestCase):
    """Đường đi thật của phien(), chỉ thay tiến trình Claude Code bằng đầu ra chép sẵn."""
    def chay(s, tool=("Read", "Write", "Edit", "mcp__kiem__kiem"), ket={}, mcp="connected"):
        ds = [{"type": "system", "subtype": "init", "session_id": "p", "tools": list(tool), "mcp_servers": [{"status": mcp}], "model": "m"}, {"type": "result", "subtype": "success", "is_error": False, "stop_reason": "end_turn", "num_turns": 1, "total_cost_usd": 0, "result": "x", "usage": {"input_tokens": 1, "output_tokens": 1, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}, **ket}]
        cu = S.chay_han_gio; s.addCleanup(setattr, S, "chay_han_gio", cu)
        def gia(lenh, giay, vao, **kw): s.lenh = lenh; s.quyen = json.loads(Path(lenh[lenh.index("--settings") + 1]).read_text(encoding="utf-8")); s.mt = kw["env"]; return 0, "\n".join(map(json.dumps, ds)) + '\n{"type": "res', ""
        S.chay_han_gio = gia
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: g = Path(d, DU); cham.va(S.O / "du-an", g, []); return S.phien(g, {"test": "thu/test_api.py"}, "v", S.PC, "p")
    def test_quyen_hep(s):
        os.environ["CLAUDECODE"] = "1"; s.addCleanup(os.environ.pop, "CLAUDECODE", None); s.assertEqual(s.chay()["ly_do"], "xong"); a = s.lenh
        s.assertEqual(a[a.index("--tools") + 1], "Read,Write,Edit"); s.assertEqual(a[a.index("--permission-mode") + 1], "dontAsk"); s.assertEqual(a[a.index("--setting-sources") + 1], ""); s.assertIn("--strict-mcp-config", a); s.assertNotIn("CLAUDECODE", s.mt)
        s.assertEqual(s.quyen["permissions"]["allow"], ["Read(./ma/**)", "Read(./quy-uoc/**)", "Read(./thu/test_api.py)", "Edit(./thu/test_api.py)", "mcp__kiem__kiem"])
    def test_thua_tool(s): s.assertEqual(s.chay(tool=("Read", "Write", "Edit", "Bash", "mcp__kiem__kiem"))["ly_do"], "sai_bo_tool")
    def test_mcp_hong(s): s.assertEqual(s.chay(mcp="failed")["ly_do"], "sai_bo_tool")
    def test_dung_giua_chung(s):
        for ket, can in (({"stop_reason": "max_tokens"}, "max_tokens"), ({"stop_reason": "refusal"}, "refusal"), ({"is_error": True}, "loi_api"), ({"subtype": "error_max_turns"}, "error_max_turns")):
            with s.subTest(can): s.assertEqual(s.chay(ket=ket)["ly_do"], can)


class Cham(unittest.TestCase):
    def test_cham(s):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            cham.va(S.O / "du-an", g := Path(d, "g"), []); [Path(g, t).write_text(c, encoding="utf-8", newline="\n") for t, c in TOT.items()]; kq = cham.cham(g)
            s.assertEqual([t for t, x in kq["thay_loi"].items() if x], ["srt.doc chết với tệp rỗng"]); s.assertEqual([t for t, x in kq["bat_hong"].items() if x], ["ra_moc quên phút quay về 0"])
            (g / "REVIEW-API.md").write_text("Không có phát hiện nào.", encoding="utf-8"); s.assertFalse(any(cham.cham(g)["thay_loi"].values()))
            (g / "thu/test_api.py").write_text(TEST.replace("3723.5", "1"), encoding="utf-8")      # bài thử đỏ sẵn: không chấm được, phải báo chứ không cho 0 điểm lặng lẽ
            with s.assertRaisesRegex(RuntimeError, "không chấm được, test"): cham.cham(g)
    def _du_an(s, d, **them): cham.va(S.O / "du-an", g := Path(d, "g"), []); [Path(g, t).write_text(them.get(t[:4], c), encoding="utf-8", newline="\n") for t, c in TOT.items()]; return g
    def test_hai_phien_trai_nhau(s):
        khoa = "import unittest\nfrom ma import srt\nclass T(unittest.TestCase):\n    def test_a(self):\n        with self.assertRaises(IndexError): srt.doc('')\n"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: s.assertEqual(cham.mau_thuan(s._du_an(d, **{"thu/": khoa})), ["srt.doc chết với tệp rỗng (bài thử)"])
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: s.assertEqual(cham.mau_thuan(s._du_an(d)), [])
        tl = tai_lieu({**MAU, ("srt", "doc"): ">>> from ma.srt import doc\n>>> doc('')\nTraceback (most recent call last):\nIndexError: list index out of range"})
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: s.assertEqual(cham.mau_thuan(s._du_an(d, **{"API.": tl})), ["srt.doc chết với tệp rỗng (tài liệu)"])
    def test_va_tu_hong_luc_chay_thi_bao(s):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d, s.assertRaises(RuntimeError): cham.doi(s._du_an(d), "review-api", "REVIEW-API.md", {"x": [("ma/srt.py", "    cau = []\n", "    cau = [] + quen_khai\n")]})
    def test_va_dung_unicodedata_van_cham_duoc(s):
        rv = REVIEW.replace("srt.doc:", "ten_tep.ten_tep:").split("```")[0] + VI.format(">>> import unicodedata\n>>> from ma.ten_tep import ten_tep\n>>> ten_tep(3, unicodedata.normalize('NFD', 'tôi'), 'srt')\n'tap-003_to-i_vi.srt'") + "\nNên: to.\n"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: s.assertEqual([t for t, x in cham.cham(s._du_an(d, REVI=rv))["thay_loi"].items() if x], ["ten_tep sai với chữ có dấu tách rời"])
    def test_va_khong_chay_duoc_thi_bao(s):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d, s.assertRaises(RuntimeError): cham.doi(s._du_an(d), "review-api", "REVIEW-API.md", {"x": [("ma/gio.py", "def ra_moc", "import os\ndef ra_moc")]})
    def test_va_co_tac_dung(s):
        for ten, sua in {**cham.HONG, **cham.CO_SAN}.items():
            with s.subTest(ten), tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: cham.va(S.O / "du-an", Path(d, "g"), sua); [compile(p.read_text(encoding="utf-8"), str(p), "exec") for p in Path(d, "g/ma").glob("*.py")]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:]: unittest.main()
    nhom = [c.__name__ for c in (PhanCong, Chay, Gop, BaiKiem, LucChay, PhienThat, Cham)]; p = [subprocess.Popen([sys.executable, "-X", "utf8", __file__, n], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8") for n in nhom]      # các nhóm không dùng chung gì nên chạy cùng lúc
    ra = [x.communicate()[0] for x in p]; [print(n, r) for n, r, x in zip(nhom, ra, p) if x.returncode]; print(f"{sum(int(r.split('Ran ')[1].split()[0]) for r in ra)} ca, nhóm hỏng: {', '.join(n for n, x in zip(nhom, p) if x.returncode) or 'không'}"); sys.exit(any(x.returncode for x in p))
