"""Cho mô hình thật (Haiku 5.5, qua Claude Code) tự đề xuất gọi tool T01, ghi nguyên khối tool_use và tool_result. Mỗi câu một phiên.
  python chay_claude.py <đường dẫn claude> > nhat-ky-mo-hinh.txt"""
import json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
def may(co): return {"mcpServers": {"so-viec": {"command": sys.executable, "args": [str(Path(__file__).with_name("noi_claude.py").resolve()), *co]}}}
GIAU = ["--giau-dang"]      # xem noi_claude.py
CAU = [("Việc XP-07 tới đâu rồi?", []), ("Việc XP-42 tới đâu rồi?", []), *[("Việc số 7 tới đâu rồi?", GIAU)] * 3]


def phien(ca):
    cau, co = ca
    with tempfile.TemporaryDirectory() as d:
        cd = Path(d, "mcp.json"); cd.write_text(json.dumps(may(co)), encoding="utf-8")
        return subprocess.run([sys.argv[1], "-p", "--model", "claude-haiku-5-5", "--mcp-config", str(cd), "--strict-mcp-config", "--setting-sources", "", "--tools", "", "--allowedTools", "mcp__so-viec__tra_trang_thai_viec",
            "--no-session-persistence", "--output-format", "stream-json", "--verbose"], input=cau, cwd=d, capture_output=True, text=True, encoding="utf-8", timeout=150).stdout


def in_ra(ten, d): print(f"{ten}\n{json.dumps(d, ensure_ascii=False, indent=2)}\n")


with ThreadPoolExecutor(3) as ex: ra = list(ex.map(phien, CAU))
for (cau, co), r in zip(CAU, ra):
    print(f"===== Người dùng: {cau}{' (mô hình không được cho biết dạng mã)' if co else ''} =====\n")
    for d in map(json.loads, filter(str.strip, r.splitlines())):
        if d["type"] in ("assistant", "user") and isinstance(d["message"]["content"], list):
            for k in d["message"]["content"]:
                if k["type"] == "tool_use": in_ra(f"Mô hình {d['message'].get('model')} đề xuất:", {x: k[x] for x in ("type", "id", "name", "input")})
                elif k["type"] == "tool_result": in_ra("Host trả về:", k)
        elif d["type"] == "result": print(f"Mô hình trả lời: {d.get('result')}\n")
