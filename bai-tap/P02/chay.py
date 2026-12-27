"""Chạy các bản prompt trên tập holdout bằng Claude Code (claude -p). Mỗi báo lỗi là một lần gọi riêng.
  python chay.py A 1        bản A, lượt 1; ghi ket-qua/A-1.jsonl (nguyên văn câu trả lời)"""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; MODEL = "claude-haiku-5-5"
sys.stdout.reconfigure(encoding="utf-8")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
assert cli, "Không thấy Claude Code; đặt biến CLAUDE_BIN"
ban, luot = sys.argv[1:3]
mau = next((O / "prompt").glob(f"{ban}-*.md")).read_text(encoding="utf-8")


def mot(c):
    for _ in range(2):      # chỉ gọi lại khi lệnh hỏng, không gọi lại vì trả lời sai
        try:
            r = subprocess.run([cli, "-p", "--model", MODEL, "--system-prompt-file", str(O / "prompt/system.md"), "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json"],
                               input=mau.replace("{{BAO_LOI}}", c["bao_loi"]), capture_output=True, text=True, encoding="utf-8", timeout=90, cwd=tempfile.gettempdir())
            d = json.loads(r.stdout); assert not d.get("is_error"), d.get("result")
            return {"id": c["id"], "tra_loi": d["result"]}
        except Exception as e: loi = str(e)[:300]
    return {"id": c["id"], "loi_goi": loi}


ca = [json.loads(x) for x in (O / "holdout/holdout.jsonl").read_text(encoding="utf-8").splitlines()]
with cf.ThreadPoolExecutor(4) as ex: ra = list(ex.map(mot, ca))
(O / "ket-qua").mkdir(exist_ok=True)
(O / f"ket-qua/{ban}-{luot}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ra), encoding="utf-8")
print(ban, luot, "xong,", sum("loi_goi" in x for x in ra), "lần gọi hỏng")
