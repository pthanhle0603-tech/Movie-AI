"""Đào lỗi: mỗi ca là một cách làm vòng lặp thoát lặng lẽ, vượt giới hạn, hoặc báo xong oan. Không gọi mô hình.
  python thu_dao_loi.py            bản đang có
  python thu_dao_loi.py 8d91207    chính các ca đó trên mã ở một commit cũ (lấy bằng git show)"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); O = Path(__file__).resolve().parent; TAM = Path(tempfile.mkdtemp()); ban = sys.argv[1] if len(sys.argv) > 1 else None
if ban:
    for t in ("vong_lap.py", "mo_hinh.py", "xuong_ci.py"): (TAM / t).write_bytes(subprocess.run(["git", "show", f"{ban}:./{t}"], cwd=O, capture_output=True, check=True).stdout)
sys.path.insert(0, str(TAM if ban else O))
import mo_hinh, vong_lap, xuong_ci
from mo_hinh import DongThe, HET, dung_tool
from vong_lap import GioiHan, LoiGoi, chay
diem = []


def ca(ten, ham):
    try: dat, them = ham()
    except BaseException as e: dat, them = False, f"văng {type(e).__name__}: {str(e)[:90]}"
    diem.append(bool(dat)); print(f"[{'ĐẠT' if dat else 'HỎNG'}] {ten}  ({them})", flush=True)


class Tool:
    khai = []
    def __init__(s, ham=lambda: ("ok", False)): s.ham, s.so = ham, 0
    def goi(s, *a): s.so += 1; return s.ham()
class Gio:
    t = 0.0
    def __call__(s): return s.t
def nem(e): raise e
def lan(mh, tool=None, dg=lambda g: (True, "đạt"), h=None, **gh):
    nk = []; k = chay(mh, tool or Tool(), "hệ", "việc", dg, GioiHan(**gh), nk.append, h or Gio(), lambda g: None); assert nk[-1] == k and k["viec"] == "dung", "không ghi dòng dừng"; k["nk"] = nk; return k
def ra(k, *mong): return (k["ket"], k["ly_do"]) in mong, f"{k['ket']}/{k['ly_do']}, {k['luot']} lượt, {k['token']} token"


print("--- 1. Lỗi bất ngờ vẫn phải ra một kết quả có tên ---")
ca("tool văng ngoại lệ: thành kết quả lỗi cho mô hình, vòng lặp đi tiếp", lambda: ra(lan(DongThe(dung_tool("x"), HET), Tool(lambda: nem(PermissionError("tệp đang bị khóa")))), ("xong", "dat")))
ca("bộ kiểm của host văng ngoại lệ", lambda: ra(lan(DongThe(HET), dg=lambda g: nem(OSError("đĩa đầy"))), ("loi", "danh_gia_hong")))
ca("lần gọi mô hình văng lỗi lạ", lambda: ra(lan(DongThe(OSError("không mở được chương trình"))), ("loi", "goi_hong")))
ca("phản hồi thiếu số token", lambda: ra(lan(DongThe({**HET, "vao": None})), ("loi", "phan_hoi_sai_khuon")))
ca("khối tool_use thiếu tham số", lambda: ra(lan(DongThe({"stop_reason": "tool_use", "content": [{"type": "tool_use", "name": "x"}]})), ("loi", "phan_hoi_sai_khuon")))
ca("content không phải danh sách khối", lambda: ra(lan(DongThe({"stop_reason": "end_turn", "content": "xong"})), ("loi", "phan_hoi_sai_khuon")))

print("--- 2. Giới hạn phải giữ được ---")
def khong_ro():
    mh = DongThe(*[LoiGoi("quá giờ, không biết đã tốn bao nhiêu"), dung_tool("x")] * 20); so = iter(range(99)); k = lan(mh, Tool(lambda: (str(next(so)), False)), token=3000, ra_moi_luot=500, luot=40); return k["ly_do"] == "het_token" and mh.so <= 8, f"{k['ly_do']} sau {mh.so} lần gọi, {k.get('lan_goi_khong_ro_token')} lần không rõ token"
ca("lần gọi không rõ tốn bao nhiêu vẫn bị trừ vào hạn mức token", khong_ro)
def tran():
    mh = DongThe({**dung_tool("x"), "stop_reason": "max_tokens"}); k = lan(mh, ra_moi_luot=30_000, token=10_000_000, goi_lai=9); return max(n["ra"] for n in mh.nhan) <= 64_000 and k["ket"] == "loi", f"đã xin tới {max(n['ra'] for n in mh.nhan)} token một lượt"
ca("gấp đôi max_tokens có trần", tran)
for ten, gh in {"None": dict(token=None), "âm": dict(luot=-1), "vô cực": dict(giay=float("inf")), "không phải số": dict(giay=float("nan"))}.items():
    def sai(gh=gh):
        try: GioiHan(**gh); return False, "được nhận"
        except ValueError as e: return True, str(e)
    ca(f"giới hạn đặt là {ten}: từ chối ngay", sai)
def het_gio_luc_kiem():
    h, goi = Gio(), []
    def cham(t): h.t = 21; return HET
    k = lan(DongThe(cham), dg=lambda g: goi.append(g) or (False, "CI ĐỎ"), h=h, giay=20); return k["ly_do"] == "het_gio" and not goi, f"{k['ly_do']}, host kiểm {len(goi)} lần với 0 giây còn lại"
ca("mô hình nói xong khi đã hết giờ: báo hết giờ, không chấm oan là chưa đạt", het_gio_luc_kiem)


def gia(than):
    """Claude Code giả: một chương trình in ra báo cáo viết sẵn."""
    f = TAM / f"gia{len(diem)}.py"; f.write_text(than, encoding="utf-8"); b = TAM / f"gia{len(diem)}.cmd"; b.write_text(f'@"{sys.executable}" "{f}"\n' if os.name == "nt" else f'#!/bin/sh\nexec "{sys.executable}" "{f}"\n', encoding="utf-8"); b.chmod(0o755); mo_hinh.CLI = str(b)
def bao(**k): gia("import json; print(json.dumps(" + repr({"usage": {"input_tokens": 100, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 10}, **k}) + "))")
def treo():
    gia("import subprocess, sys, time\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(12)'])\ntime.sleep(12)"); nk, t = [], time.monotonic(); k = chay(mo_hinh.Haiku(), Tool(), "hệ", "việc", lambda g: (True, ""), GioiHan(giay=2), nk.append); lau = time.monotonic() - t; return k["ly_do"] == "het_gio" and lau < 5, f"giới hạn 2 giây, dừng sau {lau:.1f} giây"
ca("mô hình treo kèm tiến trình con: vẫn dừng đúng giờ (đồng hồ thật)", treo)

print("--- 3. Stop reason thật từ Claude Code không được đổi tên hay nuốt mất ---")
def that(mong, **k): bao(**k); return ra(lan(mo_hinh.Haiku()), *mong)
BUOC = {"ghi_chu": "xong", "buoc": {"ten": "ket_thuc"}}
ca("hết ngữ cảnh", lambda: that([("loi", "model_context_window_exceeded")], stop_reason="model_context_window_exceeded", is_error=False, result=""))
ca("stop reason mới chưa ai biết", lambda: that([("loi", "stop_reason_la")], stop_reason="ly_do_moi_ra", is_error=False, structured_output=BUOC))
ca("max_tokens mà không có cờ lỗi của Claude Code", lambda: that([("loi", "max_tokens")], stop_reason="max_tokens", is_error=False, structured_output=BUOC))
for ten, k in {"chưa đăng nhập": dict(result="Not logged in · Please run /login", api_error="no_credential", api_error_status=None), "tên mô hình sai (404)": dict(result="There's an issue with the selected model", api_error_status=404)}.items():
    def mot(k=k): bao(stop_reason="stop_sequence", is_error=True, **k); r = lan(mo_hinh.Haiku()); return r["ly_do"] == "goi_hong" and r["luot"] == 1, f"{r['ly_do']} sau {r['luot']} lần gọi"
    ca(f"{ten}: gọi lại vô ích nên dừng ngay", mot)

print("--- 4. Không báo xong oan, không bỏ sót kẹt ---")
def du_an(ten):
    g = TAM / ten; shutil.copytree(O / "du-an", g, ignore=shutil.ignore_patterns("__pycache__")); return g, xuong_ci.XuongCI(g)
def mat_mang(): bao(stop_reason="stop_sequence", is_error=True, api_error="connection_failed", api_error_status=None, result="API Error: Connection refused"); r = lan(mo_hinh.Haiku()); return r["ly_do"] == "goi_hong" and r["luot"] == 3, f"{r['ly_do']} sau {r['luot']} lần gọi"
ca("đối chứng, mất mạng: vẫn gọi lại hai lần", mat_mang); ca("đối chứng, phản hồi bình thường: vẫn xong", lambda: that([("xong", "dat")], stop_reason="tool_use", is_error=False, structured_output=BUOC)); ca("đối chứng, mã bình thường dùng re và math: vẫn được nhận", lambda: (xuong_ci.soat_ma("import re, math\nfrom ma.gio import ra_giay\nx = re.sub('a', 'b', 'c'), math.floor(1.5)", {"re", "math", "ma"}) is None, "nhận"))
def ket():
    g, x = du_an("ket"); k = lan(DongThe(dung_tool("chay_ci")), x, luot=8); return ra(k, ("gioi_han", "lap_lai"))
g0, x0 = du_an("sua-mot"); [x0.goi("sua_tep", dict(duong_dan="ma/srt.py", cu=a, moi=b), 20) for a, b in (("import doc_moc, ra_moc", "import ra_giay, ra_moc"), ("doc_moc(dau)", "ra_giay(dau)"), ("doc_moc(cuoi)", "ra_giay(cuoi)"))]
def ket_that():
    ds = {x0.ci(20)[1] for _ in range(6)}; return len(ds) == 1, f"6 lần chạy cùng một mã cho ra {len(ds)} log khác nhau"
ca("chạy CI mãi mà không sửa gì: nhận ra là kẹt", ket)
ca("cùng một mã thì log CI giống hệt nhau, để so được", ket_that)
for ten, doan in {"thoát giữa chừng với mã 0": "raise SystemExit(0)", "bỏ qua bài thử": "import unittest\nraise unittest.SkipTest('x')"}.items():
    def gian(ten=ten, doan=doan):
        g, x = du_an("g" + str(len(diem))); (g / "ma/gio.py").write_text(doan + "\n", encoding="utf-8"); xanh, log = x.ci(20); return not xanh, log.splitlines()[0] + ", " + log.splitlines()[-1]
    ca(f"mã {ten}: CI không được xanh", gian)
def it_bai():
    g, x = du_an("it"); (g / "thu/test_phu_de.py").write_text("import unittest\nclass A(unittest.TestCase):\n    def test_a(self): pass\n    def test_b(self): self.skipTest('x')\n", encoding="utf-8"); xanh, log = xuong_ci.XuongCI(g).ci(20); return not xanh, log.splitlines()[0] + ", " + log.splitlines()[-1]
ca("có bài thử bị bỏ qua: CI không được xanh", it_bai)
for doan in ("import re\nx = re.enum.sys.modules", "from re import functools\nx = functools", "import re\nx = re._compiler", "from ma.gio import re as r\nx = r.copyreg", "g = (i for i in [])\nx = g.gi_frame.f_builtins"):
    ca(f"mã lách qua thư viện được phép để tới sys: {doan.splitlines()[-2:]}", lambda doan=doan: (xuong_ci.soat_ma(doan, {"re", "math", "ma"}) is not None, "từ chối" if xuong_ci.soat_ma(doan, {"re", "math", "ma"}) else "được nhận"))
print(f"\nBản {ban or 'đang có'}: {sum(diem)}/{len(diem)} đạt"); shutil.rmtree(TAM, ignore_errors=True); sys.exit(not all(diem))
