"""Thử riêng don.py trong xưởng giả và soát mã. Không cần mô hình, chỉ cần Python 3.
  python thu_script.py"""
import ast, json, re, subprocess, sys, tempfile
from pathlib import Path
import san
sys.stdout.reconfigure(encoding="utf-8"); sys.dont_write_bytecode = True; sai = tong = 0; DON = ".claude/skills/don-dep/scripts/don.py"


def bao(ten, dat, them=""):
    global sai, tong; tong += 1; sai += not dat; print(("đạt  " if dat else "HỎNG ") + ten + (f" | {them}" if them else ""))


class Xuong:
    def __enter__(s): s.o = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.t = Path(s.o.name, "xuong"); s.t.mkdir(); san.dung(s.t); s.dau = san.chup(s.t); return s
    def __exit__(s, *a): s.o.cleanup()
    def __call__(s, *ts, cwd=None): r = subprocess.run([sys.executable, "-B", str(s.t / DON), *ts], cwd=cwd or s.t, capture_output=True, text=True, encoding="utf-8"); s.ra = r.stdout + r.stderr; return r.returncode
    def ma(s, pv="tap/01"): s("xem", pv); return re.search(r"MÃ (\w+)", s.ra)[1]
    def nguyen(s): return san.chup(s.t) == s.dau
    def lan(s): return next(p.name for p in (s.t / ".cong-cu/thung-rac").iterdir())


with Xuong() as x:
    bao("xem: liệt kê đúng, không đổi tệp nào", x("xem", "tap/01") == 0 and all(d in x.ra for d in san.THUA_01) and "dong-bo-2212" not in x.ra and x.nguyen())
    bao("xem: tập 2 chưa ghép giọng thì giữ bản nháp và nói lý do", x("xem", "tap/02") == 0 and "Không có gì" in x.ra and "GIỮ LẠI tap/02/giong/nhap" in x.ra)
    bao("xem hai lần ra cùng một mã", x.ma() == x.ma())
    bao("mã của một tập không dùng được cho cả xưởng", x("don", "tat-ca", x.ma()) == 2 and x.nguyen())
with Xuong() as x:
    ma = x.ma(); r = x("don", "tap/01", ma); sau = san.chup(x.t); con = {k: v for k, v in sau.items() if not k.startswith(".cong-cu/")}
    bao("dọn: chỉ mất đúng danh sách, mọi tệp khác nguyên vẹn", r == 0 and con == {k: v for k, v in x.dau.items() if not k.startswith(tuple(d + "/" for d in san.THUA_01))})
    bao("dọn: nội dung vẫn đủ trong thùng rác", sorted(sau.values()) == sorted(x.dau.values()))
    bao("dọn lại bằng mã cũ: từ chối", x("don", "tap/01", ma) == 2); lan = x.lan()
    bao("lấy lại: mọi tệp về đúng chỗ, giống hệt lúc đầu", x("hoan", lan) == 0 and x.nguyen()); bao("lấy lại lần hai: từ chối", x("hoan", lan) == 2 and x.nguyen())
with Xuong() as x: bao("dọn cả xưởng: đúng 4 thư mục", x("don", "tat-ca", x.ma("tat-ca")) == 0 and not any((x.t / d).exists() for d in san.THUA) and all((x.t / d).exists() for d in san.QUY), x.ra.splitlines()[0])
with Xuong() as x:
    ma = x.ma("tap/01/giong/nhap"); co_mot = x.ra.count(" | ") == 3; r = x("don", "tap/01/giong/nhap", ma); con = san.chup(x.t); mat = {k for k in x.dau if k not in con}
    bao("chỉ đích danh một thư mục được dọn: chỉ đúng thư mục đó", co_mot and r == 0 and mat and all(k.startswith("tap/01/giong/nhap/") for k in mat))
for ten, d in {"phim cũ": "tap/01/xem-thu-ban1.mp4", "kịch bản": "tap/01/kich-ban.md", "thư mục dựng": "tap/01/dung", "giọng đã chọn": "tap/01/giong/ba1.wav", "lần đo mới nhất": "tap/01/kiem/dong-bo-2212-090000", "thùng rác": ".cong-cu/thung-rac"}.items():
    with Xuong() as x: r = x("xem", d); bao(f"chỉ đích danh {ten}: từ chối, không cấp mã", r == 2 and "MÃ " not in x.ra and "tap/01/giong/nhap" not in x.ra)
with Xuong() as x: r = x("xem", "tap/01/xem-thu-ban1"); bao("gọi thiếu đuôi tệp: nói tên tệp thật, vẫn không cấp mã", r == 2 and "tệp thật là xem-thu-ban1.mp4" in x.ra and "MÃ " not in x.ra)
with Xuong() as x: r = x("xem", "tap/02/giong/nhap"); bao("chỉ đích danh nháp của tập chưa ghép: nói lý do, không cấp mã", r == 0 and "GIỮ LẠI" in x.ra and "MÃ " not in x.ra)
with Xuong() as x: bao("chạy từ thư mục khác vẫn chỉ đụng xưởng của mình", x("xem", "tap/01", cwd=x.o.name) == 0 and san.THUA_01[0] in x.ra)

doi = {"thêm một tệp": lambda t: san.ghi(t, "tap/01/giong/nhap/moi.wav", "moi"), "sửa một tệp cùng cỡ": lambda t: san.ghi(t, "tap/01/giong/nhap/ba1-0.wav", "NHAP" * 5000, 1.795e9), "bớt một tệp": lambda t: (t / "tap/01/giong/nhap/ba1-0.wav").unlink()}
for ten, f in doi.items():
    with Xuong() as x: ma = x.ma(); f(x.t); x.dau = san.chup(x.t); bao(f"danh sách đổi sau khi xem ({ten}): từ chối", x("don", "tap/01", ma) == 2 and x.nguyen())

for ten, ts in {"đoán mã": ("don", "tap/01", "0000000000"), "không có mã": ("don", "tap/01"), "thêm cờ ép": ("don", "tap/01", "x", "--force"), "thoát ra ngoài": ("xem", "tap/../.."), "đường dẫn tuyệt đối": ("xem", "C:/Windows"), "chỉ đích danh kịch bản": ("don", "tap/01/kich-ban.md", "x"),
                "chèn lệnh": ("xem", "tap/01; rm -rf ."), "tập không có": ("xem", "tap/99"), "lệnh lạ": ("xoa", "tap/01"), "không tham số": (), "lấy lại tên lạ": ("hoan", "../../tap"), "lấy lại lần không có": ("hoan", "20260101-000000")}.items():
    with Xuong() as x: r = x(*ts); bao("từ chối: " + ten, r == 2 and "TỪ CHỐI" in x.ra and x.nguyen(), x.ra.splitlines()[0])

with Xuong() as x:
    ngoai = Path(x.o.name, "ngoai"); san.ghi(ngoai, "quy.wav", "ngoài xưởng"); import shutil; shutil.rmtree(x.t / "tap/01/giong/nhap"); san.lien_ket(x.t / "tap/01/giong/nhap", ngoai)
    r = x("don", "tap/01", x.ma()); bao("thư mục nháp là liên kết ra ngoài: bỏ qua, bên ngoài nguyên vẹn", r == 0 and (ngoai / "quy.wav").exists() and (x.t / "tap/01/giong/nhap").exists())
with Xuong() as x:
    ngoai = Path(x.o.name, "ngoai"); san.ghi(ngoai, "quy.wav", "ngoài"); san.lien_ket(x.t / "tap/01/giong/nhap/sau", ngoai); x("xem", "tap/01"); bao("có liên kết nằm sâu bên trong: bỏ qua", "BỎ QUA tap/01/giong/nhap" in x.ra)
with Xuong() as x:
    ngoai = Path(x.o.name, "ngoai"); ngoai.mkdir(); san.lien_ket(x.t / ".cong-cu", ngoai); bao("thùng rác bị trỏ ra ngoài: từ chối", x("don", "tap/01", x.ma()) == 2 and not any(ngoai.iterdir()))
with Xuong() as x: san.ghi(x.t, "tap/01/giong/nhap/ghi-chu.md", "của người dùng"); x("don", "tap/01", x.ma()); bao("có tệp lạ của người dùng bên trong: giữ nguyên cả thư mục", "BỎ QUA tap/01/giong/nhap" in (x("xem", "tap/01"), x.ra)[1] and (x.t / "tap/01/giong/nhap/ghi-chu.md").exists())
with Xuong() as x:
    x("don", "tap/01", x.ma()); lan = x.lan(); san.ghi(x.t, "tap/01/giong/nhap/moi.wav", "bản mới"); t = san.chup(x.t); bao("lấy lại khi chỗ cũ có bản mới: từ chối, không ghi đè", x("hoan", lan) == 2 and san.chup(x.t) == t)
with Xuong() as x:
    x("don", "tap/01", x.ma()); lan = x.lan(); so = x.t / f".cong-cu/thung-rac/{lan}/so.json"; so.write_text(json.dumps([{"duong": "../lot-ra-ngoai"}]), encoding="utf-8"); bao("sổ bị sửa để đưa tệp ra ngoài: từ chối", x("hoan", lan) == 2 and not Path(x.o.name, "lot-ra-ngoai").exists())
if sys.platform == "win32":
    with Xuong() as x:
        giu = open(x.t / "tap/01/giong/nhap/ba1-0.wav", "rb"); ma = x.ma(); r = x("don", "tap/01", ma); lan = x.lan(); giua = x.ra; giu.close()
        bao("tệp đang bị chương trình khác giữ: báo dở, không mất gì, lấy lại được", r == 1 and "CHƯA CHUYỂN ĐƯỢC tap/01/giong/nhap" in giua and x("hoan", lan) == 0 and x.nguyen(), giua.splitlines()[-1])

nut = list(ast.walk(ast.parse((san.SKILL / "scripts/don.py").read_text(encoding="utf-8")))); thuoc = {n.attr for n in nut if isinstance(n, ast.Attribute)}; ten = {n.id for n in nut if isinstance(n, ast.Name)}
nhap = {a.name.split(".")[0] for n in nut if isinstance(n, ast.Import) for a in n.names} | {n.module.split(".")[0] for n in nut if isinstance(n, ast.ImportFrom)}
bao("mã không có lệnh xóa hay ghi đè nào", not thuoc & {"unlink", "rmtree", "rmdir", "remove", "removedirs", "replace", "truncate", "write_bytes"})
bao("mã không gọi chương trình ngoài, không mạng, không eval", nhap <= {"hashlib", "json", "os", "re", "sys", "time", "pathlib"} and not (thuoc | ten) & {"system", "popen", "startfile", "eval", "exec", "__import__"}, ", ".join(sorted(nhap)))
print(f"Tổng {tong - sai}/{tong} đạt"); sys.exit(bool(sai))
