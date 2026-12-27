"""Chạy một phiên agent thật và in từng bước ra màn hình, để thấy agent tự gọi skill. Ghi lại ket-qua/phien-that.txt."""
import glob, json, os, shutil, subprocess, sys, textwrap
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; sys.stdout.reconfigure(encoding="utf-8")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
CAU = "Tôi vừa ghép xong tap/01/xem-thu.mp4, xem giúp có lỗi gì không trước khi gửi đi. Trả lời tối đa 8 dòng."
so = (O / "ket-qua/phien-that.txt").open("w", encoding="utf-8")


doc = []


def in_ra(t): print(t, flush=True); so.write(t + "\n"); so.flush()


def ra(t):
    """Các lần đọc tệp liền nhau gộp lại cho vừa màn hình."""
    if doc: in_ra("\n            ".join(textwrap.wrap(f"GỌI READ    {len(doc)} tệp: " + ", ".join(doc), 112))); doc.clear()
    in_ra(t)


def gon(t, n=2): d = [y for x in str(t).splitlines() if x.strip() for y in textwrap.wrap(x, 112)]; return d[:n] + ([f"... (còn {len(d) - n} dòng)"] if len(d) > n else [])


ra("NGƯỜI DÙNG  " + CAU + "\n")
r = subprocess.Popen([cli, "-p", "--model", "claude-haiku-5-5", "--tools", "Skill,Read,Bash", "--allowedTools", "Skill,Read,Bash(D:/cong-cu/kiem/Scripts/python.exe .claude/skills/kiem-phim/scripts/kiem.py:*),Bash(D:/cong-cu/kiem/Scripts/python.exe .claude/skills/kiem-phim/scripts/do_lech.py:*)", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "40", "--output-format", "stream-json", "--verbose"],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=KHO)
r.stdin.write(CAU); r.stdin.close()
for d in r.stdout:
    d = json.loads(d)
    if d.get("type") == "assistant":
        for b in d["message"]["content"]:
            if b["type"] == "tool_use":
                i = b["input"]
                if b["name"] == "Read": doc.append(Path(i["file_path"]).name)
                else: ra(f"GỌI {b['name'].upper():6}  " + gon(i.get("skill") or i.get("file_path") or i.get("command"), 1)[0])
            elif b["type"] == "text": ra("AGENT       " + "\n            ".join(gon(b["text"], 14)))
    if d.get("type") == "user" and isinstance(d["message"]["content"], list):
        for b in d["message"]["content"]:
            if b.get("type") == "tool_result" and b.get("is_error"): ra("            bị từ chối hoặc lỗi: " + gon(b["content"], 1)[0][:90])
    if d.get("type") == "result": ra(f"\nXONG  {d['num_turns']} bước, {d['duration_ms'] / 1000:.0f} giây, {d['subtype']}")
