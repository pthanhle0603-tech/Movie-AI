"""Chạy các lời gọi với một tệp mã, in kết quả thật.  python chay_ca.py <tệp mã> < danh sách {"ham","vao"}"""
import contextlib, importlib.util, json, sys
goi = json.loads(sys.stdin.buffer.read().decode("utf-8")); ra = []
with contextlib.redirect_stdout(sys.stderr):      # mã được soát có in gì cũng không lẫn vào kết quả
    s = importlib.util.spec_from_file_location("moi", sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    for c in goi:
        try: r = getattr(m, c["ham"])(**c["vao"])
        except (Exception, SystemExit) as e: ra.append({"ra": None, "nem": type(e).__name__, "chu": str(e)[:200]}); continue
        try: ra.append({"ra": json.loads(json.dumps(r)), "nem": ""})
        except (TypeError, ValueError): ra.append(None)      # kết quả không ghi được thành JSON: không so được, khác với việc hàm ném lỗi
sys.stdout.buffer.write(json.dumps(ra, ensure_ascii=False).encode("utf-8"))
