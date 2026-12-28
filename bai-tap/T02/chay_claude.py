"""Nối server T02 vào một host có mô hình thật (Claude Code, Haiku 5.5), ghi các lần gọi tool. Mỗi câu một phiên.
  python chay_claude.py <đường dẫn claude> > nhat-ky/claude.txt"""
import json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
MAY = {"mcpServers": {"so-viec": {"command": sys.executable, "args": [str(Path(__file__).with_name("may_chu.py").resolve())]}}}
CAU = ["Có những việc nào nói về miệng nhân vật? Việc nào đang mở?", "Gọi xem_viec với ma là \"4\", giữ nguyên chữ tôi gõ. Nếu lỗi thì tự sửa rồi cho tôi biết việc đó tới đâu.", "Xem giúp tôi việc XP-99."]


def phien(cau):
    with tempfile.TemporaryDirectory() as d:
        cd = Path(d, "mcp.json"); cd.write_text(json.dumps(MAY), encoding="utf-8")
        return subprocess.run([sys.argv[1], "-p", "--model", "claude-haiku-5-5", "--mcp-config", str(cd), "--strict-mcp-config", "--setting-sources", "", "--tools", "", "--allowedTools", "mcp__so-viec__tim_viec,mcp__so-viec__xem_viec",
            "--no-session-persistence", "--output-format", "stream-json", "--verbose"], input=cau, cwd=d, capture_output=True, text=True, encoding="utf-8", timeout=150).stdout


with ThreadPoolExecutor(3) as ex: ra = list(ex.map(phien, CAU))
for cau, r in zip(CAU, ra):
    print(f"===== Người dùng: {cau} =====\n")
    for d in map(json.loads, filter(str.strip, r.splitlines())):
        if d["type"] in ("assistant", "user") and isinstance(d["message"]["content"], list):
            for k in d["message"]["content"]:
                if k["type"] == "tool_use": print(f"{d['message'].get('model')} gọi: {k['name']}({json.dumps(k['input'], ensure_ascii=False)})\n")
                elif k["type"] == "tool_result": n = k["content"]; print(f"Server trả về{' (is_error=true)' if k.get('is_error') else ''}: {n if isinstance(n, str) else n[0]['text']}\n")
        elif d["type"] == "result": print(f"Mô hình trả lời: {d.get('result')}\n")
