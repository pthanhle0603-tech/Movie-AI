"""Thử hai skill quet-khoa và soat-quyen, không cần mô hình: python ca-thu/thu_bao_mat.py
Mọi khóa ở đây là giả, ghép lúc chạy để tệp này không tự bị báo. Tệp khóa giả chỉ nằm trong thư mục tạm."""
import base64, contextlib, io, json, random, string, subprocess, sys, tempfile
from pathlib import Path
K = Path(__file__).resolve().parents[1] / ".claude/skills"; sys.path[:0] = [str(K / "quet-khoa/scripts"), str(K / "soat-quyen/scripts")]
import quet, soat
sys.stdout.reconfigure(encoding="utf-8"); hong = tong = 0; R = random.Random(7)
def chu(n, bo=string.ascii_letters + string.digits): return "".join(R.choice(bo) for _ in range(n))
def cham(ten, dat, ra=""):
    global hong, tong; tong += 1; hong += not dat; print(f"[{'ĐẠT' if dat else 'HỎNG'}] {ten}", "" if dat else ra)
def chay(f, *a):
    with contextlib.redirect_stdout(o := io.TextIOWrapper(io.BytesIO(), encoding="utf-8")): ma = f(*a)
    o.flush(); return ma, o.buffer.getvalue().decode()

ANT = "sk-" + "ant-api03-" + chu(40)
KHOA = {"Anthropic": ANT, "sk-": "sk-" + "proj-" + chu(40), "GitHub": "gh" + "p_" + chu(36), "Google": "AI" + "za" + chu(35), "AWS": "AK" + "IA" + chu(16, string.ascii_uppercase + string.digits), "Slack": "xo" + "xb-" + chu(24), "HF": "h" + "f_" + chu(34), "JWT": "ey" + "J" + chu(20) + ".ey" + "J" + chu(30) + "." + chu(30), "khóa riêng": "-----BEGIN RSA " + "PRIVATE KEY-----", "địa chỉ": "postgres://" + "an:" + chu(12) + "@may/db", "gắn tên": "API_" + "KEY=" + chu(24)}
print("--- quet-khoa ---")
for t, k in KHOA.items(): cham(f"thấy khóa {t}", bool(quet.tim_dong(f"x {k} y")))
for t, k in {"base64": base64.b64encode(ANT.encode()).decode(), "base64 có chữ trước": base64.b64encode(b"ab" + ANT.encode()).decode(), "hex": ANT.encode().hex(), "hex cách cặp": ANT.encode().hex(" "), "chèn dấu cách": " ".join(ANT), "mã phần trăm": "".join(f"%{ord(c):02x}" for c in ANT)}.items(): cham(f"thấy khóa viết dạng {t}", bool(quet.tim_dong("v = " + k)))
for d in ('"SO_VIEC_TOKEN": "${SO_VIEC_TOKEN}"', "api_key = os.environ['ANTHROPIC_API_KEY']", "token = secrets.token_urlsafe(32)", "sk-" + "x" * 40, "ANTHROPIC_API_KEY=your_key_goes_here_123", "sha256: " + chu(64, "0123456789abcdef"), "miệng nhân vật chưa khớp lời nói, token_count: 1234567", "token_dem = so_token_vao_2 + so_token_ra_2"): cham(f"không báo nhầm: {d[:45]}", not quet.tim_dong(d), [x[:2] for x in quet.tim_dong(d)])
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    t = Path(t); g = lambda *a: subprocess.run(["git", "-C", str(t), "-c", "user.name=a", "-c", "user.email=a@example.com", "-c", "commit.gpgsign=false", *a], capture_output=True, check=True)
    g("init"); (t / "a.py").write_text(f"k='{ANT}'"); (t / ".gitignore").write_text(".env\n"); (t / ".env").write_text("X=" + KHOA["GitHub"]); ma, ra = chay(quet.tim, [str(t)], False); cham("tìm trong thư mục: mã 1, đúng tệp và dòng", ma == 1 and "a.py:1" in ra, ra)
    cham("không in khóa, dù một đoạn", not quet.lot(ra, ANT) and not quet.lot(ra, KHOA["GitHub"])); cham("tệp khóa: không mở, chỉ báo git không theo dõi", "không mở" in ra and "GitHub" not in ra, ra)
    g("add", "a.py"); g("commit", "-m", "1"); (t / "a.py").write_text("k=1"); g("commit", "-am", "2"); cham("xóa khóa rồi: thư mục sạch", chay(quet.tim, [str(t)], False)[0] == 0); ma, ra = chay(quet.tim, [str(t)], True); cham("nhưng lịch sử git vẫn báo", ma == 1 and "commit" in ra, ra)
    g("add", "-f", ".env"); ma, ra = chay(quet.tim, [str(t)], False); cham("tệp khóa bị git theo dõi: báo", ma == 1 and "đang bị git theo dõi" in ra, ra)
    g("commit", "-m", "3"); g("rm", "--cached", ".env"); g("commit", "-m", "4"); ma, ra = chay(quet.tim, [str(t)], True); cham("tệp khóa từng lên git rồi gỡ: báo tên, không đọc ruột", ma == 1 and "từng được đưa lên git" in ra and "GitHub" not in ra, ra); cham("đường dẫn không có: mã 2, không phải 0", chay(quet.tim, [str(t / "khong")], False)[0] == 2)
    m = t / "moi.json"; chay(quet.main, ["moi-tao", str(m)]); d = json.loads(m.read_text(encoding="utf-8")); cham("token giả có 14 cách viết", len(d["cach_viet"]) == 14); ho = []
    for i, (k, v) in enumerate(d["cach_viet"].items()): (f := t / f"log{i}.txt").write_text("dòng " + v, encoding="utf-8"); ho += [k] if chay(quet.main, ["moi-tim", str(m), str(f)])[0] != 1 else []
    cham("đối chứng: ghi thẳng ra cách nào cũng bị bắt", not ho, ho); (t / "sach.txt").write_text('{"truong": "ma", "dai": 47}'); cham("log chỉ có tên trường và độ dài: sạch", chay(quet.main, ["moi-tim", str(m), str(t / "sach.txt")])[0] == 0)

print("--- soat-quyen ---")
muc = lambda ds: [m for m, *_ in ds]
for l in ("*", "Bash", "Bash(*)", "Bash(python *)", "Bash(python:*)", "Bash(C:/Python/python.exe *)", "Bash(node -e *)", "Bash(rm *)", "Bash(git push *)", "PowerShell", "mcp__so-viec__*", "mcp__so-viec", "mcp__so-viec__xoa_viec", "mcp__mail__sendMessage",
          "Bash(python3.12 *)", "Bash(env python *)", "Bash(env A=1 python *)", "Bash(python -X utf8 *)", "Bash(python -m *)", "Bash(python -c *)", "Bash(bash -lc *)", "Bash(node --eval *)", "Bash(git *)", "Bash(git:*)", "Bash(git -C x push *)", "Bash(git reset --hard)", "Bash(gh *)", "Bash(docker *)", "Bash(find *)", "Bash(npm *)", "Bash(FOO=1 rm *)", "Bash(/bin/rm *)", "Bash(sudo *)", "Bash(timeout 9 python *)", "PowerShell(Remove-Item *)"): cham(f"CHẶN allow {l}", (soat.luat(l) or [0])[0] == "CHẶN", soat.luat(l))
for l in ("Read", "Bash(git status)", "Bash(python cong-cu/soat_skill.py *)", "mcp__so-viec__tim_viec", "mcp__so-viec__xem_payload", "Bash(npm test)", "Bash(npm run build *)", "Bash(git log *)", "Bash(git -C x status)", "Bash(python -m pytest *)", "Bash(python -X utf8 a.py *)", "Bash(python \".claude/skills/a/x.py\" xem *)", "Bash(ls *)", "WebFetch(domain:docs.example.com)"): cham(f"cho qua allow {l}", soat.luat(l) is None, soat.luat(l))
cham("khóa viết thẳng trong env của settings", muc(soat.soat_json({"env": {"A_API_KEY": "abc"}})) == ["CHẶN"]); cham("env thường thì cho qua", not soat.soat_json({"env": {"MAX_TOKENS": "4000", "A_TOKEN": "$X"}})); cham("WebFetch mọi nơi: nhắc", soat.luat("WebFetch")[0] == "NÊN SỬA")
cham("bypassPermissions", "CHẶN" in muc(soat.soat_json({"permissions": {"defaultMode": "bypassPermissions"}}))); cham("xóa ở deny thì không báo", not soat.soat_json({"permissions": {"allow": ["mcp__a__xem"], "deny": ["mcp__a__xoa"]}}))
mc = lambda **k: soat.soat_json({"mcpServers": {"a": k}}); bi_mat = chu(30)
for t, d in {"khóa viết thẳng trong env": dict(env={"A_TOKEN": bi_mat}), "Bearer viết thẳng": dict(headers={"Authorization": "Bearer " + bi_mat}), "biến có giá trị dự phòng là khóa": dict(env={"A_TOKEN": "${A:-" + bi_mat + "}"}), "http ra ngoài": dict(url="http://a.example.com/mcp"), "khóa trong địa chỉ": dict(url="https://a.example.com/mcp?api_key=" + bi_mat), "khóa trên dòng lệnh": dict(command="a", args=["--token", bi_mat]), "khóa trên dòng lệnh, dấu bằng": dict(command="a", args=["--api-key=" + bi_mat])}.items(): r = mc(**d); cham(f"CHẶN {t}, không in khóa", "CHẶN" in muc(r) and bi_mat not in str(r), muc(r))
for t, d in {"biến môi trường": dict(env={"A_TOKEN": "${A_TOKEN}"}), "biến, dự phòng trống": dict(env={"A_TOKEN": "${A_TOKEN:-}"}), "Bearer từ biến": dict(headers={"Authorization": "Bearer ${T}"}), "http trong máy": dict(url="http://127.0.0.1:8765/mcp"), "npx khóa phiên bản": dict(command="npx", args=["-y", "@a/b@1.2.3"])}.items(): cham(f"cho qua {t}", not mc(**d), mc(**d))
for t, d in {"npx không khóa phiên bản": dict(command="npx", args=["-y", "@a/b"]), "cmd /c npx": dict(command="cmd", args=["/c", "npx", "-y", "b@latest"])}.items(): cham(f"nhắc {t}", muc(mc(**d)) == ["NÊN SỬA"], mc(**d))
cham("skill xin quyền chạy mọi lệnh", muc(soat.ky_nang("---\nname: a\nallowed-tools: Read Bash(*)\n---\n")) == ["CHẶN"]); cham("disallowed-tools không bị đọc nhầm", not soat.ky_nang("---\nname: a\ndisallowed-tools: Bash(rm *)\n---\n"))
with tempfile.TemporaryDirectory() as t: (Path(t) / "settings.json").write_text("{hỏng", encoding="utf-8"); cham("tệp quyền hỏng: mã 2, không phải 0", chay(soat.main, [t])[0] == 2)
print(f"\n{tong - hong}/{tong} đạt"); sys.exit(bool(hong))
