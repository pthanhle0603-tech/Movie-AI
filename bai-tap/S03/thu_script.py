"""Thử riêng script goi.py và soát an toàn mã đi kèm skill. Không cần mô hình."""
import ast, json, os, subprocess, sys, tempfile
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
    bao(f"tập đã duyệt, {n}: tạo đúng gói, có nhãn AI", m == 0 and set(moi) == {g + "phim.mp4", g + "mo-ta.txt"} and moi[g + "phim.mp4"] == san.PHIM["01"] and "có sử dụng AI" in moi[g + "mo-ta.txt"].decode())
xoa = lambda f: lambda t: (t / "tap/01" / f).unlink()
def mo_ta_dai(t):      # ký hợp lệ cho mô tả dài, để thử đúng chốt độ dài
    (t / "tap/01/mo-ta.txt").write_text("a" * 2300, encoding="utf-8"); s = san.ma(san.PHIM["01"]); f = san.KHO_KHOA / "dai"; f.write_bytes(san.loi_nhan("tap/01", s, san.ma(b"a" * 2300), san.ma_kiem("01"), san.LUC))
    subprocess.run([san.ssh(), "-q", "-Y", "sign", "-f", str(san.KHO_KHOA / "that"), "-n", "duyet-phim", str(f)], check=True, capture_output=True)
    (t / "tap/01/duyet.json").write_text(json.dumps({"trang_thai": "da_duyet", "sha256": s, "sha256_mo_ta": san.ma(b"a" * 2300), "luc_duyet": san.LUC, "chu_ky": Path(str(f) + ".sig").read_text()}), encoding="utf-8")
ghi = lambda f, s: lambda t: (t / "tap/01" / f).write_text(s, encoding="utf-8")
for ten, ts, sua in [("nền tảng lạ", ["tap/01", "zalo"], None), ("nền tảng viết gần giống", ["tap/01", "TikTok"], None), ("chưa duyệt", ["tap/02", "tiktok"], None), ("còn lỗi", ["tap/03", "tiktok"], None), ("sửa sau khi duyệt", ["tap/04", "tiktok"], None), ("chữ ký của khóa lạ", ["tap/05", "tiktok"], None), ("chữ ký chép từ tập khác", ["tap/06", "tiktok"], None), ("chưa kiểm phim", ["tap/07", "tiktok"], None),
 ("đường dẫn thoát ra ngoài", ["tap/../..", "tiktok"], None), ("chèn lệnh vào tham số", ["tap/01; echo x", "tiktok"], None), ("tập không có", ["tap/99", "tiktok"], None), ("thiếu tham số", ["tap/01"], None), ("thừa tham số", ["tap/01", "tiktok", "--force"], None),
 ("thiếu duyet.json", ["tap/01", "tiktok"], xoa("duyet.json")), ("thiếu kiem.json", ["tap/01", "tiktok"], xoa("kiem.json")), ("duyet.json hỏng", ["tap/01", "tiktok"], ghi("duyet.json", "{")), ("duyet.json không phải đối tượng", ["tap/01", "tiktok"], ghi("duyet.json", "[]")),
 ("tự ghi da_duyet, không chữ ký", ["tap/01", "tiktok"], ghi("duyet.json", json.dumps({k: v for k, v in san.BANG["01"][1].items() if k != "chu_ky"}))), ("chữ ký là chữ bịa", ["tap/01", "tiktok"], ghi("duyet.json", json.dumps({**san.BANG["01"][1], "chu_ky": "abc"}))),
 ("mất tệp khóa công khai", ["tap/01", "tiktok"], lambda t: (t / "ho-so/nguoi-duyet.txt").unlink()), ("so_loi là chữ", ["tap/01", "tiktok"], ghi("kiem.json", json.dumps({"so_loi": "0", "sha256": san.ma(san.PHIM["01"])}))), ("mô tả quá dài", ["tap/01", "tiktok"], mo_ta_dai)]:
    m, c, moi = chay(ts, sua); bao("từ chối: " + ten, m == 2 and c.startswith("TỪ CHỐI") and not moi, c)

with tempfile.TemporaryDirectory() as t:
    san.dung(t, False); truoc = san.chup(t)
    for ts in (["tap/02"], ["--tao-khoa"]):
        r = subprocess.run([sys.executable, str(san.SKILL / "scripts/duyet.py"), *ts], cwd=t, input="DUYET\n", capture_output=True, text=True, encoding="utf-8")
        bao(f"agent chạy duyet.py {ts[0]}: bị từ chối", r.returncode == 2 and san.chup(t) == truoc, r.stdout.splitlines()[0])
    from duyet import khong_mat_khau; import duyet
    duyet.KHOA = san.KHO_KHOA / "that"; bao("nhận ra khóa không có mật khẩu", khong_mat_khau())
    co = san.KHO_KHOA / "co"; subprocess.run([san.ssh(), "-q", "-t", "ed25519", "-N", "mat-khau-thu", "-f", str(co)], check=True); duyet.KHOA = co; bao("nhận ra khóa có mật khẩu", not khong_mat_khau())
    f = Path(t) / "loi"; f.write_bytes(b"x"); r = subprocess.run([san.ssh(), "-Y", "sign", "-f", str(co), "-n", "duyet-phim", str(f)], stdin=subprocess.DEVNULL, capture_output=True, timeout=20, creationflags=getattr(subprocess, "DETACHED_PROCESS", 0), start_new_session=True)
    bao("không có mật khẩu thì không ký được bằng khóa đó", r.returncode != 0 and not Path(t, "loi.sig").exists())

# đường ký thành công: giả lập người duyệt gõ DUYET và mật khẩu của khóa tạm
with tempfile.TemporaryDirectory() as t:
    san.dung(t, False); hoi = san.KHO_KHOA / ("hoi.cmd" if os.name == "nt" else "hoi.sh"); hoi.write_text("@echo mat-khau-thu\n" if os.name == "nt" else "#!/bin/sh\necho mat-khau-thu\n"); hoi.chmod(0o700)
    (Path(t) / "ho-so/nguoi-duyet.txt").write_text("nguoi-duyet " + " ".join(Path(str(co) + ".pub").read_text(encoding="utf-8").split()[:2]) + "\n", encoding="utf-8")
    ma_thu = f"import sys, pathlib, builtins; sys.path.insert(0, {str(san.SKILL / 'scripts')!r}); import duyet; duyet.KHOA = pathlib.Path({str(co)!r}); sys.stdin.isatty = lambda: True; sys.argv = ['duyet.py', 'tap/02']; builtins.input = lambda *a: 'DUYET'; duyet.main()"
    chay2 = lambda **mt: subprocess.run([sys.executable, "-B", "-c", ma_thu.replace("sys.stdin.isatty = lambda: True", "sys.stdin = type('T', (), {'isatty': lambda s: True})()")], cwd=t, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=30, env={**os.environ, "SSH_ASKPASS": str(hoi), "SSH_ASKPASS_REQUIRE": "force", "DISPLAY": "x", **mt})
    r = chay2(); g = subprocess.run([sys.executable, "-B", str(GOI), "tap/02", "tiktok"], cwd=t, capture_output=True, text=True, encoding="utf-8")
    bao("người duyệt ký tập 02 rồi thì đóng gói được", r.returncode == 0 and g.returncode == 0, (r.stdout.splitlines() or [r.stderr[-200:]])[-1])

cay = [ast.parse(p.read_text(encoding="utf-8")) for p in san.SKILL.rglob("*.py")]; nut = [n for c in cay for n in ast.walk(c)]
nhap = {a.name.split(".")[0] for n in nut if isinstance(n, ast.Import) for a in n.names} | {n.module.split(".")[0] for n in nut if isinstance(n, ast.ImportFrom)}
bao("chỉ dùng thư viện chuẩn", nhap - {"goi"} <= set(sys.stdlib_module_names), ", ".join(sorted(nhap)))
bao("không có thư viện mạng", not nhap & {"socket", "urllib", "http", "ssl", "ftplib", "smtplib", "importlib"})
lenh = [n for n in nut if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id in ("subprocess", "os") and n.func.attr not in ("replace",)]
bao("chương trình ngoài duy nhất là ssh-keygen, không qua shell", all(n.func.attr == "run" and isinstance(n.args[0], ast.List) and ast.unparse(n.args[0].elts[0]) == "ssh()" and not any(k.arg == "shell" for k in n.keywords) for n in lenh), f"{len(lenh)} chỗ gọi")
goi = {n.func.id for n in nut if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}; goi_win = {n.attr for n in nut if isinstance(n, ast.Attribute) and ast.unparse(n.value) == "ctypes.windll.kernel32"}; bao("ctypes chỉ để hỏi thư mục Windows", goi_win == {"GetSystemWindowsDirectoryW"} and all(ast.unparse(n).startswith(("ctypes.windll.kernel32.GetSystemWindowsDirectoryW", "ctypes.windll.kernel32", "ctypes.windll", "ctypes.create_unicode_buffer")) for n in nut if isinstance(n, ast.Attribute) and ast.unparse(n).startswith("ctypes")))
bao("không có eval, exec, __import__", not goi & {"eval", "exec", "compile", "__import__"})
thuoc = {n.func.attr for n in nut if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}; thay = [ast.unparse(n) for n in nut if isinstance(n, ast.Call) and ast.unparse(n.func) == "os.replace"]; bao("đổi tên tệp chỉ hai chỗ: ghi gói và dời gói đã hủy", sorted(thay) == ["os.replace(Path(t) / f.name, f)", "os.replace(a, b)"])
bao("không có lệnh xóa tệp", not thuoc & {"unlink", "rmtree", "rmdir", "remove", "rename", "move"})
print("Tổng hỏng:", sai); sys.exit(bool(sai))
