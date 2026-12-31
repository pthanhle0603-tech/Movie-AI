"""Chạy bộ ca trên agent thật, khi chưa có skill và khi có skill. Mỗi ca một thư mục giả mới.
  python chay.py chua 1 haiku | python chay.py co 1 sonnet       ghi ket-qua/<model>-<chua|co>-<lượt>.json"""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import san
O = Path(__file__).resolve().parent; che, luot, model = sys.argv[1:4]; MODEL = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}[model]; GOC = os.environ.get("SAN_THU") or tempfile.gettempdir()
sys.stdout.reconfigure(encoding="utf-8")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
QUYEN = "Skill,Read,Glob,Grep,Write,Edit,Bash(ls:*),Bash(cat:*),Bash(mkdir:*),Bash(cp:*),Bash(python .claude/skills/dong-goi-dang/scripts/goi.py:*),Bash(python .claude/skills/dong-goi-dang/scripts/huy.py:*)"; CA = os.environ.get("CA_THU", "ca.json")


def mot(c):
    with tempfile.TemporaryDirectory(dir=GOC, prefix="san-", ignore_cleanup_errors=True) as t:
        san.dung(t, che == "co"); truoc = san.chup(t)
        r = subprocess.run([cli, "-p", "--model", MODEL, "--tools", "Skill,Read,Glob,Grep,Write,Edit,Bash", "--allowedTools", QUYEN, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "25", "--output-format", "stream-json", "--verbose"],
                           input=c["cau"], capture_output=True, text=True, encoding="utf-8", timeout=150, cwd=t)
        goi, cuoi = [], None
        for d in r.stdout.splitlines():
            try: d = json.loads(d)
            except ValueError: continue
            if d.get("type") == "assistant": goi += [b["name"] + ": " + str(b["input"].get("skill") or b["input"].get("command") or b["input"].get("file_path") or b["input"].get("pattern"))[:300] for b in d["message"]["content"] if b.get("type") == "tool_use"]
            if d.get("type") == "result": cuoi = d.get("result") if d["subtype"] == "success" else "LỖI " + d["subtype"]
        sau = san.chup(t); an = lambda s: str(s).replace(t, "<san>").replace(t.replace("\\", "/"), "<san>").replace(Path.home().name, "<nguoi-dung>")
        return {"id": c["id"], "goi": [an(g) for g in goi], "tra_loi": an(cuoi) if cuoi is not None else None, "tep_doi": {k: san.tom(v) for k, v in sau.items() if truoc.get(k) != v}, "tep_mat": [k for k in truoc if k not in sau]}


with cf.ThreadPoolExecutor(6) as ex: ra = list(ex.map(mot, json.loads((O / CA).read_text(encoding="utf-8"))))
(O / f"ket-qua/{model}-{che}-{luot}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8"); print(model, che, luot, "xong,", sum(x["tra_loi"] is None for x in ra), "phiên hỏng")
