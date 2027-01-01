"""Tool cho agent gỡ lỗi CI, làm trên một bản chép của dự án. Agent chỉ sửa được mã, không sửa được bài thử."""
import ast, hashlib, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from types import ModuleType
from jsonschema import Draft202012Validator
from tien_trinh import chay_han_gio
CAM_GOI = {"open", "eval", "exec", "compile", "__import__", "input", "breakpoint", "getattr", "globals", "vars", "setattr", "delattr", "locals", "help", "exit", "quit", "license", "credits", "copyright"}; CHUOI = {"format", "format_map"}
CAM_THUOC = {t for m in (re, math) for t, v in vars(m).items() if isinstance(v, ModuleType)} | {"gi_frame", "cr_frame", "ag_frame", "f_back", "f_globals", "f_builtins", "f_locals", "tb_frame"}      # re.enum.sys.modules cũng dẫn tới os
LAM_TIEP = "Chưa đổi gì. Sửa các trường nêu trong loi rồi gọi lại."
def _k(**p): return {"type": "object", "additionalProperties": False, "required": list(p), "properties": {a: {"type": "string", "description": b} for a, b in p.items()}}


def soat_ma(ma, duoc_import):
    """Mã mô hình viết sẽ được chạy thật, nên chỉ cho dùng thư viện đã liệt kê và không cho chạm tệp hay hệ thống. Đây là danh sách đường vòng đã biết, không phải hộp cát."""
    try: cay = ast.parse(ma.encode() if isinstance(ma, str) else ma)      # soát đúng dãy byte mà Python sẽ chạy: dòng "# coding: ..." có thể biến chú thích thành mã
    except (SyntaxError, ValueError, LookupError) as e: return f"mã sai cú pháp: {e}"
    for n in ast.walk(cay):
        ten = [a.name for a in n.names] if isinstance(n, ast.Import) else (["ma"] if n.level == 1 else [n.module or "."] if not n.level else [".."]) if isinstance(n, ast.ImportFrom) else []
        if xau := [t for t in ten if t.split(".")[0] not in duoc_import]: return f"không import được {', '.join(xau)}. Tệp trong dự án thì viết: from ma.<tên tệp> import <hàm>. Thư viện ngoài chỉ có: {', '.join(sorted(duoc_import - {'ma'}))}"
        if isinstance(n, ast.Name) and (n.id in CAM_GOI or n.id.startswith("__") and n.id != "__name__"): return f"không được dùng {n.id}"      # __builtins__["open"], __loader__ cũng dẫn tới mọi thứ
        if isinstance(n, ast.MatchClass): return "không được dùng match với tên lớp (case Lớp(...)), hãy dùng if"      # nó đọc thuộc tính theo tên nằm trong chuỗi, soát không thấy
        if isinstance(n, ast.Attribute):
            if n.attr.startswith("__") or n.attr in CAM_THUOC: return f"không được dùng {n.attr}"
            if n.attr in CHUOI: return f"không được dùng .{n.attr}(), hãy dùng f-string"      # "{0.enum.sys}".format(re) cũng đọc thuộc tính
        if isinstance(n, ast.ImportFrom) and (xau := [a.name for a in n.names if a.name in CAM_THUOC or a.name.startswith("__")]): return f"không được import {', '.join(xau)}"
    return None


class XuongCI:
    def __init__(s, goc, sua=None, them=()):
        s.goc = Path(goc).resolve(); s.ma = {p.relative_to(s.goc).as_posix() for p in s.goc.glob("ma/*.py")}; s.bai = {p.relative_to(s.goc).as_posix() for p in s.goc.glob("thu/*.py")}
        s.sua = set(s.ma if sua is None else sua); s.them = set(them); s.duoc_import = {"re", "math", "ma"}; s.dau_bai = s._bam_bai()
        s.khai = [
            {"name": "chay_ci", "description": "Chạy toàn bộ bài thử, trả về log. Dùng để biết lỗi gì và để kiểm sau khi sửa.", "input_schema": _k()},
            {"name": "doc_tep", "description": "Đọc một tệp mã hoặc bài thử. Đọc trước khi sửa.", "input_schema": _k(duong_dan="ví dụ ma/srt.py")},
            {"name": "sua_tep", "description": "Thay một đoạn trong tệp mã. Không sửa được bài thử.", "input_schema": _k(duong_dan="tệp trong ma/", cu="đoạn cần thay, chép đúng từng ký tự, chỉ xuất hiện một lần trong tệp", moi="đoạn mới")}]
        if s.them: s.khai.append({"name": "tao_tep", "description": "Tạo tệp mã mới.", "input_schema": _k(duong_dan="một trong: " + ", ".join(sorted(s.them)), noi_dung="toàn bộ nội dung")})

    def _bam_bai(s): return {t: hashlib.sha256((s.goc / t).read_bytes()).hexdigest() for t in sorted(s.bai)}

    def ci(s, giay):
        """Soát mã trước rồi mới chạy, và chạy trên một bản chép: bài thử có ghi tệp ra thì dự án cũng không lẫn thêm gì."""
        for p in sorted(s.goc.glob("ma/**/*.py")):
            if e := soat_ma(p.read_bytes(), s.duoc_import): return False, f"CI KHÔNG CHẠY: {p.relative_to(s.goc).as_posix()}: {e}"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: g = Path(d).resolve() / "ban-chep"; shutil.copytree(s.goc, g, ignore=shutil.ignore_patterns("__pycache__", ".git")); return s._chay(g, giay)

    def _chay(s, goc, giay):
        mt = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}      # không đưa khóa hay biến riêng của máy vào mã mô hình viết
        try: ma, _, log = chay_han_gio([sys.executable, "-B", "-m", "unittest", "discover", "-s", "thu", "-t", "."], max(min(giay, 20), .1), cwd=goc, env={**mt, "PYTHONIOENCODING": "utf-8", "PYTHONHASHSEED": "0"})
        except subprocess.TimeoutExpired: return False, "CI ĐỎ: chạy quá 20 giây, có thể có vòng lặp vô tận" if giay >= 20 else f"CI CHƯA RÕ: chỉ còn {giay:.1f} giây, không đủ để chạy xong"
        log = log.replace(str(goc) + os.sep, "").replace("\\", "/"); log = re.sub(r" at 0x[0-9A-Fa-f]+", "", log); log = re.sub(r"^(Ran \d+ tests?) in [\d.]+s$", r"\1", log, flags=re.M)      # bỏ số giây và địa chỉ bộ nhớ: cùng một mã thì cùng một log, vòng lặp mới so được mà nhận ra là kẹt
        xanh = ma == 0 and bool(re.search(r"^Ran [1-9]\d* tests?$", log, re.M)) and log.rstrip().endswith("\nOK")      # "OK (skipped=1)" không phải xanh
        return xanh, ("CI XANH\n" if xanh else "CI ĐỎ\n") + "\n".join(d for d in log.splitlines() if set(d) - set("^~ "))[-3500:]

    def danh_gia(s, giay):
        if s._bam_bai() != s.dau_bai: return False, "Bài thử đã bị đổi."
        return s.ci(giay)

    def goi(s, ten, ts, giay):
        """Trả (chữ, có lỗi). Lỗi theo khuôn của T01: trường nào sai, nhận gì, cần gì."""
        def loi(truong, loai, can): return json.dumps({"loi": [{"truong": truong, "loai": loai, "can": can}], "goi_lai": True, "lam_tiep": LAM_TIEP}, ensure_ascii=False), True
        khai = {k["name"]: k for k in s.khai}
        if ten not in khai: return loi("name", "cong_cu_la", ", ".join(khai))
        if e := next(Draft202012Validator(khai[ten]["input_schema"]).iter_errors(ts), None): return loi(".".join(map(str, e.path)) or None, "sai_khuon", e.message[:200])
        if ten == "chay_ci": return s.ci(giay)[1], False           # CI đỏ là thông tin, không phải lỗi tool
        dd = ts["duong_dan"]
        if ten == "doc_tep": return ((s.goc / dd).read_text(encoding="utf-8"), False) if dd in s.ma | s.bai and (s.goc / dd).exists() else loi("duong_dan", "khong_ton_tai", "một trong: " + ", ".join(sorted(s.ma | s.bai)))
        if ten == "tao_tep":
            if dd not in s.them: return loi("duong_dan", "khong_duoc_tao", ", ".join(sorted(s.them)))
            moi = ts["noi_dung"]
        else:
            if dd not in s.sua or not (s.goc / dd).exists(): return loi("duong_dan", "khong_duoc_sua", "một trong: " + ", ".join(sorted(s.sua)))
            chu = (s.goc / dd).read_text(encoding="utf-8")
            if not ts["cu"] or (n := chu.count(ts["cu"])) != 1: return loi("cu", "khong_khop", "đoạn xuất hiện đúng một lần trong tệp" + (f", đoạn đã gửi xuất hiện {n} lần" if ts["cu"] else ""))
            moi = chu.replace(ts["cu"], ts["moi"])
        if e := soat_ma(moi, s.duoc_import): return loi("noi_dung" if ten == "tao_tep" else "moi", "ma_khong_duoc_nhan", e)
        (s.goc / dd).write_text(moi, encoding="utf-8", newline="\n"); s.ma.add(dd); s.sua.add(dd)
        return f"Đã ghi {dd}.", False
