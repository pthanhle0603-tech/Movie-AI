"""Chạy với Haiku 5.5, tắt ngang khi bước 3 đã sửa tệp mà chưa xong, rồi chạy tiếp bằng đúng lệnh cũ. Lưu log và trạng thái ở hai thời điểm.  python chay_tat.py"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
O = Path(__file__).resolve().parent; NK = O / "nhat-ky"; BUOC = 3; sys.stdout.reconfigure(encoding="utf-8")
def doc(p):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError): return None


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as goc, open(NK / "tat-roi-chay-tiep.txt", "w", encoding="utf-8", newline="\n") as log:
    d = Path(goc, "lan"); d.mkdir(); lenh = [sys.executable, str(O / "tach_lai.py"), str(d)]; mt = {**os.environ, "PYTHONIOENCODING": "utf-8"}; ra = d.parent / "ra.txt"
    def viet(c): print(c, flush=True); print(c, file=log)
    def chup(ten):
        dich = NK / ten; shutil.rmtree(dich, ignore_errors=True); dich.mkdir()
        for t in ("ke-hoach.json", "tien-do.json", "KE-HOACH.md"): shutil.copy(d / t, dich)
        shutil.copytree(d / "ma-nguon/ma", dich / "ma", ignore=shutil.ignore_patterns("__pycache__"))
    viet("$ python tach_lai.py lan"); dau = time.time()
    with open(ra, "w", encoding="utf-8") as f:
        p = subprocess.Popen(lenh, stdout=f, stderr=subprocess.STDOUT, env=mt); goc_tep = None
        while p.poll() is None and time.time() - dau < 400:
            td = doc(d / "tien-do.json")
            if td and td["dang_lam"] == BUOC:
                t = d / "ma-nguon" / doc(d / "ke-hoach.json")["buoc"][BUOC - 1]["tep"]
                if t.read_bytes() != (O / "du-an" / t.relative_to(d / "ma-nguon")).read_bytes(): break
            time.sleep(.05)
        assert p.poll() is None, "chương trình dừng trước khi kịp tắt:\n" + ra.read_text(encoding="utf-8")
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"] if os.name == "nt" else ["kill", "-9", str(p.pid)], capture_output=True); p.wait()
    viet(ra.read_text(encoding="utf-8").rstrip()); td = doc(d / "tien-do.json"); chup("luc-tat")
    viet(f"\n*** TẮT NGANG tiến trình sau {time.time() - dau:.0f} giây, mã thoát {p.returncode}. Trên đĩa: xong tới bước {td['xong_toi']}, đang dở bước {td['dang_lam']}, {t.name} đã bị sửa dở. ***\n")
    viet("$ python tach_lai.py lan"); dau = time.time(); r = subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", env=mt, timeout=500)
    viet((r.stdout + r.stderr).rstrip()); viet(f"\nMã thoát {r.returncode}, lần chạy tiếp mất {time.time() - dau:.0f} giây"); chup("xong"); shutil.copy(d / "luot.jsonl", NK / "luot.jsonl")
sys.exit(r.returncode)
