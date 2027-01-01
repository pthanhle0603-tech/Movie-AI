"""Việc để đo: dự án đúng (du-an-dung/) làm hỏng 14 chỗ ở 6 tệp. Hai chỗ bài thử lộ không bắt được:
con số 17 chỉ có trong lời người dùng (tài liệu cũ ghi 20), quy tắc tên dài chỉ có trong quy-uoc/ten-tep.md."""
import shutil, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parent / "A01"))
from xuong_ci import XuongCI
QUY_UOC = {p.stem: p.read_text(encoding="utf-8") for p in sorted((O / "quy-uoc").glob("*.md"))}
DE = "Bộ công cụ phụ đề này bị ai đó sửa hỏng, CI đang đỏ. Sửa cho xanh, giữ nguyên tên hàm và tham số. Tệp nào làm việc có quy ước thì phải theo đúng quy ước đó, kể cả chỗ bài thử không bắt. Riêng tốc độ đọc: đơn vị đặt hàng lần này yêu cầu 17 ký tự mỗi giây, không theo số trong tài liệu."
HONG = [("ma/srt.py", "import ra_giay, ra_moc", "import doc_moc, ra_moc"), ("ma/srt.py", "ra_giay(dau)", "doc_moc(dau)"), ("ma/srt.py", "ra_giay(cuoi)", "doc_moc(cuoi)"), ("ma/gio.py", "nguyen, le = divmod(round(giay * 1000), 1000)", "nguyen = int(giay)\n    le = round((giay - nguyen) * 1000)"), ("ma/srt.py", 'noi_dung.replace("\\r\\n", "\\n").strip()', "noi_dung.strip()"), ("ma/srt.py", '"\\n".join(dong[2:])', "dong[2]"), ("ma/vtt.py", "['bat_dau'], '.')", "['bat_dau'])"), ("ma/vtt.py", "['ket_thuc'], '.')", "['ket_thuc'])"),
        ("ma/soat.py", '["bat_dau"] < a', '["bat_dau"] <= a'), ("ma/soat.py", "enumerate(cau, 1) if len", "enumerate(cau) if len"), ("ma/soat.py", "TOC_DO = 17", "TOC_DO = 20"),
        ("ma/chia.py", '    dong = [""]\n    for tu in chu.split():\n        thu = f"{dong[-1]} {tu}".strip()\n        if len(thu) > dai and dong[-1]:\n            dong.append(tu)\n        else:\n            dong[-1] = thu\n    return "\\n".join(dong)', '    return "\\n".join(chu[i:i + dai] for i in range(0, len(chu), dai))'),
        ("ma/ten_tep.py", '\n    while len(goc) > 40:\n        goc = goc.rsplit("-", 1)[0] if "-" in goc else goc[:40]', ""), ("ma/ten_tep.py", "{so_tap:03d}_{goc}_{ngon_ngu}", "{so_tap}-{goc}-{ngon_ngu}")]


def dung(d, hong=True):
    shutil.copytree(O / "du-an-dung", d, ignore=shutil.ignore_patterns("__pycache__"))
    for tep, cu, moi in HONG if hong else ():
        p = Path(d, tep); s = p.read_text(encoding="utf-8"); assert s.count(cu) == 1, (tep, cu); p.write_text(s.replace(cu, moi), encoding="utf-8", newline="\n")


def cham(goc):
    """Chạy bài thử lộ bản gốc và từng bài thử ẩn trên mã cuối. Trả {tên: đạt}."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        g = Path(d, "g"); dung(g, False); shutil.rmtree(g / "ma"); shutil.copytree(Path(goc, "ma"), g / "ma", ignore=shutil.ignore_patterns("__pycache__")); lo = XuongCI(g).ci(20)[0]
        shutil.rmtree(g / "thu"); (g / "thu").mkdir(); (g / "thu/__init__.py").touch(); chu = (O / "test_an.py").read_text(encoding="utf-8"); (g / "thu/test_an.py").write_text(chu, encoding="utf-8"); log = XuongCI(g).ci(20)[1]
        ten = [x.split("(")[0].split("def ")[1] for x in chu.splitlines() if "def test_" in x]; return {"bài thử lộ": lo, **{t: "Ran 7 tests" in log and f": {t} (" not in log for t in ten}}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: dung(Path(d, "a"), False); dung(Path(d, "b")); print("đúng:", cham(Path(d, "a"))); print("hỏng:", cham(Path(d, "b"))); print({t: len(c) for t, c in QUY_UOC.items()})
