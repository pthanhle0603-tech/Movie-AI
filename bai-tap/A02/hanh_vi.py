"""So hành vi của mã trước và sau khi gom, trên cả những đầu vào lệch chuẩn mà bài thử của dự án không có.
Chạy như một tiến trình con với thư mục làm việc là dự án:  python hanh_vi.py  -> JSON {tệp: {lời gọi: kết quả}}
Hai lần cùng văng lỗi thì coi là như nhau, không so loại lỗi."""
import importlib, json, os, sys
from pathlib import Path
MOC = ["00:00:05,000", "00:00:05.5", "01:02:03,456", " 00:00:01,000 ", "1:2:3", "00:00:59,9996", "00:00:05:00", "00:05", "5", "abc", "-1:00:00,000", "00:90:00,000", ""]
GIAY = [0, 0.5, 0.0005, 59.9996, 61.25, 3599.9999, 3723.456, 360000, -1.5]


def goi():
    cau = lambda g: [{"bat_dau": g, "ket_thuc": g + 1.5, "chu": "Xin chào"}]
    for m in MOC: yield "ma/doc.py", f"doc('1\\n{m} --> {m}\\nchữ')", lambda x, m=m: x.doc(f"1\n{m} --> {m}\nchữ")
    for m in MOC:
        for lui in (False, True): yield "ma/doi.py", f"doi(câu ở 10 giây, {m!r}, lui={lui})", lambda x, m=m, lui=lui: x.doi(cau(10), m, lui)
    for t, ham in (("srt", "xuat"), ("vtt", "xuat"), ("bao_cao", "bao_cao")):
        for g in GIAY: yield f"ma/{t}.py", f"{ham}(câu ở {g} giây)", lambda x, g=g, ham=ham: getattr(x, ham)(cau(g))
        yield f"ma/{t}.py", f"{ham}([])", lambda x, ham=ham: getattr(x, ham)([])


def khac(cu, moi, tep):
    """Câu nói chỗ khác đầu tiên của một tệp, hoặc None."""
    for k, a in cu.get(tep, {}).items():
        if (b := moi.get(tep, {}).get(k)) != a: return f"{tep} đổi hành vi: {k} trước ra {a}, nay ra {b}. Giữ đúng như cũ, kể cả với đầu vào lạ."


def do(goc):
    """Chạy trên bản chép ở goc, giới hạn 20 giây. Trả bảng hành vi."""
    from tien_trinh import chay_han_gio
    mt = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}; return json.loads(chay_han_gio([sys.executable, "-B", str(Path(__file__).resolve())], 20, cwd=goc, env={**mt, "PYTHONIOENCODING": "utf-8"})[1])


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd()); ra = {}
    def thu(f):
        try: return json.dumps(f(), ensure_ascii=False)
        except Exception: return "LỖI"
    nap = lambda t: importlib.import_module(t[:-3].replace("/", "."))
    for tep, ten, f in goi(): ra.setdefault(tep, {})[ten] = thu(lambda: f(nap(tep)))
    if Path("ma/thoi_gian.py").exists():      # tệp chung phải có đủ hai chiều đổi giờ
        ham = [h for h in vars(nap("ma/thoi_gian.py")).values() if callable(h)]; co = lambda vao, mong: any(thu(lambda: h(vao)) == json.dumps(mong) for h in ham); ra["chung"] = {"mốc ra giây": co("01:02:03,500", 3723.5), "giây ra mốc": co(3723.5, "01:02:03,500")}
    print(json.dumps(ra, ensure_ascii=False))
