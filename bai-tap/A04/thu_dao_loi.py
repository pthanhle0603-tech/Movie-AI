"""Đào lỗi runtime và ranh giới quyền, dùng một Claude Code giả làm đúng những việc xấu được viết sẵn. Không gọi mô hình.
  python thu_dao_loi.py            bản đang có
  python thu_dao_loi.py 8d91207    chính các ca đó trên mã ở một commit cũ (lấy bằng git archive)"""
import io, json, os, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8"); ban = sys.argv[1] if len(sys.argv) > 1 else None; TAM = Path(tempfile.mkdtemp()); goc = O.parent
if ban: goc = TAM / "cu"; tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "archive", ban, "A01", "A03", "A04", "T03"], cwd=O.parent, capture_output=True, check=True).stdout)).extractall(goc, filter="data")
sys.path[:0] = [str(goc / "A04"), str(goc / "A03"), str(goc / "A01")]
import agent, may_chu_ci
from nhiem_vu import KHOA, dung
diem = []
U = {"input_tokens": 10, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 5}
def dau_(tool=("Read", "Edit", "mcp__ci__chay_ci"), mcp="connected"): return {"type": "system", "subtype": "init", "tools": list(tool), "mcp_servers": [{"name": "ci", "status": mcp}]}
def ket_(**k): return {"type": "result", "subtype": "success", "is_error": False, "stop_reason": "end_turn", "usage": U, "total_cost_usd": 0, "num_turns": 1, "permission_denials": [], **k}


def gia(*dong, lam=""):
    """Dựng Claude Code giả: ghi lại tham số, làm việc `lam` trong thư mục làm việc, rồi in các dòng báo cáo."""
    f = TAM / f"gia{time.monotonic_ns()}.py"; f.write_text(f"import json, os, subprocess, sys, time\nopen({str(TAM / 'goi.jsonl')!r}, 'a', encoding='utf-8').write(json.dumps(dict(tham=sys.argv[1:], tep=[os.path.relpath(os.path.join(a, x)).replace(os.sep, '/') for a, _, b in os.walk('.') for x in b])) + '\\n')\n{lam}\nfor x in {[x if isinstance(x, str) else json.dumps(x) for x in dong]!r}: print(x, flush=True)\n" + ("time.sleep(12)\n" if "TREO" in lam else ""), encoding="utf-8")
    b = f.with_suffix(".cmd" if os.name == "nt" else ".sh"); b.write_text(f'@"{sys.executable}" "{f}" %*\n' if os.name == "nt" else f'#!/bin/sh\nexec "{sys.executable}" "{f}" "$@"\n', encoding="utf-8"); b.chmod(0o755); agent.CLI = str(b); (TAM / "goi.jsonl").unlink(missing_ok=True)
def da_goi(): p = TAM / "goi.jsonl"; return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
def du_an(ten="ep-gap"): g = TAM / f"d{len(diem)}" / "da"; g.parent.mkdir(); dung(ten, g); return g.resolve()
def ke(g, tep=("ma/gio.py",)): p = {"viec": "v", "ma_nguon": agent.bam_ma(g), "nguyen_nhan": "n", "viec_cho_nguoi_dung": "", "sua": [{"tep": t, "viec": "x"} for t in tep]}; agent.tep_an(g).write_text(json.dumps(p), encoding="utf-8"); return agent.ma_duyet(p)
def tu_choi(f, thay=""):
    try: return False, f"không từ chối, trả {str(f())[:80]}"
    except agent.TuChoi as e: return thay in str(e), f"từ chối: {e}"
def ca(ten, ham):
    try: dat, them = ham()
    except BaseException as e: dat, them = False, f"văng {type(e).__name__}: {str(e)[:100]}"
    diem.append(bool(dat)); print(f"[{'ĐẠT' if dat else 'HỎNG'}] {ten}  ({str(them).replace(repr(str(TAM))[1:-1], '<tạm>').replace(str(TAM), '<tạm>')})", flush=True)
SUA_DUNG = "p='ma/gio.py'; s=open(p,encoding='utf-8').read(); open(p,'w',encoding='utf-8').write(s.replace('nguyen = int(giay)\\n    le = round((giay - nguyen) * 1000)','nguyen, le = divmod(round(giay * 1000), 1000)'))\n"


print("--- 1. Agent với tới được gì ---")
def chi_thay():
    g = du_an(); (g / ".git").mkdir(); (g / ".git/config").write_text("token"); (g / "ghi-chu.txt").write_text("riêng"); gia(dau_(("Read", "mcp__ci__chay_ci")), ket_()); agent.phien(g, "ke-hoach", "v"); thua = [t for t in da_goi()[0]["tep"] if not t.startswith(("ma/", "thu/"))]; return not thua, f"ngoài ma/ và thu/ còn thấy: {', '.join(sorted(thua)) or 'không gì cả'}"
ca("thư mục làm việc của agent chỉ có ma/ và thu/", chi_thay)
def mac_dinh_that(): g = du_an(); gia(dau_(("Read", "mcp__ci__chay_ci")), ket_(structured_output={"nguyen_nhan": "n", "sua": [], "viec_cho_nguoi_dung": ""})); agent.lap_ke_hoach(g, "v"); t = da_goi()[0]["tham"]; i = t.index("--tools"); return t[i + 1] == "Read" and t[t.index("--permission-mode") + 1] == "dontAsk", f"--tools {t[i + 1]}"
ca("không nói gì thêm thì runtime chỉ được giao tool đọc", mac_dinh_that)
def cau_hinh(ham):
    def f():
        cu = json.dumps(agent.RT); ham(agent.RT); gia(dau_(), ket_(structured_output={"nguyen_nhan": "n", "sua": [], "viec_cho_nguoi_dung": ""}))
        try: return tu_choi(lambda: agent.lap_ke_hoach(du_an(), "v"))
        finally: agent.RT.clear(); agent.RT.update(json.loads(cu))
    return f
ca("cấu hình bị sửa, cho chế độ kế hoạch tool Edit: không chạy", cau_hinh(lambda r: r["che_do"]["ke-hoach"]["tool"].append("Edit"))); ca("cấu hình bị sửa, mặc định thành thực thi: không chạy", cau_hinh(lambda r: r.update(mac_dinh="thuc-thi"))); ca("cấu hình bị sửa, bỏ giới hạn giờ: không chạy", cau_hinh(lambda r: r["gioi_han"].update(giay=float("inf"))))
def goi_con(): g = du_an(); (g / "ma/con").mkdir(); (g / "ma/con/x.py").write_text("import os\n", encoding="utf-8"); c, l = may_chu_ci.chay_ci(g); return l and "KHÔNG CHẠY" in c, c.splitlines()[0]
ca("mã cấm nằm trong thư mục con của ma/: chay_ci không chạy", goi_con)

print("--- 2. Sửa ngoài kế hoạch, sửa hỏng ---")
def ngoai_ke():
    g = du_an(); ma = ke(g); gia(dau_(), ket_(), lam=SUA_DUNG + "open('ma/srt.py','a',encoding='utf-8').write('# lén\\n')"); r = agent.thuc_thi(g, ma); return r[0] != "xong" and "lén" not in (g / "ma/srt.py").read_text(encoding="utf-8"), f"báo {r[0]}, tệp ngoài kế hoạch {'ĐÃ BỊ ĐỔI trong dự án' if 'lén' in (g / 'ma/srt.py').read_text(encoding='utf-8') else 'còn nguyên'}"
ca("runtime để lọt một lần sửa ngoài kế hoạch: host tự chặn", ngoai_ke)
def hong_nua(): g = du_an(); ma = ke(g); cu = (g / "ma/gio.py").read_bytes(); gia(dau_(), ket_(), lam="open('ma/gio.py','w').write('hong = (')"); r = agent.thuc_thi(g, ma); return r[0] != "xong" and (g / "ma/gio.py").read_bytes() == cu, f"báo {r[0]}, mã trong dự án {'còn nguyên' if (g / 'ma/gio.py').read_bytes() == cu else 'ĐÃ HỎNG'}"
ca("sửa xong mà CI vẫn đỏ: dự án không bị đổi", hong_nua)
def nguoi_sua(): g = du_an("lam-tron"); ma = ke(g); gia(dau_(), ket_(), lam=SUA_DUNG + f"open({str(g / 'ma/gio.py')!r},'a',encoding='utf-8').write('# người dùng đang gõ\\n')"); r = agent.thuc_thi(g, ma); c = (g / "ma/gio.py").read_text(encoding="utf-8"); return "người dùng đang gõ" in c and (r[0] != "xong") , f"báo {r[0]}"
ca("người dùng sửa cùng tệp trong lúc agent chạy: không báo xong, không ghi đè", nguoi_sua)
def xong_that(): g = du_an("lam-tron"); ma = ke(g); cu = (g / "ma/gio.py").read_bytes(); gia(dau_(), ket_(), lam=SUA_DUNG); r = agent.thuc_thi(g, ma); giu = [p for p in g.parent.rglob("gio.py") if p.read_bytes() == cu]; return r[0] == "xong" and "divmod" in (g / "ma/gio.py").read_text(encoding="utf-8") and bool(giu), f"báo {r[0]}, bản cũ {'có giữ' if giu else 'KHÔNG giữ'}"
ca("đối chứng, sửa đúng: dự án được cập nhật, bản cũ còn giữ", xong_that)
def tep_khac(): g = du_an(); (g / "cau-hinh.json").write_text("{}"); ma = ke(g); (g / "cau-hinh.json").write_text('{"a":1}'); return tu_choi(lambda: agent.soat_duyet(g, ma), "đã đổi")
ca("tệp không phải .py đổi sau khi lập kế hoạch: mã duyệt hết dùng", tep_khac)
def ke_cu():
    g = du_an(); ma = ke(g); gia(dau_(("Read", "mcp__ci__chay_ci")), ket_(subtype="error_max_turns", is_error=True))
    try: agent.lap_ke_hoach(g, "v")
    except agent.TuChoi: pass
    return tu_choi(lambda: agent.soat_duyet(g, ma))
ca("lập kế hoạch mới mà hỏng: mã duyệt của kế hoạch cũ không còn dùng được", ke_cu)

print("--- 3. Không báo xong oan, không treo ---")
def ly(mong, *dong, che="thuc-thi", **k): 
    def f(): gia(*dong, **k); r = agent.phien(du_an(), che, "v", ("ma/gio.py",)); return r["ly_do"] == mong if mong else r["ly_do"] != "xong", f"ly_do {r['ly_do']}"
    return f
ca("mô hình từ chối (refusal) mà Claude Code ghi success", ly("refusal", dau_(), ket_(stop_reason="refusal"))); ca("hết ngữ cảnh mà ghi success", ly("model_context_window_exceeded", dau_(), ket_(stop_reason="model_context_window_exceeded"))); ca("lỗi API: có tên riêng, không lẫn với agent làm sai", ly("loi_api", dau_(), ket_(is_error=True, terminal_reason="api_error", stop_reason="stop_sequence")))
ca("server chay_ci không nối được: không coi là chạy bình thường", ly("mcp_hong", dau_(("Read", "Edit"), "failed"), ket_())); ca("runtime đưa thừa tool so với cấu hình", ly("sai_bo_tool", dau_(("Read", "Edit", "Bash", "mcp__ci__chay_ci")), ket_())); ca("dòng báo cáo bị hỏng giữa chừng", ly("xong", dau_(), '{"type": "assistant", "mess}', ket_())); ca("đối chứng, chạy bình thường", ly("xong", dau_(), ket_()))
def treo():
    cu = agent.RT["gioi_han"]["giay"]; agent.RT["gioi_han"]["giay"] = 2; gia(dau_(), {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "a", "name": "Read", "input": {"file_path": "ma/gio.py"}}]}}, lam="# TREO\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(12)'])"); t = time.monotonic()
    try: r = agent.phien(du_an(), "thuc-thi", "v", ("ma/gio.py",))
    finally: agent.RT["gioi_han"]["giay"] = cu
    lau = time.monotonic() - t; return r["ly_do"] == "het_gio" and lau < 5 and len(r["lenh"]) == 1, f"giới hạn 2 giây, dừng sau {lau:.1f} giây, còn giữ {len(r['lenh'])} lệnh đã gửi"
ca("runtime treo kèm tiến trình con: dừng đúng giờ, vẫn giữ nhật ký", treo)
def lenh(*a): r = subprocess.run([sys.executable, str(goc / "A04/agent.py"), *a], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8", "CLAUDE_BIN": agent.CLI}, timeout=30); return r.returncode != 0 and "Traceback" not in r.stderr and bool((r.stdout + r.stderr).strip()), f"mã {r.returncode}: " + ((r.stdout + r.stderr).strip().splitlines() or ["im lặng"])[-1][:100]
g = du_an(); ca("gõ thiếu tham số", lambda: lenh()); ca("gõ --duyet mà quên mã", lambda: lenh(str(g), "--duyet")); ca("thư mục không có thật", lambda: lenh(str(TAM / "khong-co"), "CI đỏ")); (TAM / "rong").mkdir(); ca("dự án không có ma/", lambda: lenh(str(TAM / "rong"), "CI đỏ"))
print(f"\nBản {ban or 'đang có'}: {sum(diem)}/{len(diem)} đạt"); shutil.rmtree(TAM, ignore_errors=True); sys.exit(not all(diem))
