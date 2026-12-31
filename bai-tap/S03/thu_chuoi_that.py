"""Thử cả chuỗi bằng phim và kiem.json thật do skill kiem-phim ghi: chép tập ra thư mục tạm, ký bằng khóa tạm, rồi đóng gói. Không đụng bản gốc.
  python thu_chuoi_that.py 01"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
import san
sys.stdout.reconfigure(encoding="utf-8"); so = sys.argv[1] if len(sys.argv) == 2 else sys.exit("Cần số tập, ví dụ: python thu_chuoi_that.py 01"); goc = san.SKILL.parents[2] / "tap" / so
if thieu := [f for f in ("xem-thu.mp4", "kiem.json") if not (goc / f).is_file()]: sys.exit(f"Thiếu {', '.join(thieu)} trong tap/{so}. Kho không chứa phim; dựng tập và chạy skill kiem-phim trước.")
with tempfile.TemporaryDirectory() as t:
    d = Path(t) / "tap" / so; d.mkdir(parents=True); (Path(t) / "ho-so").mkdir()
    for f in ("xem-thu.mp4", "kiem.json"): shutil.copyfile(goc / f, d / f)
    (d / "mo-ta.txt").write_text("Mô tả thử.\n", encoding="utf-8"); (Path(t) / "ho-so/nguoi-duyet.txt").write_text("nguoi-duyet " + " ".join((san.KHO_KHOA / "that.pub").read_text().split()[:2]) + "\n", encoding="utf-8")
    chay = lambda ten: print(ten + ":", subprocess.run([sys.executable, "-B", str(san.SKILL / "scripts/goi.py"), f"tap/{so}", "tiktok"], cwd=t, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()[0])
    chay("chưa ký"); m = san.ma((d / "xem-thu.mp4").read_bytes())
    (d / "duyet.json").write_text(json.dumps({"trang_thai": "da_duyet", "sha256": m, "chu_ky": san.ky(f"tap/{so}", m)}), encoding="utf-8"); chay("đã ký")
    with (d / "xem-thu.mp4").open("ab") as f: f.write(b"x")
    chay("đổi một byte sau khi ký")
