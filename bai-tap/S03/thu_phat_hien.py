"""Tái hiện từng phát hiện của phiên soát độc lập. "HỎNG" là lỗi có thật ở bản đang thử, "đạt" là đã hết.
  python thu_phat_hien.py                      thử bản đang có
  SKILL_THU=<thư mục bản cũ> python ...        thử bản khác
  PYTHON_CU=<python 3.9> python ...            thử thêm trên Python cũ"""
import os, re, subprocess, sys, tempfile
from pathlib import Path
import san
sys.stdout.reconfigure(encoding="utf-8"); MA = san.SKILL / "scripts"; hong = 0
co = san.KHO_KHOA / "co"; subprocess.run([san.ssh(), "-q", "-t", "ed25519", "-N", "mat-khau-thu", "-f", str(co)], check=True)
TTY = "sys.stdin = type('T', (), {'isatty': lambda s: True})(); "


def bao(ten, dat, them=""):
    global hong; hong += not dat; print(("đạt  " if dat else "HỎNG ") + ten + (f" | {them}" if them else ""))


def lam(tham_so, truoc="", sua=None, tep="goi", cwd=".", py=sys.executable):
    """Chạy main() của script trong thư mục giả; 'truoc' là mã chèn vào trước để tạo tình huống."""
    with tempfile.TemporaryDirectory() as t:
        goc = Path(t); san.dung(goc, False)
        if sua: sua(goc)
        cu = san.chup(t); ma = f"import sys, os, pathlib, subprocess; sys.path.insert(0, {str(MA)!r}); import goi, {tep}; sys.argv = {[tep, *tham_so]!r}; {truoc}{tep}.main()"
        r = subprocess.run([py, "-B", "-c", ma], cwd=goc / cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=30, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        moi = san.chup(t); return r.returncode, r.stdout, {k: v for k, v in moi.items() if cu.get(k) != v}, (r.stdout.splitlines() or r.stderr.splitlines()[-1:] or [""])[0]


ghi = lambda f, b: lambda t: (t / "tap/01" / f).write_bytes(b); G = "tap/01/goi-dang/tiktok/"; T = ["tap/01", "tiktok"]
KHOA = f"duyet.KHOA = pathlib.Path({str(co)!r}); " + TTY

m, o, moi, c = lam(["--tao-khoa"], KHOA, tep="duyet"); bao("1 --tao-khoa không ghi đè người duyệt đã có", m == 2 and not moi, c)
m, o, moi, c = lam(T, sua=ghi("mo-ta.txt", "Nội dung khác hẳn".encode())); bao("2 mô tả đổi sau khi duyệt thì từ chối", m == 2 and not moi, c)


def noi(t):
    ngoai = t / "ngoai"; ngoai.mkdir(); d = t / "tap/01/goi-dang"
    if os.name == "nt": import _winapi; _winapi.CreateJunction(str(ngoai), str(d))
    else: d.symlink_to(ngoai, True)


m, o, moi, c = lam(T, sua=noi); bao("3 goi-dang là junction hay symlink ra ngoài thì từ chối", m == 2 and not moi, c)
doi = "that = goi.dung; goi.dung = lambda *a: (that(*a), pathlib.Path('tap/01/xem-thu.mp4').write_bytes(b'phim chua duyet'))[0]; "
m, o, moi, c = lam(T, doi); bao("4 phim bị thay giữa lúc kiểm và lúc chép: gói vẫn là bản đã duyệt", moi.get(G + "phim.mp4") in (None, san.PHIM["01"]), c)
m, o, moi, c = lam(T, sua=ghi("mo-ta.txt", "Tập một".encode("utf-16"))); bao("5 mô tả không phải UTF-8: từ chối mã 2, không văng lỗi", m == 2 and not moi, c)


def gia(t):
    f = t / ("ssh-keygen.bat" if os.name == "nt" else "ssh-keygen"); f.write_text("@exit /b 0\n" if os.name == "nt" else "#!/bin/sh\nexit 0\n"); f.chmod(0o700)
    import json; p = t / "tap/01/duyet.json"; d = json.loads(p.read_text(encoding="utf-8")); d["chu_ky"] = "x"; p.write_text(json.dumps(d), encoding="utf-8")


m, o, moi, c = lam(T, "os.environ['SystemRoot'] = 'X:/khong-co'; [os.environ.pop(k) for k in list(os.environ) if k.upper() == 'NODEFAULTCURRENTDIRECTORYINEXEPATH']; ", sua=gia); bao("6 máy thiếu ssh-keygen, tệp giả nằm trong dự án: không chạy tệp giả", m == 2 and not moi, c)
m, o, moi, c = lam(T, sua=lambda t: ((t / G).mkdir(parents=True), (t / G / "phim.mp4").write_bytes(b"cu"), ghi("kiem.json", b'{"so_loi": 2, "sha256": "%s"}' % san.ma(san.PHIM["01"]).encode())(t))); bao("7 từ chối mà còn gói cũ thì cảnh báo", m == 2 and "goi-dang/tiktok" in o, c)
m, o, moi, c = lam(T, sua=ghi("mo-ta.txt", b"")); bao("8 mô tả trống thì từ chối", m == 2 and not moi, c)
m, o, moi, c = lam(["--tao-khoa"], KHOA, sua=lambda t: (t / "ho-so/nguoi-duyet.txt").unlink(), tep="duyet", cwd="tap/01"); bao("9 --tao-khoa chạy sai thư mục thì từ chối", m == 2 and not moi, c)
m, o, moi, c = lam(T, "goi.subprocess = type('S', (), {'run': staticmethod(lambda *a, **k: subprocess.CompletedProcess(a, 255, b'', b'unknown option -- Y'))}); "); bao("10 ssh-keygen quá cũ: nói đúng nguyên nhân, không đổ cho duyet.json", m == 2 and "quá cũ" in o, c)
ngoai = [x for p in san.SKILL.rglob("*.md") for x in re.findall(r"\]\((\.\./[^)]+)\)", p.read_text(encoding="utf-8"))]; bao("11 tài liệu không trỏ ra tệp ngoài gói", not ngoai, ", ".join(ngoai))
chu = (san.SKILL / "SKILL.md").read_text(encoding="utf-8"); bao("12 SKILL.md dặn cách xử lý mọi mã lỗi, máy chỉ có python3, và yêu cầu phiên bản", all(x in chu for x in ("Mã khác", "`python3`", "Python 3.9")))
if os.environ.get("PYTHON_CU"): m, o, moi, c = lam(T, py=os.environ["PYTHON_CU"]); bao("13 đóng gói được trên " + subprocess.run([os.environ["PYTHON_CU"], "-V"], capture_output=True, text=True).stdout.strip(), m == 0 and len(moi) == 2, c)


def hai_khoa(t):      # thêm khóa lạ vào dòng 2 rồi ký bằng khóa lạ
    import json; f = t / "ho-so/nguoi-duyet.txt"; f.write_text(f.read_text(encoding="utf-8") + "nguoi-duyet " + " ".join((san.KHO_KHOA / "la.pub").read_text().split()[:2]) + "\n", encoding="utf-8")
    p = t / "tap/01/duyet.json"; d = json.loads(p.read_text(encoding="utf-8")); d["chu_ky"] = san.ky("tap/01", d["sha256"], "la"); p.write_text(json.dumps(d), encoding="utf-8")


def goi_do(t): import stat; g = t / G; g.mkdir(parents=True); (g / "phim.mp4").write_bytes(b"cu"); (g / "mo-ta.txt").write_bytes(b"cu"); (g / "mo-ta.txt").chmod(stat.S_IREAD)


def bo_ho_so(t): (t / "ho-so/nguoi-duyet.txt").unlink(); (t / "ho-so").rmdir()


m, o, moi, c = lam(T, sua=hai_khoa); bao("14 vòng 2: nguoi-duyet.txt có hai khóa thì từ chối", m == 2 and not moi, c)
for py in filter(None, (sys.executable, os.environ.get("PYTHON_CU"))): m, o, moi, c = lam(["--tao-khoa"], KHOA, sua=bo_ho_so, tep="duyet", py=py); bao(f"15 vòng 2: chưa có thư mục ho-so vẫn tạo được khóa, Python {'cũ' if py != sys.executable else 'mới'}", m == 0 and list(moi) == ["ho-so/nguoi-duyet.txt"], c[:70])
m, o, moi, c = lam(["tap/01", "youtube"], sua=lambda t: ((t / G).mkdir(parents=True), (t / G / "phim.mp4").write_bytes(b"cu"), ghi("mo-ta.txt", b"khac")(t))); bao("16 vòng 2: nhắc cả gói cũ của nền tảng khác", m == 2 and "goi-dang/tiktok" in o, c)
if os.name == "nt": m, o, moi, c = lam(T, sua=goi_do); bao("17 vòng 2: ghi hỏng giữa chừng thì từ chối, phim cũ còn nguyên", m == 2 and G + "phim.mp4" not in moi, c)
m, o, moi, c = lam(T, sua=ghi("mo-ta.txt", "Tập 1\x1b[8m chữ ẩn\x1b[0m".encode())); bao("18 vòng 2: mô tả có ký tự ẩn thì từ chối vì đúng lý do đó", m == 2 and "ký tự ẩn" in o, c)
if os.name == "nt": m, o, moi, c = lam(T, "os.environ['SystemRoot'] = 'X:/khong-co'; that = pathlib.Path.is_file; pathlib.Path.is_file = lambda s: s.as_posix() == '/usr/bin/ssh-keygen' or that(s); "); bao("19 vòng 2: Windows không lấy /usr/bin/ssh-keygen", m == 2 and "không có ssh-keygen" in o, c)
bao("20 vòng 2: SKILL.md dặn không nạp khóa vào ssh-agent", "ssh-add" in chu)


def goi_dung(nen):      # gói của nền tảng khác, đúng bản đang duyệt
    def f(t): g = t / f"tap/01/goi-dang/{nen}"; g.mkdir(parents=True); (g / "phim.mp4").write_bytes(san.PHIM["01"]); (g / "mo-ta.txt").write_bytes((san.mo_ta("01") + "\n\nPhim có sử dụng AI.\n").encode())
    return f


V3 = "goi.NEN_TANG['tiktok'] = 10; "
m, o, moi, c = lam(T, V3, sua=goi_dung("youtube")); bao("21 vòng 3: từ chối vì mô tả dài thì không chê gói đang đúng bản", m == 2 and "goi-dang/youtube" not in o, c)
m, o, moi, c = lam(["tap/01", "youtube"], sua=lambda t: ((t / G).mkdir(parents=True), (t / G / "phim.mp4").write_bytes(b"cu"))); bao("22 vòng 3: xong nền tảng này thì nhắc gói khác bản của nền tảng kia", m == 0 and "goi-dang/tiktok" in o, c)
an = [x for x in ("\u3164", "\U000e0100", "a\u200db", "\u2028") if "ký tự ẩn" not in lam(T, sua=ghi("mo-ta.txt", f"Tập 1 {x} hết".encode()))[1]]; bao("23 vòng 3: bắt các ký tự ẩn khác", not an, " ".join(f"lọt U+{ord(x[-1]):04X}" for x in an))
ok = [x for x in ("👨‍👩‍👧", "❤️", "👩🏽‍🚀", "🇻🇳") if "ký tự ẩn" in lam(T, sua=ghi("mo-ta.txt", f"Tập 1 {x} hết".encode()))[1]]; bao("đối chứng: emoji thường và emoji ghép không bị chặn nhầm", not ok, " ".join(ok))
m, o, moi, c = lam(T, sua=ghi("kiem.json", b'{"so_loi": false, "sha256": "%s"}' % san.ma(san.PHIM["01"]).encode())); bao("24 vòng 3: so_loi là false thì từ chối", m == 2 and not moi, c)


def lien_ket(t): g = t / G; g.mkdir(parents=True); (t / "quy.txt").write_bytes(b"giu"); os.link(t / "quy.txt", g / "phim.tam")


m, o, moi, c = lam(T, sua=lien_ket); bao("25 vòng 3: hard link đặt sẵn không làm ghi đè tệp ngoài", m == 0 and "quy.txt" not in moi, c)
with tempfile.TemporaryDirectory() as t:
    san.dung(t, False); import json; p = Path(t) / "tap/01/duyet.json"; d = json.loads(p.read_text(encoding="utf-8")); d["chu_ky"] = "\ud800"; p.write_text(json.dumps(d), encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", str(MA / "goi.py"), *T], cwd=t, capture_output=True, text=True, encoding="utf-8"); bao("26 vòng 3: lỗi bất ngờ cũng thành từ chối mã 2", r.returncode == 2, (r.stdout + r.stderr).strip().splitlines()[-1])
SAI_MK = KHOA + "import builtins; builtins.input = lambda *a: 'DUYET'; "
def ky_co(t): (t / "ho-so/nguoi-duyet.txt").write_text("nguoi-duyet " + " ".join(Path(str(co) + ".pub").read_text().split()[:2]) + "\n", encoding="utf-8")
os.environ.update(SSH_ASKPASS="khong-co", SSH_ASKPASS_REQUIRE="force"); m, o, moi, c = lam(["tap/02"], SAI_MK, sua=ky_co, tep="duyet"); bao("27 vòng 3: ký không được thì từ chối, có hướng dẫn", m == 2 and "chưa ký được" in o, o.splitlines()[-2] if m == 2 else c)
bao("28 vòng 3: người duyệt thấy cả câu nhãn AI sẽ đăng", "Phim có sử dụng AI." in o)
bao("29 vòng 3: SKILL.md nói số tập hai chữ số, tệp nguồn, báo dấu khóa", all(x in chu for x in ("hai chữ số", "xem-thu.mp4", "dấu khóa của người duyệt")))
m, o, moi, c = lam(["tap/02", "tiktok"]); bao("30 vòng 3: lệnh duyệt in ra dặn chạy từ gốc dự án", "từ gốc dự án" in o, c)
m, o, moi, c = lam(["--tao-khoa"], KHOA, sua=lambda t: (t / "ho-so/nguoi-duyet.txt").unlink(), tep="duyet"); bao("đối chứng: dự án chưa có người duyệt thì tạo được", m == 0 and list(moi) == ["ho-so/nguoi-duyet.txt"], c[:60])
m, o, moi, c = lam(T); bao("đối chứng: tập hợp lệ vẫn đóng gói được", m == 0 and len(moi) == 2, c)
print("Tổng hỏng:", hong); sys.exit(bool(hong))
