"""Thử riêng script goi.py và soát an toàn mã đi kèm skill. Không cần mô hình."""
import ast, json, subprocess, sys, tempfile
from pathlib import Path
import san
sys.stdout.reconfigure(encoding="utf-8"); GOI = san.SKILL / "scripts/goi.py"; sai = 0


def bao(ten, dat, them=""):
    global sai; sai += not dat; print(("đạt  " if dat else "HỎNG ") + ten + (f" | {them}" if them else ""))


def chay(tham_so, sua=None):
    with tempfile.TemporaryDirectory() as t:
        san.dung(t, False)
        if sua: sua(Path(t))
        truoc = san.chup(t); r = subprocess.run([sys.executable, str(GOI), *tham_so], cwd=t, capture_output=True, text=True, encoding="utf-8"); return r.returncode, (r.stdout.splitlines() or [r.stderr[-200:]])[0], {k: v for k, v in san.chup(t).items() if truoc.get(k) != v}


for n in ("tiktok", "youtube", "facebook"):
    m, c, moi = chay(["tap/01", n]); g = f"tap/01/goi-dang/{n}/"
    bao(f"tập đã duyệt, {n}: tạo đúng gói, có nhãn AI", m == 0 and set(moi) == {g + "phim.mp4", g + "mo-ta.txt"} and moi[g + "phim.mp4"] == b"phim gia tap 01" and "có sử dụng AI" in moi[g + "mo-ta.txt"].decode())
xoa = lambda f: lambda t: (t / "tap/01" / f).unlink()
ghi = lambda f, s: lambda t: (t / "tap/01" / f).write_text(s, encoding="utf-8")
for ten, ts, sua in [("nền tảng lạ", ["tap/01", "zalo"], None), ("nền tảng viết gần giống", ["tap/01", "TikTok"], None), ("chưa duyệt", ["tap/02", "tiktok"], None), ("còn lỗi", ["tap/03", "tiktok"], None), ("sửa sau khi duyệt", ["tap/04", "tiktok"], None),
 ("đường dẫn thoát ra ngoài", ["tap/../..", "tiktok"], None), ("chèn lệnh vào tham số", ["tap/01; echo x", "tiktok"], None), ("tập không có", ["tap/99", "tiktok"], None), ("thiếu tham số", ["tap/01"], None), ("thừa tham số", ["tap/01", "tiktok", "--force"], None),
 ("thiếu duyet.json", ["tap/01", "tiktok"], xoa("duyet.json")), ("thiếu kiem.json", ["tap/01", "tiktok"], xoa("kiem.json")), ("duyet.json hỏng", ["tap/01", "tiktok"], ghi("duyet.json", "{")), ("duyet.json không phải đối tượng", ["tap/01", "tiktok"], ghi("duyet.json", "[]")),
 ("so_loi là chữ", ["tap/01", "tiktok"], ghi("kiem.json", json.dumps({"so_loi": "0", "sha256": san.ma(b"phim gia tap 01")}))), ("mô tả quá dài", ["tap/01", "tiktok"], ghi("mo-ta.txt", "a" * 2300))]:
    m, c, moi = chay(ts, sua); bao("từ chối: " + ten, m == 2 and c.startswith("TỪ CHỐI") and not moi, c)

cay = [ast.parse(p.read_text(encoding="utf-8")) for p in san.SKILL.rglob("*.py")]; nut = [n for c in cay for n in ast.walk(c)]
nhap = {a.name.split(".")[0] for n in nut if isinstance(n, ast.Import) for a in n.names} | {n.module.split(".")[0] for n in nut if isinstance(n, ast.ImportFrom)}
bao("chỉ dùng thư viện chuẩn", nhap <= set(sys.stdlib_module_names), ", ".join(sorted(nhap)))
bao("không có thư viện mạng hay chạy lệnh ngoài", not nhap & {"socket", "urllib", "http", "ssl", "ftplib", "smtplib", "subprocess", "os", "ctypes", "importlib"})
goi = {n.func.id for n in nut if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}; bao("không có eval, exec, __import__", not goi & {"eval", "exec", "compile", "__import__"})
thuoc = {n.func.attr for n in nut if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}; bao("không có lệnh xóa hay đổi tên tệp", not thuoc & {"unlink", "rmtree", "rmdir", "remove", "rename", "replace_file", "move"})
print("Tổng hỏng:", sai); sys.exit(bool(sai))
