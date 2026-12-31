"""Thử kế hoạch và tiến độ bằng mô hình đóng thế: tắt hẳn chương trình ở từng thời điểm rồi chạy tiếp.  python thu.py"""
import concurrent.futures as cf, contextlib, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import tach_lai as T
from mo_hinh import DongThe, HET, dung_tool
from so_viec import HongTrangThai, SoViec, ghi_tron
O = Path(__file__).resolve().parent; diem = []
def dat(ten, dk, them=""): diem.append(bool(dk)); print(("[ĐẠT] " if dk else "[HỎNG] ") + ten + (f"  ({them})" if them else ""))
CHUNG = '"""Đổi giờ."""\n\n\ndef ra_moc(giay, dau=","):\n    ms = round(giay * 1000)\n    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{dau}{ms % 1000:03d}"\n\n\ndef ra_giay(moc):\n    gio, phut, giay = moc.strip().replace(",", ".").split(":")\n    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)\n'
THU_TU = ["srt", "vtt", "doc", "doi", "bao_cao"]; KE = [{"tep": T.CHUNG, "viec": "tạo"}] + [{"tep": f"ma/{t}.py", "viec": "dùng chung"} for t in THU_TU]


def pha(tep):
    """Kịch bản đúng cho một bước: sửa đúng tệp đó."""
    if tep == T.CHUNG: return [dung_tool("tao_tep", duong_dan=tep, noi_dung=CHUNG), HET]
    goc = (O / "du-an" / tep).read_text(encoding="utf-8"); i = goc.index("\ndef _"); cu = goc[i:goc.index("\n\n\n", i)]; vtt = "vtt" in tep
    moi = "\nfrom ma.thoi_gian import ra_moc\n\n\ndef _moc(giay):\n    return ra_moc(giay" + (', "."' if vtt else "") + ")" if "_moc" in cu else "\nfrom ma.thoi_gian import ra_giay as _giay"
    return [dung_tool("sua_tep", duong_dan=tep, cu=cu, moi=moi), HET]


class DienVien:
    """Nhìn đề bài để biết đang ở bước nào, như mô hình thật: không nhớ gì giữa các bước. Ghi lại từng lần gọi ra đĩa để đếm qua các lần chạy."""
    ten = "đóng thế"
    def __init__(s, so): s.so = Path(so)
    def goi(s, he, tin, khai, ra, giay):
        de = tin[0]["content"]; tep = de.rsplit("chỉ sửa ", 1)[1][:-1] if "Làm bước" in de else "ke-hoach"
        with open(s.so, "a", encoding="utf-8") as f: f.write(tep + "\n")
        ds = [dung_tool("nop_ke_hoach", buoc=KE), HET] if tep == "ke-hoach" else pha(tep); return {"vao": 100, "ra": 50, **ds[min((len(tin) - 1) // 2, 1)]}


def con(d, tat=""):
    """Chạy trong một tiến trình riêng; tới mốc `tat` thì tiến trình chết ngay, không kịp dọn dẹp gì."""
    return subprocess.run([sys.executable, str(O / "thu.py"), "con", str(d), tat], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=60)
def dem(d): return Path(d, "goi.txt").read_text(encoding="utf-8").split()
def ma(d): return {t.name: t.read_bytes() for t in sorted(Path(d, "ma-nguon/ma").glob("*.py"))}


if sys.argv[1:2] == ["con"]:
    sys.stdout.reconfigure(encoding="utf-8"); d, tat = sys.argv[2:4]; Path(d).mkdir(exist_ok=True)
    if tat.startswith("giua_"):                      # chết ngay sau khi tool đã ghi tệp của bước đó, trước khi host kiểm
        so = int(tat[5:]); that = T.LamBuoc.danh_gia; T.LamBuoc.danh_gia = lambda s, g: os._exit(137) if s.tep == KE[so - 1]["tep"] else that(s, g)
    if tat.startswith("chep_"):                      # chết sau khi chép điểm dừng, trước khi tien-do.json trỏ sang
        that = SoViec._chep; SoViec._chep = lambda s, n: (that(s, n), os._exit(137) if n == int(tat[5:]) else None)
    try: k = T.lam(d, DienVien(Path(d, "goi.txt")), moc=lambda t: os._exit(137) if t == tat else None)
    except HongTrangThai as e: print("HỎNG TRẠNG THÁI:", e); k = "loi"
    sys.exit({"xong": 0, "gioi_han": 2, "loi": 3}[k])

sys.stdout.reconfigure(encoding="utf-8")
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as goc:
    g = Path(goc); r = con(g / "lien"); chuan = ma(g / "lien")
    print("--- 1. Chạy liền một mạch ---"); dat("sáu bước xong, CI xanh, chỉ còn một tệp đổi giờ", r.returncode == 0 and "CI XANH, tệp còn tự đổi giờ: ma/thoi_gian.py." in r.stdout, r.stdout.splitlines()[-1] if r.stdout else r.stderr[-300:])
    print("--- 2. Tắt hẳn ở từng thời điểm, rồi chạy tiếp ---")
    MOC = {"co_ke_hoach_chua_ghi": ("có kế hoạch mà chưa ghi", 0), "da_ghi_ke_hoach": ("vừa ghi kế hoạch", 0), "bat_dau_1": ("vừa bắt đầu bước 1", 0), "giua_1": ("giữa bước 1, tệp mới đã tạo", 0), "giua_4": ("giữa bước 4, tệp đã sửa mà chưa kiểm", 3), "lam_xong_4": ("bước 4 làm xong mà chưa lưu", 3), "chep_4": ("bước 4 đã chép điểm dừng, tiến độ chưa trỏ sang", 3), "da_luu_4": ("bước 4 vừa lưu", 4), "da_luu_6": ("bước cuối vừa lưu", 6)}
    def ca(m): d = g / m; a = con(d, m); td = json.loads((d / "tien-do.json").read_text(encoding="utf-8"))["xong_toi"] if (d / "tien-do.json").exists() else 0; truoc = len(dem(d)); b = con(d); return m, d, a, td, truoc, b
    with cf.ThreadPoolExecutor(4) as ex: kq = list(ex.map(ca, MOC))
    for m, d, a, td, truoc, b in kq:
        ten, xong = MOC[m]; lam_lai = [t for t in dem(d)[truoc:] if t in [k["tep"] for k in KE[:xong]]]
        dat(ten, a.returncode == 137 and td == xong and b.returncode == 0 and ma(d) == chuan and not lam_lai, f"chạy tiếp từ bước {xong + 1}, không làm lại bước đã xong, mã cuối y hệt bản chạy liền" if not b.returncode else (b.stdout + b.stderr)[-300:])
    n = g / "nhieu"; [con(n, m) for m in ("giua_1", "giua_2", "lam_xong_3", "giua_5")]; r = con(n); td = json.loads((n / "tien-do.json").read_text(encoding="utf-8")); dat("tắt bốn lần liền rồi chạy tiếp", r.returncode == 0 and ma(n) == chuan and td["lan_chay"] == 5, f"{td['lan_chay']} lần chạy")
    dat("nhật ký ghi rõ bước nào do lần chạy nào làm", [x["buoc"] for x in td["nhat_ky"]] == [1, 2, 3, 4, 5, 6] and td["nhat_ky"][-1]["lan_chay"] == 5)
    dat("lượt đã tốn ở bước bị tắt vẫn được tính vào giới hạn chung", td["luot"] == len(dem(n)) > 14, f"{td['luot']} lượt, chạy liền chỉ cần 14")
    r = con(g / "lien"); dat("chạy lại khi đã xong: không gọi mô hình thêm lần nào", r.returncode == 0 and len(dem(g / "lien")) == 14)

    print("--- 3. Trạng thái không khớp thì dừng, không đoán ---")
    def hong(ten, sua, thay, nua="giua_4"):
        d = g / f"h{len(diem)}"; con(d, nua); sua(d); truoc = ma(d); k = len(dem(d)); r = con(d); dat(ten, r.returncode == 3 and thay in r.stdout and ma(d) == truoc and len(dem(d)) == k, r.stdout.strip()[-150:])
    def them(tep, chu): return lambda d: open(d / tep, "a", encoding="utf-8").write(chu)
    hong("người dùng sửa một tệp khác giữa chừng: không ghi đè", them("ma-nguon/ma/srt.py", "# tôi thêm\n"), "ma/srt.py")
    hong("bài thử bị đổi giữa chừng", them("ma-nguon/thu/test_phu_de.py", "#\n"), "thu/test_phu_de.py")
    hong("kế hoạch bị sửa sau khi chốt", lambda d: (d / "ke-hoach.json").write_text((d / "ke-hoach.json").read_text(encoding="utf-8").replace("dùng chung", "xóa hết"), encoding="utf-8"), "kế hoạch đã bị sửa")
    hong("tien-do.json hỏng", lambda d: (d / "tien-do.json").write_text('{"xong', encoding="utf-8"), "không đọc được")
    hong("điểm dừng bị mất", lambda d: shutil.rmtree(d / "diem-dung/3"), "điểm dừng 3")
    with contextlib.suppress(OSError):
        t = g / "a.json"; ghi_tron(t, "cũ"); that = os.replace
        def tat(*a): raise OSError("mất điện")
        os.replace = tat
        try: ghi_tron(t, "mới")
        finally: os.replace = that
    dat("chết giữa lúc ghi: bản cũ còn nguyên", t.read_text(encoding="utf-8") == "cũ")

    print("--- 4. Kế hoạch và giới hạn ---")
    x = T.LapKeHoach(O / "du-an"); f = lambda b: x.goi("nop_ke_hoach", {"buoc": b}, 20)
    dat("kế hoạch thiếu một tệp: trả lại, nêu tệp cần", f(KE[:-1])[1] and "ma/bao_cao.py" in f(KE[:-1])[0]); dat("kế hoạch để tệp chung ở cuối: trả lại", f(KE[1:] + KE[:1])[1]); dat("kế hoạch đòi sửa bài thử: trả lại", f(KE + [{"tep": "thu/test_phu_de.py", "viec": "x"}])[1])
    dat("lúc lập kế hoạch không có tool sửa", {k["name"] for k in x.khai} == {"doc_tep", "nop_ke_hoach"} and x.goi("sua_tep", {"duong_dan": "ma/srt.py", "cu": "a", "moi": "b"}, 20)[1])
    d = g / "b"; shutil.copytree(O / "du-an", d); dat("đang ở bước srt thì không sửa được tệp vtt", T.LamBuoc(d, "ma/srt.py").goi("sua_tep", {"duong_dan": "ma/vtt.py", "cu": "WEBVTT", "moi": "x"}, 20)[1]); dat("import thiếu tên gói: lỗi chỉ ra cách viết đúng", "from ma.<tên tệp>" in T.LamBuoc(d, "ma/srt.py").goi("sua_tep", {"duong_dan": "ma/srt.py", "cu": "\ndef _moc", "moi": "\nfrom thoi_gian import ra_moc\ndef _moc"}, 20)[0]); dat("chưa gom mà báo xong: host không nhận", not T.LamBuoc(d, "ma/srt.py").danh_gia(20)[0])
    d = g / "gh"; d.mkdir(); im = lambda c: None; k = T.lam(d, DienVien(d / "goi.txt"), noi=im, tong={"token": 6000, "luot": 7}); td = json.loads((d / "tien-do.json").read_text(encoding="utf-8")); k2 = T.lam(d, DienVien(d / "goi.txt"), noi=im, tong={"token": 6000, "luot": 7}) if k == "gioi_han" else None
    dat("giới hạn chung cộng dồn qua các lần chạy: chạy lại không được cấp thêm", k == k2 == "gioi_han" and len(dem(d)) <= 7, f"{len(dem(d))} lần gọi")
    dat("tăng giới hạn thì làm tiếp tới xong", T.lam(d, DienVien(d / "goi.txt"), noi=im) == "xong" and ma(d) == chuan)
print(f"\n{sum(diem)}/{len(diem)} đạt"); sys.exit(not all(diem))
