"""Giết tiến trình ngay trước và ngay sau MỌI lần đổi tên trên đĩa của một lần chạy trọn, rồi chạy tiếp. Không gọi mô hình.  python thu_tat_moi_cho.py"""
import concurrent.futures as cf, json, os, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
if sys.argv[1:2] == ["con"]:
    d, k, luc = Path(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; that, dem = os.replace, [0]
    def thay(a, b):
        dem[0] += 1
        if dem[0] == k and luc == "truoc": os._exit(137)
        that(a, b)
        if dem[0] == k: os._exit(137)
    os.replace = thay; import tach_lai as T; from dong_vai import DienVien
    d.mkdir(exist_ok=True); ma = T.chay_lenh(d, DienVien(d / "goi.txt")); (d / "so-lan-ghi").write_text(str(dem[0])); sys.exit(ma)


def con(d, k=0, luc="truoc"): return subprocess.run([sys.executable, __file__, "con", str(d), str(k), luc], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=60)
def ma(d): return {t.name: t.read_bytes() for t in sorted((d / "ma-nguon/ma").glob("*.py"))}
def goi(d): return (d / "goi.txt").read_text(encoding="utf-8").split() if (d / "goi.txt").exists() else []


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as g:
    g = Path(g); assert con(g / "lien").returncode == 0; chuan, n = ma(g / "lien"), int((g / "lien/so-lan-ghi").read_text())
    def mot(x):
        k, luc = x; d = g / f"{luc}-{k}"; a = con(d, k, luc); td = json.loads((d / "tien-do.json").read_text(encoding="utf-8")) if (d / "tien-do.json").exists() else {"xong_toi": 0}; truoc = goi(d)
        xong = [b["tep"] for b in json.loads((d / "ke-hoach.json").read_text(encoding="utf-8"))["buoc"][:td["xong_toi"]]] if td["xong_toi"] else []; b = con(d); sau = json.loads((d / "tien-do.json").read_text(encoding="utf-8")) if (d / "tien-do.json").exists() else {}
        loi = [t for t, sai in {"không bị tắt đúng chỗ": a.returncode != 137, "chạy tiếp không xong": b.returncode != 0, "mã cuối khác bản chạy liền": b.returncode == 0 and ma(d) != chuan, "làm lại bước đã xong": bool(set(goi(d)[len(truoc):]) & set(xong)), "tính thiếu lượt": sau.get("luot", 0) < len(goi(d)), "tính dư quá một lượt": sau.get("luot", 0) > len(goi(d)) + 1}.items() if sai]
        return f"{luc} lần ghi {k}: {', '.join(loi)}; {(b.stdout + b.stderr).strip()[-160:]}" if loi else None
    viec = [(k, luc) for k in range(1, n + 1) for luc in ("truoc", "sau")]
    with cf.ThreadPoolExecutor(10) as ex: hong = [x for x in ex.map(mot, viec) if x]
print(*hong, sep="\n"); print(f"Một lần chạy trọn đổi tên trên đĩa {n} lần. Tắt trước và sau từng lần: {len(viec) - len(hong)}/{len(viec)} chạy tiếp tới xong, mã cuối y hệt bản chạy liền, không làm lại bước đã xong, không tính thiếu lượt"); sys.exit(bool(hong))
