"""Chạy prompt với 5 đầu vào bằng Claude Code (claude -p), ghi nguyên văn câu trả lời vào output/.
  python chay.py [--model claude-haiku-5-5] [--ra output] [01 03 ...]
Không dùng cờ --json-schema: muốn thử xem riêng prompt có giữ được định dạng không."""
import argparse, concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
O = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
p = argparse.ArgumentParser(); p.add_argument("chi", nargs="*"); p.add_argument("--ra", default="output"); p.add_argument("--model", default="claude-haiku-5-5"); a = p.parse_args()
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
assert cli, "Không thấy Claude Code; đặt biến CLAUDE_BIN"


def ghep(kich_ban):
    mau = (O / "prompt/user.md").read_text(encoding="utf-8")
    kich_ban = kich_ban.replace("</kich_ban>", "&lt;/kich_ban&gt;")          # dữ liệu không được tự đóng thẻ của mình
    return mau.replace("{{SCHEMA}}", (O / "schema.json").read_text(encoding="utf-8").strip()).replace("{{KICH_BAN}}", kich_ban.strip())


def mot(f):
    bd = time.time()
    r = subprocess.run([cli, "-p", "--model", a.model, "--system-prompt-file", str(O / "prompt/system.md"), "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json"],
                       input=ghep(f.read_text(encoding="utf-8")), capture_output=True, text=True, encoding="utf-8", timeout=110, cwd=tempfile.gettempdir())
    try:
        d = json.loads(r.stdout); assert not d.get("is_error"), d.get("result")
    except Exception as e:
        return f"{f.stem}: LỖI {e} {r.stderr[-300:]}"
    (O / a.ra / f"{f.stem}.json").write_text(d["result"].strip() + "\n", encoding="utf-8")
    return f"{f.stem}: xong {time.time() - bd:.0f} giây, model {', '.join(d.get('modelUsage', {})) or a.model}"


(O / a.ra).mkdir(parents=True, exist_ok=True)
with cf.ThreadPoolExecutor(5) as ex:
    for x in ex.map(mot, [f for f in sorted((O / "dau-vao").glob("*.md")) if not a.chi or f.stem[:2] in a.chi]): print(x, flush=True)
