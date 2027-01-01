"""Bài kiểm của từng phiên. Phiên tự gọi qua tool `kiem`, host chạy lại trước khi nhận, rồi chạy cả ba trên bản đã gộp.
Ví dụ trong tài liệu và trong bản review đều được CHẠY THẬT, kết quả phải khớp từng ký tự.
  python kiem.py <dự án> [<vai> ...]"""
import ast, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parent / "A01"))
from tien_trinh import chay_han_gio
from xuong_ci import soat_ma
GIAY = 20
PHEP = {"ma", "re", "math", "unittest", "unicodedata"}
# Bài thử và ví dụ là mã do phiên viết, và được CHẠY. Bộ soát đọc mã có thể sót đường vòng, nên lúc chạy còn một lớp nữa:
# HA: trước khi chạy mã của phiên, tiến trình tự hạ xuống mức toàn vẹn Thấp của Windows, không nâng lại được. Từ đó Windows cấm nó và mọi tiến trình con ghi lên tệp của người dùng, dù mã lách Python kiểu gì.
# canh(): thêm một lớp trong Python, từ chối ghi, xóa, mở tiến trình, mở mạng, đọc ngoài bản chép. Mã cùng tiến trình có thể lách được lớp này; lớp HA thì không. Ngoài Windows chỉ có lớp này.
HA = """import os, sys
if os.name == "nt":
    import ctypes as c; from ctypes import wintypes as w
    k, a = c.WinDLL("kernel32", use_last_error=True), c.WinDLL("advapi32", use_last_error=True); k.GetCurrentProcess.restype = w.HANDLE; the, sid = w.HANDLE(), c.c_void_p()
    a.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, c.POINTER(w.HANDLE)]; a.ConvertStringSidToSidW.argtypes = [w.LPCWSTR, c.POINTER(c.c_void_p)]; a.SetTokenInformation.argtypes = [w.HANDLE, c.c_int, c.c_void_p, w.DWORD]
    class Nhan(c.Structure): _fields_ = [("sid", c.c_void_p), ("attr", w.DWORD)]
    if not (a.OpenProcessToken(k.GetCurrentProcess(), 0x88, c.byref(the)) and a.ConvertStringSidToSidW("S-1-16-4096", c.byref(sid)) and a.SetTokenInformation(the, 25, c.byref(Nhan(sid, 0x20)), c.sizeof(Nhan) + 12)): sys.exit("KHÔNG HẠ ĐƯỢC QUYỀN, không chạy")
    k.CloseHandle.argtypes = [w.HANDLE]; k.CloseHandle(the); del c, w, k, a, the, sid, Nhan
"""
CHAN = HA + """
def _chan(isinstance=isinstance, set=set, int=int, PermissionError=PermissionError, str=str, nha=tuple(os.path.normcase(os.path.realpath(p)) + os.sep for p in {".", sys.prefix, sys.base_prefix}), thuc=os.path.realpath, hoa=os.path.normcase, ma=os.fsdecode, bat_dau=("subprocess.", "os.", "shutil.", "socket.", "ctypes.", "winreg.", "_winapi.", "signal.", "sqlite3.", "urllib.", "tempfile.", "pty.", "fcntl.", "mmap."), doc=("os.listdir", "os.scandir", "os.walk", "os.fwalk", "os.chdir"), ghi=os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND | getattr(os, "O_TEMPORARY", 0)):
    def canh(ten, ts):
        if ten == "open":
            t, che_do, co = ts
            if isinstance(t, int): return
            if set(che_do or "") & set("wax+") or (co or 0) & ghi: raise PermissionError("bài kiểm không được ghi tệp")
            if not (hoa(thuc(ma(t))) + os_sep).startswith(nha): raise PermissionError("bài kiểm không được đọc tệp ngoài dự án")
        elif ten.startswith(bat_dau) and ten not in doc: raise PermissionError(f"bài kiểm không được dùng {ten}")
    os_sep = os.sep; return canh
sys.addaudithook(_chan()); del _chan
"""
CHAY = CHAN + """import doctest, json, re
sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8"); ra = []
for i, khoi in enumerate(json.load(open("khoi.json", encoding="utf-8"))):
    t = doctest.DocTestParser().get_doctest(khoi, {}, f"ví dụ {i + 1}", None, 0); r = doctest.DocTestRunner(verbose=False, optionflags=doctest.REPORT_ONLY_FIRST_FAILURE); chu = []; r.run(t, out=chu.append); ra.append([r.tries, r.failures, re.sub(r"(?m)^    Traceback .*\\n(?:     .*\\n)+", "", "".join(chu))[-900:]])      # bỏ phần đường dẫn máy, giữ dòng nói lỗi gì
print(json.dumps(ra, ensure_ascii=False))"""


def ham_cong_khai(goc):
    """{(tệp, hàm): [tham số]} đọc từ mã, không chạy mã."""
    ra = {}
    for p in sorted(Path(goc, "ma").glob("*.py")):
        for n in ast.parse(p.read_text(encoding="utf-8")).body:
            if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"): ra[p.stem, n.name] = [a.arg for a in n.args.posonlyargs + n.args.args + n.args.kwonlyargs]
    return ra


def khoi_ma(md): return [(m.group(1).strip().lower(), m.group(2)) for m in re.finditer(r"^```([^\n`]*)\n(.*?)^```[ \t]*$", md, re.M | re.S)]


def soat_bai_thu(chu):
    """unittest có sẵn os, sys bên trong. Chỉ cho dùng unittest.TestCase và unittest.main."""
    if e := soat_ma(chu, PHEP): return e
    cay = ast.parse(chu.encode());      # soát đúng dãy byte Python sẽ chạy, kể cả khi có dòng "# coding:"
    duoc = {id(n.value) for n in ast.walk(cay) if isinstance(n, ast.Attribute) and n.attr in ("TestCase", "main")}
    tron = {id(n.func) for n in ast.walk(cay) if isinstance(n, ast.Call) and not n.args and not n.keywords}
    for n in ast.walk(cay):
        if isinstance(n, ast.ImportFrom) and n.level: return "không dùng import tương đối"
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "unittest" and n.attr == "main" and id(n) not in tron: return "chỉ gọi unittest.main() không tham số"
        if isinstance(n, ast.Import) and (xau := [a.name for a in n.names if a.name.startswith("unittest") and (a.name != "unittest" or a.asname)]): return f"chỉ viết 'import unittest', không import {', '.join(xau)}"
        if isinstance(n, ast.ImportFrom) and n.module.startswith("unittest") and (n.module != "unittest" or {a.name for a in n.names} - {"TestCase"}): return "từ unittest chỉ được lấy TestCase"
        if isinstance(n, ast.Name) and n.id == "unittest" and id(n) not in duoc: return "chỉ dùng được unittest.TestCase và unittest.main"


def chay_tach(goc, chu, tep=()):
    """Chạy một đoạn mã trên bản chép, biến môi trường trống, có CHAN. Trả (mã thoát, stdout, stderr), None nếu quá giờ."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        g = Path(d).resolve() / "g"; shutil.copytree(goc, g, ignore=shutil.ignore_patterns("__pycache__", ".git"))
        for ten, nd in tep: (g / ten).write_text(nd, encoding="utf-8")
        (g / "chay.py").write_text(chu, encoding="utf-8"); mt = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}
        try: ma, ra, loi = chay_han_gio([sys.executable, "-B", "-X", "utf8", "chay.py"], GIAY, cwd=g, env={**mt, "PYTHONHASHSEED": "0"})
        except subprocess.TimeoutExpired: return None
        che = lambda s: re.sub(r"(?i)([a-z]:[\\/]+users[\\/]+)[^\\/\"']+", r"\1<an>", s.replace(str(g) + os.sep, ""))
        return ma, che(ra), che(loi)


def goi_ham(khoi, tep, ten):
    """Ví dụ có gọi đúng ma.<tep>.<ten> không: dò tên từ dòng import tới lời gọi trong cây cú pháp, không tính chú thích, chuỗi hay hàm trùng tên ở tệp khác."""
    import doctest
    try: cay = ast.parse("".join(v.source for v in doctest.DocTestParser().get_examples(khoi)))
    except (ValueError, SyntaxError): return False
    ham, mo = set(), {f"ma.{tep}"}
    for n in ast.walk(cay):
        if isinstance(n, ast.ImportFrom) and n.module == f"ma.{tep}": ham |= {a.asname or a.name for a in n.names if a.name == ten}
        elif isinstance(n, ast.ImportFrom) and n.module == "ma": mo |= {a.asname or a.name for a in n.names if a.name == tep}
        elif isinstance(n, ast.Import): mo |= {a.asname for a in n.names if a.name == f"ma.{tep}" and a.asname}
    return any(isinstance(n, ast.Call) and (ast.unparse(n.func) in ham or isinstance(n.func, ast.Attribute) and n.func.attr == ten and ast.unparse(n.func.value) in mo) for n in ast.walk(cay))


def chay_vi_du(goc, khoi):
    """Chạy từng khối >>> trên bản chép. Trả danh sách lỗi."""
    import doctest
    for i, k in enumerate(khoi, 1):
        if "doctest:" in k: return [f"ví dụ {i}: không dùng chỉ thị doctest"]
        try: vd = doctest.DocTestParser().get_examples(k)
        except ValueError as e: return [f"ví dụ {i}: {e}"]
        if not vd: return [f"ví dụ {i}: khối python phải viết kiểu >>> kèm kết quả, để máy chạy kiểm được"]
        if e := soat_ma("\n".join(v.source for v in vd), PHEP - {"unittest"}): return [f"ví dụ {i}: {e}"]
    for p in sorted(Path(goc, "ma").glob("**/*.py")):
        if e := soat_ma(p.read_bytes(), {"re", "math", "ma", "unicodedata"}): return [f"{p.name}: {e}"]
    if not (kq := chay_tach(goc, CHAY, [("khoi.json", json.dumps(khoi))])): return ["ví dụ chạy quá giờ"]
    ma, ra, loi = kq
    try: kq = json.loads(ra.splitlines()[-1]); assert ma == 0 and len(kq) == len(khoi)
    except (ValueError, IndexError, AssertionError): return [f"không chạy được ví dụ: {loi[-400:]}"]
    return [f"ví dụ {i}:\n{chu}" for i, (_, hong, chu) in enumerate(kq, 1) if hong]


def muc(md, dau): return [(k.split("\n", 1)[0].strip(), k) for k in re.split(rf"^{re.escape(dau)} ", re.sub(r"^```.*?^```[ \t]*$", lambda m: re.sub("^#", "\0#", m.group(), flags=re.M), md, flags=re.M | re.S), flags=re.M)[1:]]


def kiem_test(goc, tep):
    chu = Path(goc, tep).read_text(encoding="utf-8")
    if e := soat_bai_thu(chu): return [e]
    for p in sorted(Path(goc, "ma").glob("**/*.py")):
        if e := soat_ma(p.read_bytes(), {"re", "math", "ma", "unicodedata"}): return [f"{p.name}: {e}"]
    if not (kq := chay_tach(goc, CHAN + 'import unittest\nsys.path.insert(0, ".")\nunittest.main(module=None, argv=["unittest", "discover", "-s", "thu", "-t", "."])')): return ["CI ĐỎ: chạy quá giờ, có thể có vòng lặp vô tận"]
    ma, _, log = kq; xanh = ma == 0 and bool(re.search(r"^Ran [1-9]\d* tests?", log, re.M)) and log.rstrip().endswith("\nOK")      # "OK (skipped=1)" không phải xanh
    return [] if xanh else ["CI ĐỎ\n" + log[-3500:]]


def kiem_tai_lieu(goc, tep):
    md = Path(goc, tep).read_text(encoding="utf-8"); loi = []; khoi = khoi_ma(md); ham = ham_cong_khai(goc); thay = set()
    for dau, than in muc(md, "##"):
        if not (m := re.match(r"`?ma\.(\w+)", dau)): continue
        for d2, t2 in muc(than, "###"):
            if not (h := re.match(r"`?(?:ma\.)?(?:\w+\.)?(\w+)\((.*)\)", d2)): continue
            khoa = (m.group(1), h.group(1))
            if khoa not in ham: loi.append(f"không có hàm ma.{khoa[0]}.{khoa[1]} trong mã"); continue
            try: x = ast.parse(f"def f({h.group(2)}): pass").body[0].args; ts = [a.arg for a in x.posonlyargs + x.args + x.kwonlyargs]
            except SyntaxError: ts = None
            if ts != ham[khoa]: loi.append(f"{khoa[0]}.{khoa[1]}: tham số trong tài liệu không đúng như mã ({', '.join(ham[khoa])})")
            if not any(l in ("python", "py", "pycon") and goi_ham(k, *khoa) for l, k in khoi_ma(t2)): loi.append(f"{khoa[0]}.{khoa[1]}: chưa có ví dụ >>> gọi chính hàm này trong mục của nó")
            thay.add(khoa)
    loi += [f"thiếu mục cho ma.{a}.{b}" for a, b in ham if (a, b) not in thay]
    return loi or chay_vi_du(goc, [k for l, k in khoi if l in ("python", "py", "pycon") or ">>>" in k])


def kiem_review(goc, tep):
    md = Path(goc, tep).read_text(encoding="utf-8"); ds = muc(md, "##"); loi = []; ham = ham_cong_khai(goc)
    if not ds: return [] if "Không có phát hiện nào." in md else ["không thấy phát hiện nào đúng khuôn '## <số>. [mức] <tệp>.<hàm>: <lỗi>'"]
    if len(ds) > 12: loi.append("quá 12 phát hiện")
    for i, (dau, than) in enumerate(ds, 1):
        m = re.match(r"(\d+)\. \[(nghiem-trong|nen-sua|nho)\] `?(?:ma\.)?(\w+)\.(\w+)(?:\(.*?\))?`?: \S", dau)
        if not m or int(m.group(1)) != i: loi.append(f"mục thứ {i} sai khuôn hoặc sai số thứ tự: {dau[:80]}"); continue
        if (m.group(3), m.group(4)) not in ham: loi.append(f"mục {i}: không có hàm {m.group(3)}.{m.group(4)}")
        if not any(l in ("python", "py", "pycon") and goi_ham(k, m.group(3), m.group(4)) for l, k in khoi_ma(than)): loi.append(f"mục {i}: ví dụ không gọi {m.group(4)}")
        if not re.search(r"^\**Nên:\**\s*\S", than, re.M): loi.append(f"mục {i}: thiếu dòng 'Nên:'")
    return loi or chay_vi_du(goc, [k for l, k in khoi_ma(md) if l in ("python", "py", "pycon") or ">>>" in k])


KIEM = {"test": kiem_test, "tai-lieu": kiem_tai_lieu, "review-api": kiem_review}


def kiem(goc, vai, tep):
    """(đạt, chữ) cho một vai."""
    if not Path(goc, tep).is_file(): return False, f"CHƯA ĐẠT {vai}: chưa có {tep}"
    try: loi = KIEM[vai](goc, tep)
    except UnicodeDecodeError: loi = [f"{tep} không phải UTF-8"]
    return not loi, f"ĐẠT {vai}" if not loi else f"CHƯA ĐẠT {vai}:\n" + "\n".join(f"- {x}" for x in loi)[:4000]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); pc = json.loads((O / "phan-cong.json").read_text(encoding="utf-8"))["phien"]; goc, *vai = sys.argv[1:] or [str(O / "du-an")]
    kq = [kiem(goc, v, pc[v]["tep"]) for v in vai or pc]; print("\n".join(c for _, c in kq)); sys.exit(not all(d for d, _ in kq))
