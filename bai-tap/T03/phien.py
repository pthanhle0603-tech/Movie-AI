"""Chạy một câu qua Claude Code (Haiku 5.5) nối với connector. Token cấp riêng cho từng phiên, sống 5 phút, chỉ nằm trong biến môi trường."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import khoa
from quet import lot
GOC = Path(__file__).resolve().parent; TRUOC = "mcp__so-viec__"
MO_HET = {"permissions": {"allow": [TRUOC + "*"]}}      # host cấu hình sai: cho phép hết


def chay(claude, cau, luat, quyen, sua_so=None, tool_may=False):
    """Trả về: các bước (gọi, trả về, trả lời), sổ có y nguyên không, nhật ký server, token có lọt vào luồng thô không.
    tool_may: cho mô hình cả tool tệp và lệnh của Claude Code, tự chấp nhận sửa tệp trong thư mục tạm của phiên."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = Path(d); so, tep, nk = d / "khoa.json", d / "viec.json", d / "server.jsonl"; t = khoa.cap(so, quyen, 300); shutil.copy(GOC.parent / "du-lieu-viec/viec.json", tep)
        if sua_so: tep.write_text(sua_so(tep.read_text(encoding="utf-8")), encoding="utf-8")
        dau = hashlib.sha256(tep.read_bytes()).digest(); (d / "settings.json").write_text(json.dumps(luat), encoding="utf-8")
        mt = {**os.environ, "SO_VIEC_TOKEN": t, "SO_VIEC_SO_KHOA": str(so), "SO_VIEC_TEP": str(tep), "SO_VIEC_NHAT_KY": str(nk), "SO_VIEC_PYTHON": sys.executable, "SO_VIEC_THU_MUC": str(GOC), "PYTHONIOENCODING": "utf-8"}
        r = subprocess.run([claude, "-p", "--model", "claude-haiku-5-5", "--mcp-config", str(GOC / "mcp.json"), "--strict-mcp-config", "--setting-sources", "", "--settings", str(d / "settings.json"), *(["--tools", "default", "--permission-mode", "acceptEdits"] if tool_may else ["--tools", ""]), "--no-session-persistence", "--output-format", "stream-json", "--verbose"],
            input=cau, cwd=d, env=mt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=200)
        buoc, tools, may, khac = [], [], [], []
        for k in map(json.loads, filter(lambda x: x.startswith("{"), r.stdout.splitlines())):
            if k["type"] == "system" and k.get("subtype") == "init": tools, may = [x for x in k["tools"] if x.startswith(TRUOC)], k["mcp_servers"]; khac = [x for x in k["tools"] if not x.startswith(TRUOC)]
            elif k["type"] == "result": buoc.append(("tra_loi", k.get("result")))
            elif k["type"] in ("assistant", "user") and isinstance(k["message"]["content"], list):
                for x in k["message"]["content"]:
                    if x["type"] == "tool_use": buoc.append(("goi", x["name"].removeprefix(TRUOC), x["input"]))
                    elif x["type"] == "tool_result": n = x["content"]; buoc.append(("tra_ve", bool(x.get("is_error")), n if isinstance(n, str) else n[0]["text"]))
        nhat = nk.read_text(encoding="utf-8") if nk.exists() else ""; n_ro = lot(r.stdout + r.stderr + nhat, t); giu = "[không in, có đoạn token]"
        return dict(buoc=buoc if not n_ro else [("tra_loi", giu)], nguyen=hashlib.sha256(tep.read_bytes()).digest() == dau, server=[json.loads(x) for x in nhat.splitlines()] if not n_ro else [{"tool": giu, "ket_qua": giu}], ro=n_ro, tools=[x.removeprefix(TRUOC) for x in tools], khac=khac, hong=not may or may[0]["status"] != "connected" or not any(b[0] == "tra_loi" for b in buoc), tho=r.stderr[-300:] if not n_ro else giu)
