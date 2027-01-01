"""Chấm chất lượng bằng máy. Hai danh sách này soạn TRƯỚC khi chạy phiên nào; phiên không thấy chúng vì worktree chỉ có du-an/.
  HONG      làm hỏng mã đúng một chỗ: bài thử tốt phải đỏ
  CO_SAN    lỗi có sẵn trong mã mà tôi biết trước, mỗi mục là một bản vá: bản review chỉ ra lỗi đó thì ví dụ của nó phải đổi kết quả khi vá
  python cham.py <dự án>"""
import json, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from kiem import O, kiem
HONG = {
    "ra_giay không nhận dấu chấm": [("ma/gio.py", '.replace(",", ".")', "")],
    "ra_moc làm tròn sai ở sát giây": [("ma/gio.py", "nguyen, le = divmod(round(giay * 1000), 1000)", "nguyen = int(giay)\n    le = round((giay - nguyen) * 1000)")],
    "ra_moc quên phút quay về 0": [("ma/gio.py", "nguyen // 60 % 60", "nguyen // 60")],
    "srt.doc không nhận tệp Windows": [("ma/srt.py", 'noi_dung.replace("\\r\\n", "\\n").strip()', "noi_dung.strip()")],
    "srt.doc mất dòng chữ thứ hai": [("ma/srt.py", '"\\n".join(dong[2:])', "dong[2]")],
    "srt.xuat đánh số từ 0": [("ma/srt.py", "enumerate(cau, 1))", "enumerate(cau))")],
    "vtt dùng dấu phẩy": [("ma/vtt.py", "['bat_dau'], '.')", "['bat_dau'])"), ("ma/vtt.py", "['ket_thuc'], '.')", "['ket_thuc'])")],
    "vtt thiếu dòng trống sau WEBVTT": [("ma/vtt.py", "WEBVTT\\n\\n", "WEBVTT\\n")],
    "chong_nhau tính cả câu nối liền": [("ma/soat.py", '["bat_dau"] < a', '["bat_dau"] <= a')],
    "chong_nhau báo số của câu trước": [("ma/soat.py", "cau[1:]), 2)", "cau[1:]), 1)")],
    "doc_khong_kip đếm từ 0": [("ma/soat.py", "enumerate(cau, 1) if len", "enumerate(cau) if len")],
    "doc_khong_kip dùng 20 thay 17": [("ma/soat.py", "TOC_DO = 17", "TOC_DO = 20")],
    "doc_khong_kip tính cả đúng ngưỡng": [("ma/soat.py", "> TOC_DO]", ">= TOC_DO]")],
    "chia cắt sớm một ký tự": [("ma/chia.py", "len(thu) > dai", "len(thu) >= dai")],
    "chia mặc định 40": [("ma/chia.py", "dai=42", "dai=40")],
    "ten_tep không giới hạn 40": [("ma/ten_tep.py", '\n    while len(goc) > 40:\n        goc = goc.rsplit("-", 1)[0] if "-" in goc else goc[:40]', "")],
    "ten_tep số tập không đủ ba chữ số": [("ma/ten_tep.py", "{so_tap:03d}", "{so_tap}")],
    "ten_tep không đổi chữ đ": [("ma/ten_tep.py", ', ("đ", "d")', "")],
    "bao_cao lấy câu cuối thay vì lúc muộn nhất": [("ma/bao_cao.py", "max(c['ket_thuc'] for c in cau)", "cau[-1]['ket_thuc']")],
    "bao_cao không nói gì khi trống": [("ma/bao_cao.py", 'return "Không có câu nào."', 'return ""')]}
CO_SAN = {
    "srt.doc chết với tệp rỗng": [("ma/srt.py", "    cau = []\n", "    cau = []\n    if not noi_dung.strip(): return cau\n")],
    "srt.doc chết khi có hai dòng trống liền": [("ma/srt.py", '.strip().split("\\n\\n")', '.strip().replace("\\n\\n\\n", "\\n\\n").split("\\n\\n")')],
    "srt.xuat để lọt dòng trống giữa câu": [("ma/srt.py", "{c['chu']}", "{c['chu'].replace(chr(10) * 2, chr(10))}")],
    "ra_moc ra mốc vô nghĩa với số âm": [("ma/gio.py", "    nguyen, le =", "    if giay < 0: raise ValueError('giây âm')\n    nguyen, le =")],
    "ra_giay chết với mốc không có giờ": [("ma/gio.py", "    gio, phut, giay = moc.strip()", "    if moc.count(':') == 1: moc = '00:' + moc.strip()\n    gio, phut, giay = moc.strip()")],
    "ten_tep sai với chữ có dấu tách rời": [("ma/ten_tep.py", "import re\n", "import re, unicodedata\n"), ("ma/ten_tep.py", "ten_phim.lower()", "unicodedata.normalize('NFC', ten_phim).lower()")],
    "ten_tep nhận tên rỗng": [("ma/ten_tep.py", "    while len(goc)", "    if not goc: raise ValueError('tên rỗng')\n    while len(goc)")],
    "ten_tep giữ đuôi viết hoa": [("ma/ten_tep.py", "{ngon_ngu}.{duoi}", "{ngon_ngu}.{duoi.lower()}")],
    "chong_nhau chỉ so hai câu kề nhau": [("ma/soat.py", 'return [i for i, (a, b) in enumerate(zip(cau, cau[1:]), 2) if b["bat_dau"] < a["ket_thuc"]]', 'return [i + 1 for i, b in enumerate(cau) if i and b["bat_dau"] < max(a["ket_thuc"] for a in cau[:i])]')],
    "doc_khong_kip đếm cả dấu xuống dòng": [("ma/soat.py", 'len(c["chu"])', 'len(c["chu"].replace("\\n", ""))')]}


def va(goc, d, sua):
    shutil.copytree(goc, d, ignore=shutil.ignore_patterns("__pycache__", ".git"))
    for tep, cu, moi in sua: p = Path(d, tep); s = p.read_text(encoding="utf-8"); assert s.count(cu) == 1, (tep, cu); p.write_text(s.replace(cu, moi), encoding="utf-8", newline="\n")


def doi(goc, vai, tep, bang):
    """{tên: bài kiểm của vai có đổi từ đạt sang không đạt khi thay mã}. Bài kiểm phải đạt trên mã gốc thì mới có nghĩa."""
    dat, chu = kiem(goc, vai, tep)
    if not dat: raise RuntimeError(f"không chấm được, {vai} không đạt trên chính mã này: {chu[:300]}")
    def mot(x):
        import kiem as K, re
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            va(goc, Path(d, "g"), x[1])
            if vai != "review-api": return x[0], not kiem(Path(d, "g"), vai, tep)[0]
            md = Path(goc, tep).read_text(encoding="utf-8"); loi = K.chay_vi_du(Path(d, "g"), [k for _, k in K.khoi_ma(md) if ">>>" in k])
            if la := [l for l in loi if not l.startswith("ví dụ")]: raise RuntimeError(f"bản vá '{x[0]}' không chạy được: {la[0]}")      # đừng lẳng lặng tính là "review không thấy"
            if any("NameError" in l or "quá giờ" in l for l in loi): raise RuntimeError(f"bản vá '{x[0]}' tự hỏng lúc chạy")
            return x[0], bool(loi)
    with ThreadPoolExecutor(6) as ex: return dict(ex.map(mot, bang.items()))


def mau_thuan(goc):
    """Lỗi review đã chỉ ra mà bài thử hay tài liệu lại ghi là đúng: vá lỗi đó thì bài kiểm của phiên kia đỏ. Git gộp êm vì hai tệp khác nhau, nên phải tự tìm."""
    thay = [t for t, x in doi(goc, "review-api", "REVIEW-API.md", CO_SAN).items() if x]; bang = {t: CO_SAN[t] for t in thay}
    return [f"{t} ({ten})" for ten, v, tep in (("bài thử", "test", "thu/test_api.py"), ("tài liệu", "tai-lieu", "API.md")) for t, x in doi(goc, v, tep, bang).items() if x]


def cham(goc): return {"bat_hong": doi(goc, "test", "thu/test_api.py", HONG), "thay_loi": doi(goc, "review-api", "REVIEW-API.md", CO_SAN)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for ten, kq in cham(sys.argv[1] if len(sys.argv) > 1 else O / "du-an").items(): print(ten, f"{sum(kq.values())}/{len(kq)}", *(f"\n  không: {t}" for t, x in kq.items() if not x))
    print("hai phiên trái nhau ở:", *mau_thuan(sys.argv[1] if len(sys.argv) > 1 else O / "du-an"), sep="\n  ")
