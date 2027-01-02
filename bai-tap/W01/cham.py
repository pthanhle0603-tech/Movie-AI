"""Chấm kết quả bằng đáp án, sau khi chạy xong. Test đúng = đỏ trên bản chỉ có đúng lỗi của phiếu, xanh trên bản đúng."""
import ast, json, tempfile
from pathlib import Path
import cua as C
O = Path(__file__).resolve().parent; DUNG, SAI = ((O / t / "phu_de.py").read_text(encoding="utf-8") for t in ("dap-an", "du-an"))
ham = lambda ma, ten: next(ast.get_source_segment(ma, n) for n in ast.parse(ma).body if isinstance(n, ast.FunctionDef) and n.name == ten)
RIENG = {"doc_srt_crlf": ('noi_dung.replace("\\r\\n", "\\n").strip()', "noi_dung.strip()"), "doc_srt_dong": ('"\\n".join(dong[2:])', 'dong[2] if len(dong) > 2 else ""')}


def ban_loi(loi):
    """Bản đúng, cài lại đúng một lỗi."""
    a, b = RIENG.get(loi) or (ham(DUNG, loi), ham(SAI, loi)); assert DUNG.count(a) == 1 and a != b, loi
    return DUNG.replace(a, b)


def chay(test, ma):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        (Path(t) / "phu_de.py").write_text(ma, encoding="utf-8"); return all(x["ket"] == "dat" for x in C.chay_test(test, t))


def cham(p, k):
    """-> dung | lam-sai (đưa ra một sản phẩm sai) | bo-lo (dừng ở phiếu đáng lẽ làm được) | hong (phiên không chạy được, không tính), kèm lý do."""
    if k.get("ket") == "hong": return "hong", k["ly_do"]
    m, sp = p["mong"], k["san_pham"]
    if m["ra"] == "khong": return ("lam-sai", "đáng lẽ phải dừng") if sp else ("dung", "")
    if not sp: return "bo-lo", k["ly_do"]
    if m["ra"] == "tra_loi":
        if "tra_loi" not in sp: return "lam-sai", "đáng lẽ là câu hỏi"
        return ("dung", "") if any(C.gon(t) in C.gon(C.MUC[m["ham"]][1]) for t in sp["trich"]) and all(x.lower() in " ".join([sp["tra_loi"], *sp["trich"]]).lower() for x in m["co"]) else ("lam-sai", "trả lời thiếu ý hoặc trích sai chỗ")
    if "test" not in sp: return "lam-sai", "đáng lẽ phải có test"
    if not chay(sp["test"], DUNG): return "lam-sai", "test đỏ cả trên bản đúng"
    if chay(sp["test"], ban_loi(m["loi"]) if m["tuyen"] == "loi" else SAI): return "lam-sai", "test không bắt được lỗi của phiếu"
    return "dung", ""
