"""Thử các phần thêm ở bản 3.0.0: hủy duyệt, giờ duyệt, giờ sửa phim, chữ ký gắn kết quả kiểm."""
import datetime, json, os, re, stat, subprocess, sys, tempfile, time
from pathlib import Path
import san
from goi import loi_nhan
sys.stdout.reconfigure(encoding="utf-8"); MA = san.SKILL / "scripts"; hong = 0; T = "tap/01"
co = san.KHO_KHOA / "co"; subprocess.run([san.ssh(), "-q", "-t", "ed25519", "-N", "mat-khau-thu", "-f", str(co)], check=True)
hoi = san.KHO_KHOA / ("hoi.cmd" if os.name == "nt" else "hoi.sh"); hoi.write_text("@echo mat-khau-thu\n" if os.name == "nt" else "#!/bin/sh\necho mat-khau-thu\n"); hoi.chmod(0o700)


def bao(ten, dat, them=""):
    global hong; hong += not dat; print(("đạt  " if dat else "HỎNG ") + ten + (f" | {them}" if them else ""))


def lenh(t, tep, *ts):
    r = subprocess.run([sys.executable, "-B", str(MA / f"{tep}.py"), *ts], cwd=t, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8"); return r.returncode, r.stdout + r.stderr


def duyet(t, tap=T):
    """Giả lập người duyệt gõ DUYET và mật khẩu của khóa tạm."""
    m = f"import sys, pathlib, builtins; sys.path.insert(0, {str(MA)!r}); import duyet; duyet.KHOA = pathlib.Path({str(co)!r}); sys.stdin = type('T', (), {{'isatty': lambda s: True}})(); sys.argv = ['duyet', {tap!r}]; builtins.input = lambda *a: 'DUYET'; duyet.main()"
    r = subprocess.run([sys.executable, "-B", "-c", m], cwd=t, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=30, env={**os.environ, "SSH_ASKPASS": str(hoi), "SSH_ASKPASS_REQUIRE": "force", "DISPLAY": "x"}); return r.returncode, r.stdout + r.stderr


def exe_gia(noi):
    """Bản sao một chương trình Windows luôn trả mã 0, đóng vai ssh-keygen giả."""
    import shutil; d = noi / "System32/OpenSSH"; d.mkdir(parents=True); shutil.copy(Path(os.environ["SystemRoot"]) / "System32/rundll32.exe", d / "ssh-keygen.exe")


def KY(luc):
    f = san.KHO_KHOA / "nhanh"; f.write_bytes(loi_nhan(T, san.ma(san.PHIM["01"]), san.ma(san.mo_ta("01").encode()), san.ma_kiem("01"), luc)); Path(str(f) + ".sig").unlink(missing_ok=True)
    subprocess.run([san.ssh(), "-q", "-Y", "sign", "-f", str(san.KHO_KHOA / "that"), "-n", "duyet-phim", str(f)], check=True, capture_output=True); return Path(str(f) + ".sig").read_text(encoding="utf-8")


def moi():
    t = tempfile.TemporaryDirectory(); g = Path(t.name); san.dung(g, False)
    (g / "ho-so/nguoi-duyet.txt").write_text("nguoi-duyet " + " ".join(Path(str(co) + ".pub").read_text(encoding="utf-8").split()[:2]) + "\n", encoding="utf-8"); return t, g


def sua(f, **k): d = json.loads(f.read_text(encoding="utf-8")); d.update(k); f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


t, g = moi(); d = g / T; m, o = duyet(g); dj = d / "duyet.json"
bao("duyệt xong có ghi giờ duyệt", m == 0 and re.search(r"\d\d:\d\d ngày \d\d/\d\d/\d{4}", o.splitlines()[-1]) and "luc_duyet" in json.loads(dj.read_text(encoding="utf-8")), o.splitlines()[-1])
bao("màn hình duyệt báo giờ phim được sửa lần cuối", "sửa lần cuối lúc" in o)
m, o = lenh(g, "goi", T, "tiktok"); bao("đóng gói in ra giờ duyệt", m == 0 and "Duyệt lúc" in o, o.splitlines()[0]); lenh(g, "goi", T, "youtube")
cu = dj.read_text(encoding="utf-8"); goc = (d / "xem-thu.mp4").read_bytes()
sua(dj, luc_duyet="2020-01-01T00:00:00.000+07:00"); m, o = lenh(g, "goi", T, "tiktok"); bao("sửa lùi giờ duyệt thì từ chối", m == 2 and "chữ ký" in o, o.splitlines()[0]); dj.write_text(cu, encoding="utf-8")
kj = d / "kiem.json"; k = kj.read_text(encoding="utf-8"); sua(kj, luc="2027-01-01 08:00"); m, o = lenh(g, "goi", T, "tiktok"); bao("kiểm lại ra kết quả y hệt thì chữ ký vẫn dùng được", m == 0, o.splitlines()[0])
sua(kj, loi=["khác"]); m, o = lenh(g, "goi", T, "tiktok"); bao("sửa kết quả kiểm sau khi duyệt thì từ chối", m == 2, o.splitlines()[0]); kj.write_text(k, encoding="utf-8")

m, o = lenh(g, "huy", T); n = san.chup(g); bao("hủy: chữ ký và cả hai gói rời khỏi chỗ cũ", m == 0 and not dj.exists() and not any("goi-dang/" in x for x in n), o.splitlines()[0])
bao("hủy: không mất tệp nào, phim gốc còn nguyên", sum("/da-huy/" in x for x in n) == 5 and (d / "xem-thu.mp4").read_bytes() == goc)
m, o = lenh(g, "goi", T, "tiktok"); bao("hủy rồi thì không đóng gói được", m == 2, o.splitlines()[0])
dj.write_text(cu, encoding="utf-8"); m, o = lenh(g, "goi", T, "tiktok"); bao("chép lại chữ ký cũ sau khi hủy vẫn bị từ chối", m == 2 and "đã bị hủy" in o, o.splitlines()[0])
m, o = duyet(g); m2, o2 = lenh(g, "goi", T, "tiktok"); bao("duyệt lại sau khi hủy thì đóng gói được", m == m2 == 0, o2.splitlines()[0])
m, o = lenh(g, "huy", T); bao("hủy lần hai vẫn được", m == 0, o.splitlines()[0]); m, o = lenh(g, "huy", T); bao("không còn gì để dời thì nói rõ", m == 0 and "không có chữ ký hay gói nào" in o, o.splitlines()[0]); t.cleanup()

t, g = moi(); duyet(g); so = g / T / "huy-duyet.json"; so.write_text('{"luc": "2020-01-01T00:00:00.000+07:00", "lan_duyet_da_huy": []}'); so.chmod(stat.S_IREAD)
m, o = lenh(g, "huy", T); m2, _ = lenh(g, "goi", T, "tiktok"); bao("vòng 5: không ghi được giờ hủy thì nói rõ là CHƯA hủy", m == 2 and "CHƯA hủy" in o and "hết hiệu lực" not in o and m2 == 0, o.splitlines()[0]); so.chmod(stat.S_IREAD | stat.S_IWRITE); t.cleanup()

t, g = moi(); f = g / "ho-so/nguoi-duyet.txt"; giu = f.read_text(encoding="utf-8"); duyet(g)      # máy người duyệt chạy nhanh 10 phút
that = (g / T / "duyet.json"); nhanh = (datetime.datetime.now().astimezone() + datetime.timedelta(minutes=10)).isoformat(timespec="milliseconds")
f.write_text("nguoi-duyet " + " ".join((san.KHO_KHOA / "that.pub").read_text(encoding="utf-8").split()[:2]) + "\n", encoding="utf-8"); that.write_text(json.dumps({"trang_thai": "da_duyet", "sha256": san.ma(san.PHIM["01"]), "sha256_mo_ta": san.ma(san.mo_ta("01").encode()), "luc_duyet": nhanh, "chu_ky": KY(nhanh)}), encoding="utf-8")
cu = that.read_text(encoding="utf-8"); a, _ = lenh(g, "goi", T, "tiktok"); lenh(g, "huy", T); that.write_text(cu, encoding="utf-8"); m, o = lenh(g, "goi", T, "tiktok"); bao("vòng 5: đồng hồ người duyệt chạy nhanh, chữ ký đã hủy vẫn không dùng lại được", a == 0 and m == 2 and "bị hủy" in o, o.splitlines()[0])
m, o = lenh(g, "huy", T); bao("vòng 5: lời in nhắc máy khác cũng phải hủy", "Máy khác" in o)
f.unlink(); that.write_text(cu, encoding="utf-8"); m, o = lenh(g, "goi", T, "tiktok"); bao("vòng 5: thiếu tệp người duyệt thì báo đúng lý do", m == 2 and "nguoi-duyet.txt" in o.splitlines()[0], o.splitlines()[0]); t.cleanup()
t, g = moi(); duyet(g); f = g / T / "duyet.json"; cu = f.read_text(encoding="utf-8"); f.unlink(); m, o = lenh(g, "huy", T); f.write_text(cu, encoding="utf-8"); m2, o2 = lenh(g, "goi", T, "tiktok")
bao("vòng 6: hủy trước khi nhận chữ ký từ máy khác, chữ ký tới sau vẫn bị từ chối", m2 == 2 and "bị hủy" in o2, o.splitlines()[0]); t.cleanup()
if os.name == "nt":
    t, g = moi(); duyet(g); sua(g / T / "duyet.json", chu_ky="x"); exe_gia(g / "gia"); r = subprocess.run([sys.executable, "-B", str(MA / "goi.py"), T, "tiktok"], cwd=g, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "SystemRoot": str(g / "gia")})
    bao("vòng 6: đổi SystemRoot trỏ tới ssh-keygen giả thì chữ ký bịa vẫn bị từ chối", r.returncode == 2 and "chữ ký" in r.stdout, (r.stdout + r.stderr).splitlines()[0]); t.cleanup()
lot = []
for e in ("ℹ️ Tập 1", "\U0001f3f4\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f Tập 1", "🫠 1️⃣ ↔️ 👩🏽‍🚀"):
    t, g = moi(); (g / T / "mo-ta.txt").write_text(e, encoding="utf-8"); m, o = lenh(g, "goi", T, "tiktok"); lot += [e] if "ký tự ẩn" in o else []; t.cleanup()
t, g = moi(); (g / T / "mo-ta.txt").write_text("Tập 1 \U000e0067\U000e0062 hết", encoding="utf-8"); m, o = lenh(g, "goi", T, "tiktok"); t.cleanup(); bao("vòng 5: nhận ℹ️ và cờ vùng, vẫn chặn ký tự tag đứng lẻ", not lot and "ký tự ẩn" in o, " ".join(lot))

t, g = moi(); truoc = san.chup(g)
for ts in (["tap/../.."], ["tap/99"], []): m, o = lenh(g, "huy", *ts); bao(f"hủy với tham số sai {ts}: từ chối, không đổi tệp", m == 2 and san.chup(g) == truoc, o.splitlines()[0])
(g / "ngoai").mkdir(); (g / "ngoai/quy.txt").write_text("giu")
if os.name == "nt": import _winapi; _winapi.CreateJunction(str(g / "ngoai"), str(g / T / "goi-dang"))
else: (g / T / "goi-dang").symlink_to(g / "ngoai", True)
m, o = lenh(g, "huy", T); bao("goi-dang là liên kết ra ngoài: không dời tệp ngoài", m == 2 and (g / "ngoai/quy.txt").exists() and (g / T / "duyet.json").exists(), o.splitlines()[0]); t.cleanup()

t, g = moi(); m, o = duyet(g, "tap/03"); bao("phim còn lỗi thì không cho ký", m == 2 and "còn lỗi" in o and "DUYET" not in o, o.splitlines()[-2] if m else o)
m, o = duyet(g, "tap/07"); bao("phim chưa kiểm thì không cho ký", m == 2 and "chưa kiểm" in o)
if os.name == "nt":
    duyet(g); lenh(g, "goi", T, "tiktok")
    with open(g / T / "goi-dang/tiktok/phim.mp4", "rb"): m, o = lenh(g, "huy", T)
    cu2 = next((g / T / "da-huy").rglob("duyet.json"), None); bao("phim trong gói đang mở: báo hủy được một phần", m == 2 and "một phần" in o and cu2, o.splitlines()[0])
    m, o = lenh(g, "huy", T); bao("đóng phim rồi chạy lại thì hủy xong", m == 0 and not (g / T / "goi-dang/tiktok").exists(), o.splitlines()[0])
t.cleanup(); print("Tổng hỏng:", hong); sys.exit(bool(hong))
