"""So hành vi của mã trước và sau khi gom, trên cả những đầu vào lệch chuẩn mà bài thử của dự án không có.
Chạy như một tiến trình con với thư mục làm việc là dự án:  python hanh_vi.py  -> JSON {tệp: {lời gọi: kết quả}}
Hai lần cùng văng lỗi thì coi là như nhau, không so loại lỗi."""
import importlib, json, os, sys
from pathlib import Path
MOC = ["00:00:05,000", "00:00:05.5", "01:02:03,456", " 00:00:01,000 ", "1:2:3", "00:00:59,9996", "00:00:05:00", "00:05", "5", "abc", "-1:00:00,000", "00:90:00,000", ""]
TEP_PD = {"nhiều khối, xuống dòng kiểu Windows": "1\r\n00:00:01,000 --> 00:00:02,000\r\nA\r\nB\r\n\r\n2\r\n00:00:03,000 --> 00:00:04,500\r\nC\r\n", "chữ nhiều dòng": "1\n00:00:01,000 --> 00:00:02,000\nA\nB\n\n2\n00:00:03,000 --> 00:00:04,000\nC", "khối không có mốc giờ": "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nA\n\nNOTE x", "dòng trống thừa": "\n\n1\n00:00:01,000 --> 00:00:02,000\nA\n\n\n", "rỗng": ""}
GIAY = [0, 0.5, 0.0005, 59.9996, 61.25, 3599.9999, 3723.456, 360000, -1.5]


def goi():
    cau = lambda g: [{"bat_dau": g, "ket_thuc": g + 1.5, "chu": "Xin chào"}]
    for m in MOC: yield "ma/doc.py", f"doc('1\\n{m} --> {m}\\nchữ')", lambda x, m=m: x.doc(f"1\n{m} --> {m}\nchữ")
    for ten, chu in TEP_PD.items(): yield "ma/doc.py", f"doc({ten})", lambda x, chu=chu: x.doc(chu)
    nhieu = [{"bat_dau": 9.0, "ket_thuc": 9.5, "chu": "câu dài hơn hẳn các câu kia"}, {"bat_dau": 1.25, "ket_thuc": 3.0, "chu": "ngắn"}, {"bat_dau": 4.0, "ket_thuc": 62.0, "chu": ""}]
    for m in MOC:
        for lui in (False, True): yield "ma/doi.py", f"doi(câu ở 10 giây, {m!r}, lui={lui})", lambda x, m=m, lui=lui: x.doi(cau(10), m, lui)
    for t, ham in (("srt", "xuat"), ("vtt", "xuat"), ("bao_cao", "bao_cao")):
        for g in GIAY: yield f"ma/{t}.py", f"{ham}(câu ở {g} giây)", lambda x, g=g, ham=ham: getattr(x, ham)(cau(g))
        yield f"ma/{t}.py", f"{ham}(ba câu không theo thứ tự)", lambda x, ham=ham: getattr(x, ham)([dict(c) for c in nhieu])
        yield f"ma/{t}.py", f"{ham}([])", lambda x, ham=ham: getattr(x, ham)([])


def khac(cu, moi, tep):
    """Câu nói chỗ khác đầu tiên của một tệp, hoặc None."""
    for k, a in cu.get(tep, {}).items():
        if (b := moi.get(tep, {}).get(k)) != a: return f"{tep} đổi hành vi: {k} trước ra {a}, nay ra {b}. Giữ đúng như cũ, kể cả với đầu vào lạ."


def thieu_ham(cu, moi, chung="ma/thoi_gian.py"):
    """Mỗi hàm đổi giờ riêng của mã cũ phải có một hàm trong tệp chung cho ra y hệt, không thì bước sau không cách nào làm đúng. Trả câu nói chỗ thiếu, hoặc None."""
    for tep, ham in cu.items():
        for ten, bang in ham.items():
            khac_o = [[k for k in bang if b.get(k) != bang[k]] for b in moi.get(chung, {}).values()]
            if khac_o and not all(khac_o): continue
            k = min(khac_o, key=len)[0] if khac_o else next(iter(bang)); return f"{chung} chưa có hàm nào làm y như {ten} cũ của {tep}: {ten}({k}) ra {bang[k]}. Các bản chép khác nhau ở đầu vào lạ; thêm một hàm riêng cho {tep}, đừng đổi hàm đang đúng với tệp khác."


def do(goc, *viec):
    """Chạy trên bản chép ở goc, giới hạn 20 giây. Trả bảng hành vi; thêm "ham" thì trả bảng của từng hàm đổi giờ."""
    from tien_trinh import chay_han_gio
    mt = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}; return json.loads(chay_han_gio([sys.executable, "-B", str(Path(__file__).resolve()), *viec], 20, cwd=goc, env={**mt, "PYTHONIOENCODING": "utf-8"})[1])


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd()); ra = {}
    def thu(f):
        try: return json.dumps(f(), ensure_ascii=False)
        except Exception: return "LỖI"
    nap = lambda t: importlib.import_module(t[:-3].replace("/", "."))
    if sys.argv[1:] == ["ham"]:               # từng hàm một tham số, và hàm của tệp chung với vài giá trị cho tham số thứ hai
        for p in sorted(Path("ma").glob("*.py")):
            for ten, h in list(vars(nap(p.as_posix())).items()):
                if not callable(h) or getattr(h, "__module__", "") != f"ma.{p.stem}" or not (p.stem == "thoi_gian" or ten.startswith("_")): continue
                for them in ((), (",",), (".",), (True,), (False,)) if p.stem == "thoi_gian" else ((),):
                    moc, giay = ({repr(v): thu(lambda: h(v, *them)) for v in ds} for ds in (MOC, GIAY))
                    for bang in (moc, giay):
                        if any(x != "LỖI" for x in bang.values()): ra.setdefault(p.as_posix(), {})[ten + repr(them) * bool(them) + (" " if bang is giay and ten in ra.get(p.as_posix(), {}) else "")] = bang
        print(json.dumps(ra, ensure_ascii=False)); sys.exit()
    for tep, ten, f in goi(): ra.setdefault(tep, {})[ten] = thu(lambda: f(nap(tep)))
    if Path("ma/thoi_gian.py").exists():      # tệp chung phải có đủ hai chiều đổi giờ
        ham = [h for h in vars(nap("ma/thoi_gian.py")).values() if callable(h)]; co = lambda vao, mong: any(thu(lambda: h(vao)) == json.dumps(mong) for h in ham); ra["chung"] = {"mốc ra giây": co("01:02:03,500", 3723.5), "giây ra mốc": co(3723.5, "01:02:03,500")}
    print(json.dumps(ra, ensure_ascii=False))
