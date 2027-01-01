"""Giết tiến trình ở mọi lần ĐỔI đĩa của một lần chạy: tạo và xóa thư mục, mở để ghi, ghi tệp trạng thái, ghi tệp mã, chép tệp, đổi tên, nối nhật ký, xóa tệp. Rồi chạy tiếp.
Không tính: tệp .khoa (hệ điều hành tự nhả khi tiến trình chết) và lệnh ép xuống đĩa fsync (không đổi nội dung).
Mỗi chỗ giết ở ba lúc: trước, giữa (mới ghi được nửa tệp), sau. Làm trên ba đường: lần chạy từ đầu, lần chạy TIẾP sau khi bị tắt dở ở bước 4, và lần chạy tiếp phải xóa phần sót.
CI và phép so hành vi được thay bằng câu trả lời "đạt" cho nhanh, vì ở đây chỉ thử phần ghi đĩa; mã cuối vẫn so từng byte.  python thu_tat_moi_cho.py"""
import builtins, concurrent.futures as cf, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
if sys.argv[1:2] == ["con"]:
    d, k, luc = Path(sys.argv[2]).resolve(), int(sys.argv[3]), sys.argv[4]; dem, loai = [0], []
    def cho(ten, that, noi, nua=None):
        """Bọc một thao tác đĩa. noi: lấy đường dẫn đích từ tham số. nua: làm dở một nửa."""
        def f(*a, **kw):
            if not Path(noi(*a)).absolute().is_relative_to(d): return that(*a, **kw)
            dem[0] += 1; loai.append(ten); trung = dem[0] == k and luc != "do-dang"
            if trung and luc == "truoc": os._exit(137)
            if trung and luc == "giua" and nua: nua(*a); os._exit(137)
            try: return that(*a, **kw)
            finally:
                if trung: os._exit(137)
        return f
    chep, viet, mo, dtn, xoa = shutil.copyfile, Path.write_text, builtins.open, os.replace, os.unlink
    def nua_tep(b, t): f = mo(t, "wb"); f.write(b[:len(b) // 2]); f.close()
    os.replace = cho("đổi tên", dtn, lambda a, b: b); shutil.copyfile = cho("chép tệp", chep, lambda a, b, **_: b, lambda a, b, **_: nua_tep(Path(a).read_bytes(), b)); cay, c2 = shutil.copytree, shutil.copy2; boc = cho("chép tệp", c2, lambda a, b, **_: b, lambda a, b, **_: nua_tep(Path(a).read_bytes(), b)); shutil.copytree = lambda a, b, lien=False, ignore=None, ham=None, *k, **kw: cay(a, b, lien, ignore, ham or boc, *k, **kw)
    Path.write_text = cho("ghi tệp mã", viet, lambda p, *a: p, lambda p, chu, *a: nua_tep(chu.encode(), p)); os.unlink = os.remove = cho("xóa tệp", xoa, lambda p, *a, **k: p); os.mkdir = cho("tạo thư mục", os.mkdir, lambda p, *a: p); os.rmdir = cho("xóa thư mục", os.rmdir, lambda p, *a, **k: p)
    class Noi:                                       # tệp mở để ghi hay nối: giết được lúc mở, lúc mới ghi nửa chừng, lúc vừa ghi xong
        def __init__(s, f, tep, ten): s.f, s.tep, s.ten = f, tep, ten
        def __getattr__(s, x): return getattr(s.f, x)
        def __enter__(s): return s
        def __exit__(s, *a): s.f.close()
        write = lambda s, chu: cho(s.ten, s.f.write, lambda c: s.tep, lambda c: (s.f.write(c[:len(c) // 2]), s.f.flush()))(chu)
    def mo_ghi(t, m="r", *a, **kw):
        if m not in ("w", "a", "ab"): return mo(t, m, *a, **kw)
        return Noi(cho("mở để ghi", mo, lambda t, *a, **k: t)(t, m, *a, **kw), t, "ghi tệp trạng thái" if m == "w" else "nối nhật ký")
    builtins.open = mo_ghi
    import hanh_vi, tach_lai as T; from dong_vai import KE, DienVien; from xuong_ci import XuongCI
    BANG = json.loads((O / "nhat-ky/hanh-vi-goc.json").read_text(encoding="utf-8")); hanh_vi.do = lambda g, *v: {} if v else {**BANG, "chung": {}}; XuongCI.ci = lambda s, g: (True, "CI XANH")
    if luc == "do-dang": that_dg = T.LamBuoc.danh_gia; T.LamBuoc.danh_gia = lambda s, g: os._exit(137) if s.tep == KE[k]["tep"] else that_dg(s, g)      # dựng một lần chạy bị tắt khi bước 4 đã sửa tệp
    d.mkdir(exist_ok=True); ma = T.chay_lenh(d, DienVien(d.parent / (d.name + ".goi"))); viet(d.parent / (d.name + ".dem"), json.dumps(loai)); sys.exit(ma)


def con(d, k=0, luc="truoc"): return subprocess.run([sys.executable, "-B", __file__, "con", str(d), str(k), luc], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=60)
def ma(d): return {t.relative_to(d).as_posix(): t.read_bytes() for t in sorted((d / "ma-nguon").rglob("*")) if t.is_file()}
def goi(d): p = d.parent / (d.name + ".goi"); return p.read_text(encoding="utf-8").split() if p.exists() else []
def doc(d, ten): return json.loads((d / ten).read_text(encoding="utf-8")) if (d / ten).exists() else None


def duong(g, ten, goc=None):
    """Đếm mọi lần đụng đĩa trên một đường, rồi giết ở từng chỗ."""
    def dung(d):
        if goc: shutil.copytree(goc, d); shutil.copy(goc.parent / (goc.name + ".goi"), d.parent / (d.name + ".goi"))
        return d
    lien = dung(g / f"{ten}-lien"); assert con(lien).returncode == 0; chuan = ma(lien); loai = json.loads((g / f"{ten}-lien.dem").read_text(encoding="utf-8"))
    def mot(x):
        k, luc = x; d = dung(g / f"{ten}-{k}-{luc}"); a = con(d, k, luc); td = doc(d, "tien-do.json") or {"xong_toi": 0}; truoc = goi(d); xong = [b["tep"] for b in doc(d, "ke-hoach.json")["buoc"][:td["xong_toi"]]] if td["xong_toi"] else []
        b = con(d); sau = doc(d, "tien-do.json") or {}; n = len(goi(d)); shutil_ok = b.returncode == 0 and ma(d) == chuan
        loi = [t for t, sai in {"không bị tắt đúng chỗ": a.returncode != 137, "chạy tiếp không xong": b.returncode != 0, "mã cuối khác bản chạy liền": b.returncode == 0 and not shutil_ok, "làm lại bước đã xong": bool(set(goi(d)[len(truoc):]) & set(xong)), "tính thiếu lượt": sau.get("luot", 0) < n, "tính dư quá số lần bị tắt": sau.get("luot", 0) > n + 2}.items() if sai]
        return f"{ten}, {luc} lần {k} ({loai[k - 1]}): {', '.join(loi)}; {(b.stdout + b.stderr).strip()[-200:]}" if loi else None
    viec = [(k, luc) for k in range(1, len(loai) + 1) for luc in ("truoc", "giua", "sau") if luc != "giua" or loai[k - 1] in ("chép tệp", "ghi tệp mã", "nối nhật ký", "ghi tệp trạng thái")]
    with cf.ThreadPoolExecutor(12) as ex: hong = [x for x in ex.map(mot, viec) if x]
    dem = {t: loai.count(t) for t in dict.fromkeys(loai)}; print(f"{ten}: {len(loai)} lần đụng đĩa ({', '.join(f'{t} {n}' for t, n in dem.items())}). Giết ở {len(viec)} chỗ, {len(viec) - len(hong)} chỗ chạy tiếp đúng", *hong[:12], sep="\n  ", flush=True); return len(viec), len(hong)


if __name__ == "__main__":
    sys.path[:0] = [str(O.parent / "A01")]; import hanh_vi; (O / "nhat-ky/hanh-vi-goc.json").write_text(json.dumps(hanh_vi.do(O / "du-an"), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as g:
        g = Path(g).resolve(); do_dang = g / "do-dang"; assert con(do_dang, 3, "do-dang").returncode == 137; buoc_1 = g / "buoc-1"; assert con(buoc_1, 0, "do-dang").returncode == 137; shutil.copytree(buoc_1 / "diem-dung/0", buoc_1 / "diem-dung/1.tam")      # tắt khi bước 1 vừa tạo tệp, còn sót một bản chép dở: chạy tiếp phải xóa cả hai
        kq = [duong(g, "chạy từ đầu"), duong(g, "chạy tiếp", do_dang), duong(g, "chạy tiếp, phải xóa phần sót", buoc_1)]
    n, h = map(sum, zip(*kq)); print(f"{n - h}/{n} chỗ: chạy tiếp tới xong, mã cuối giống từng byte bản chạy liền, không làm lại bước đã xong, không tính thiếu lượt"); sys.exit(bool(h))
