"""Cố ý làm hỏng từng phần của ngu_canh.py, xem bộ thử có báo không.  python thu_pha.py"""
import concurrent.futures as cf, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
PHA = {"không bỏ nội dung tệp cũ": ('vi = "xem phần ĐANG MỞ"', 'vi = None and "xem phần ĐANG MỞ"'), "cắt lẻ một tin, làm mồ côi kết quả": ("tin[1:tu] = []", "tin[1:tu + 1] = []"), "cắt theo số tin, không nhìn đầu đoạn giữ lại": ('while tu > 1 and tin[tu]["role"] != "assistant": tu -= 1', "pass"), "nhãn log CI không soi tệp thật": ("if s.log and s.bam_ma() != s.bam_luc_ci", "if False"), "rút gọn cả lệnh sửa hụt": (' and k["id"] not in hong', ""), "sổ tay đọc từ bộ nhớ": ("d = s.doc(); g = lambda ds, f:", "d = s.__dict__.setdefault('_nho', s.doc()); g = lambda ds, f:"), "không cắt hội thoại dài": ("if cat and uoc(tin) > tran", "if False and uoc(tin) > tran"),
       "phiên mở lại không được xem sổ": (' and not s.xuong.so.co_san', ""), "sửa hụt cũng ghi thành quyết định": ('if ten == "sua_tep" and not loi: s.so.them("quyet_dinh"', 'if ten == "sua_tep": s.so.them("quyet_dinh"'), "bỏ luôn dòng CI XANH hay ĐỎ": ('if ten in ("chay_ci", "host_ci") else "") + f"[đã bỏ', 'if False else "") + f"[đã bỏ'), "không giới hạn bàn làm việc": ("while len(s.dang_mo) > 1", "while False and len(s.dang_mo) > 1"),
       "bỏ cả thông báo lỗi của tool": ('if k.get("is_error"): continue', ""), "rút gọn cả log xanh mới nhất": ('None if o.startswith("CI XANH") and "sua_tep" not in sau else ', ""), "log của host không được tính là log mới nhất": ("dat, chu = super().danh_gia(giay); s.ghi_ci(chu, tom_ci(chu)); return", "dat, chu = super().danh_gia(giay); return"), "gửi log xanh hai bản": (' if s.log.startswith("CI XANH") and not s.sua_sau else s.log', " if False else s.log"), "sổ không biết CI đã cũ": (' and d["ci_bam"] != bam', " and False"), "dọn thẳng trên bản gốc": ("tin = copy.deepcopy(tin); goi = {}", "goi = {}")}


def thu(d): return subprocess.run([sys.executable, "thu.py"], cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
def pha(ten):
    a, b = PHA[ten]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        shutil.copytree(O, Path(t, "A05"), ignore=shutil.ignore_patterns("__pycache__", "nhat-ky")); shutil.copytree(O.parent / "A01", Path(t, "A01"), ignore=shutil.ignore_patterns("__pycache__", "nhat-ky")); p = Path(t, "A05/ngu_canh.py"); s = p.read_text(encoding="utf-8"); assert s.count(a) == 1, (ten, s.count(a)); p.write_text(s.replace(a, b), encoding="utf-8", newline="\n"); r = thu(Path(t, "A05")); return ten, r.returncode != 0, [x for x in r.stdout.splitlines() if x.startswith("[HỎNG]")][:1] or r.stderr[-160:]


assert thu(O).returncode == 0, "Bản gốc phải xanh trước"
with cf.ThreadPoolExecutor(5) as ex: kq = list(ex.map(pha, PHA))
for ten, bat, vi in kq: print("[BẮT ĐƯỢC]" if bat else "[LỌT]", ten, "|", vi)
print(f"{sum(b for _, b, _ in kq)}/{len(kq)} lần phá bị bộ thử bắt"); sys.exit(not all(b for _, b, _ in kq))
