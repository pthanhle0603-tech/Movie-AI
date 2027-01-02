"""Các cửa kiểm giữa hai bước. Toàn là mã, không hỏi mô hình. Mỗi cửa trả None (cho qua) hoặc một câu nói rõ sai ở đâu."""
import json, keyword, math, os, re, sys, tempfile, unicodedata
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parent / "A01"))
from tien_trinh import chay_han_gio
TAI_LIEU = (O / "du-an/TAI-LIEU.md").read_text(encoding="utf-8")
CHUNG = TAI_LIEU.split("\n\n")[1]
MUC = {m[1]: (m[2], m[0][2:]) for m in re.finditer(r"^- `(\w+)\((.*?)\)`: .+$", TAI_LIEU, re.M)}      # hàm -> (tham số, câu tả)
NEM = ("", "ValueError", "TypeError", "KeyError"); GIAY_CHAY = 20
gon = lambda s: re.sub(r"\s+", " ", s.replace("`", "")).strip(" \"'“”.…").casefold()
ten_ts = lambda ham: [p.split("=")[0].strip() for p in MUC[ham][0].split(",")]
bat_buoc = lambda ham: [p.strip() for p in MUC[ham][0].split(",") if "=" not in p]


def trich_that(trich, nguon, ten):
    """Câu trích phải có nguyên văn trong nguồn. Trích quá ngắn thì không chứng minh được gì."""
    if len(gon(trich)) < 8: return f"câu trích quá ngắn: {trich!r}"
    if re.search(r"\.\.\.|…", trich) and trich.strip() not in nguon: return f"câu trích bị lược bớt: {trich!r}"
    t, n = gon(trich), gon(nguon); bo = [re.split(r"[.,;:!?()]", n[:m.start()])[-1] + " " + re.split(r"[.,;:!?()]", n[m.end():])[0] for m in re.finditer(re.escape(t), n)]      # phần còn lại của mệnh đề mà câu trích bỏ ra
    if not bo: return f"câu trích không có trong {ten}: {trich!r}"
    return f"câu trích cắt mất chữ phủ định trong cùng mệnh đề: {trich!r}" if all(set(x.split()) & PHU_DINH for x in bo) else None


PHU_DINH = {"không", "chưa", "đừng", "chẳng"}


co_ten = lambda ten, chu: bool(re.search(rf"(?<!\w){re.escape(ten)}(?!\w)", unicodedata.normalize("NFC", chu)))      # "tim" không phải là "tim_cau", "tr" không phải là "trả"


def doc_json(chu):
    """JSON chuẩn. Python còn nhận NaN, Infinity và số tràn như 1e999, những thứ đó làm tệp test không chạy được nên từ chối."""
    def la(x): raise ValueError(x)
    def so(x): return float(x) if math.isfinite(float(x)) else la(x)
    return json.loads(chu, parse_constant=la, parse_float=so)


def _la_cau(v):
    so = lambda x: type(x) in (int, float)
    return isinstance(v, list) and all(isinstance(c, dict) and set(c) == {"bat_dau", "ket_thuc", "chu"} and so(c["bat_dau"]) and so(c["ket_thuc"]) and isinstance(c["chu"], str) and 0 <= c["bat_dau"] < c["ket_thuc"] for c in v) and all(a["bat_dau"] <= b["bat_dau"] for a, b in zip(v, v[1:]))


KIEU = {"cau": (_la_cau, "danh sách câu phụ đề xếp theo giờ bắt đầu, mỗi câu đủ bat_dau < ket_thuc và chu"), **{t: (lambda v: type(v) in (int, float), "một số") for t in ("giay", "lech", "toi_da", "toi_thieu")}, **{t: (lambda v: isinstance(v, str), "một chuỗi") for t in ("moc", "noi_dung", "chu")}}


def doc_ca(ca, ham, ts, can):
    """Ca mô hình viết ra -> (danh sách ca đã đọc, None) hoặc (None, lỗi). ts: tham số được dùng (None là không kiểm), can: tham số bắt buộc."""
    ra = []
    for i, c in enumerate(ca, 1):
        try: vao = doc_json(c["tham_so_json"]); mong = None if c["nem"] else doc_json(c["mong_doi_json"])
        except ValueError: return None, f"ca {i}: JSON hỏng"
        if c["nem"] not in NEM: return None, f"ca {i}: loại lỗi lạ {c['nem']!r}"
        if not isinstance(vao, dict): return None, f"ca {i}: tham số phải là một object"
        if ts is not None and (la := sorted(set(vao) - set(ts))): return None, f"ca {i}: {ham} không có tham số {', '.join(la)}"
        if thieu := sorted(set(can) - set(vao)): return None, f"ca {i}: thiếu tham số {', '.join(thieu)}"
        for t, v in vao.items():
            if t in KIEU and not KIEU[t][0](v): return None, f"ca {i}: {t} phải là {KIEU[t][1]}"
        ra.append({"vao": vao, "mong": mong, "nem": c["nem"]})
    return (ra, None) if ra else (None, "không có ca nào")


def giong(a, b):
    """So hai kết quả: số lệch dưới một phần triệu coi là bằng, còn lại phải y hệt."""
    if type(a) in (int, float) and type(b) in (int, float): return abs(a - b) < 1e-6
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(giong, a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(giong(a[k], b[k]) for k in a)
    return type(a) is type(b) and a == b


def viet_test(ham, ca, ghi_chu=""):
    """Mã dựng tệp test từ dữ liệu. Mô hình không viết dòng mã nào, nên không có mã lạ nào được chạy."""
    dong = ['"""' + re.sub(r'[\\"]', "'", ghi_chu) + '"""', "import json, unittest", "import phu_de", "", "", "def giong(a, b):", "    if type(a) in (int, float) and type(b) in (int, float): return abs(a - b) < 1e-6", "    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(giong, a, b))",
            "    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(giong(a[k], b[k]) for k in a)", "    return type(a) is type(b) and a == b", "", "", f"class Thu(unittest.TestCase):"]
    for i, c in enumerate(ca, 1):
        dong += [f"    def test_{i}(self):", f"        vao = {c['vao']!r}"]
        dong += [f"        with self.assertRaises({c['nem']}): phu_de.{ham}(**vao)", ""] if c["nem"] else [f"        ra = json.loads(json.dumps(phu_de.{ham}(**vao)))", f"        mong = {c['mong']!r}", '        self.assertTrue(giong(ra, mong), f"ra {ra!r}, tài liệu đòi {mong!r}")', ""]
    return "\n".join(dong + ["", 'if __name__ == "__main__": unittest.main()', ""])


def chay_test(ma_test, thu_muc_ma):
    """Chạy tệp test với mã trong thu_muc_ma, ở tiến trình riêng, có hạn giờ. -> [{"ca", "ket": dat|sai|loi, "vi"}]"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        tep = Path(t) / "test_phieu.py"; tep.write_text(ma_test, encoding="utf-8", newline="\n")
        ma, ra, loi = chay_han_gio([sys.executable, "-I", "-X", "utf8", "-B", str(O / "chay_thu.py"), str(Path(thu_muc_ma).resolve()), str(tep)], GIAY_CHAY, cwd=t, env={k: v for k, v in os.environ.items() if k.upper() in ("PATH", "SYSTEMROOT", "TEMP", "TMP")})
        if ma: raise RuntimeError(f"không chạy được test: {loi[-300:]}")
        return json.loads(ra)


def ten_hop_le(ten): return bool(re.fullmatch(r"[a-z][a-z0-9_]{1,40}", ten)) and not keyword.iskeyword(ten)
