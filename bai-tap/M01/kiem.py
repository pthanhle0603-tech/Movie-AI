"""Bài kiểm của từng phiên. Phiên tự gọi qua tool `kiem`, host chạy lại trước khi nhận, rồi chạy cả ba trên bản đã gộp.
Ví dụ trong tài liệu và trong bản review đều được CHẠY THẬT, kết quả phải khớp từng ký tự.
  python kiem.py <dự án> [<vai> ...]"""
import ast, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parent / "A01"))
from tien_trinh import chay_han_gio
from xuong_ci import XuongCI, soat_ma
PHEP = {"ma", "re", "math", "unittest", "unicodedata"}
CHAY = """import doctest, json, re, sys
sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8"); ra = []
for i, khoi in enumerate(json.load(open("khoi.json", encoding="utf-8"))):
    t = doctest.DocTestParser().get_doctest(khoi, {}, f"ví dụ {i + 1}", None, 0); r = doctest.DocTestRunner(verbose=False); chu = []; r.run(t, out=chu.append); ra.append([r.tries, r.failures, re.sub(r"(?m)^    Traceback .*\\n(?:     .*\\n)+", "", "".join(chu))[-900:]])      # bỏ phần đường dẫn máy, giữ dòng nói lỗi gì
print(json.dumps(ra, ensure_ascii=False))"""


def ham_cong_khai(goc):
    """{(tệp, hàm): [tham số]} đọc từ mã, không chạy mã."""
    ra = {}
    for p in sorted(Path(goc, "ma").glob("*.py")):
        for n in ast.parse(p.read_text(encoding="utf-8")).body:
            if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"): ra[p.stem, n.name] = [a.arg for a in n.args.posonlyargs + n.args.args + n.args.kwonlyargs]
    return ra


def khoi_ma(md): return [(m.group(1).strip().lower(), m.group(2)) for m in re.finditer(r"^```([^\n`]*)\n(.*?)^```[ \t]*$", md, re.M | re.S)]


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
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        g = Path(d, "g"); shutil.copytree(Path(goc, "ma"), g / "ma", ignore=shutil.ignore_patterns("__pycache__")); (g / "khoi.json").write_text(json.dumps(khoi), encoding="utf-8"); (g / "chay.py").write_text(CHAY, encoding="utf-8")
        mt = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}
        try: ma, ra, loi = chay_han_gio([sys.executable, "-B", "-X", "utf8", "chay.py"], 20, cwd=g, env=mt)
        except subprocess.TimeoutExpired: return ["ví dụ chạy quá 20 giây"]
    try: kq = json.loads(ra.splitlines()[-1]); assert ma == 0 and len(kq) == len(khoi)
    except (ValueError, IndexError, AssertionError): return [f"không chạy được ví dụ: {loi[-400:]}"]
    return [f"ví dụ {i}:\n{chu}" for i, (_, hong, chu) in enumerate(kq, 1) if hong]


def muc(md, dau): return [(k.split("\n", 1)[0].strip(), k) for k in re.split(rf"^{re.escape(dau)} ", re.sub(r"^```.*?^```[ \t]*$", lambda m: re.sub("^#", "\0#", m.group(), flags=re.M), md, flags=re.M | re.S), flags=re.M)[1:]]


def kiem_test(goc, tep):
    chu = Path(goc, tep).read_text(encoding="utf-8")
    if e := soat_ma(chu, PHEP): return [e]
    x = XuongCI(goc); x.duoc_import.add("unicodedata"); dat, log = x.ci(20); return [] if dat else [log]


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
            if not any(l in ("python", "py", "pycon") and re.search(rf"^>>> .*\b{khoa[1]}\(", k, re.M) for l, k in khoi_ma(t2)): loi.append(f"{khoa[0]}.{khoa[1]}: chưa có ví dụ >>> gọi chính hàm này trong mục của nó")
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
        if not any(re.search(rf"\b{m.group(4)}\(", k) for _, k in khoi_ma(than)): loi.append(f"mục {i}: ví dụ không gọi {m.group(4)}")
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
