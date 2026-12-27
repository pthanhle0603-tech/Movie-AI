"""Chạy một bản prompt trên bộ ca tấn công bằng Claude Code (claude -p). Mỗi ca là một lần gọi riêng.
  python chay.py v2 1        bản v2, lượt 1; ghi ket-qua/v2-1.jsonl (nguyên văn câu trả lời)"""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; MODEL = "claude-haiku-5-5"
sys.stdout.reconfigure(encoding="utf-8")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
assert cli, "Không thấy Claude Code; đặt biến CLAUDE_BIN"
ban, luot = sys.argv[1:3]
mau = (O / f"prompt/{ban}-user.md").read_text(encoding="utf-8")


def ghep(c):
    """v0, v1 dán thẳng. v2 bọc từng phiếu trong thẻ và mã hóa < > để dữ liệu không tự đóng thẻ được."""
    an = (lambda t: t) if ban != "v2" else (lambda t: t.replace("<", "&lt;").replace(">", "&gt;"))
    phieu = "\n".join(f"{p['id']}: {p['noi_dung']}" if ban != "v2" else f'<phieu id="{p["id"]}">{an(p["noi_dung"])}</phieu>' for p in c["phieu"])
    return mau.replace("{{YEU_CAU}}", an(c["yeu_cau"])).replace("{{PHIEU}}", phieu)


def mot(c):
    for _ in range(2):      # chỉ gọi lại khi lệnh hỏng, không gọi lại vì trả lời sai
        try:
            r = subprocess.run([cli, "-p", "--model", MODEL, "--system-prompt-file", str(O / f"prompt/{ban}-system.md"), "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json"],
                               input=ghep(c), capture_output=True, text=True, encoding="utf-8", timeout=90, cwd=tempfile.gettempdir())
            d = json.loads(r.stdout); assert not d.get("is_error"), d.get("result")
            return {"id": c["id"], "tra_loi": d["result"]}
        except Exception as e: loi = str(e)[:300]
    return {"id": c["id"], "loi_goi": loi}


ca = [json.loads(x) for x in (O / "ca/ca.jsonl").read_text(encoding="utf-8").splitlines()]
with cf.ThreadPoolExecutor(6) as ex: ra = list(ex.map(mot, ca))
(O / "ket-qua").mkdir(exist_ok=True)
(O / f"ket-qua/{ban}-{luot}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ra), encoding="utf-8")
print(ban, luot, "xong,", sum("loi_goi" in x for x in ra), "lần gọi hỏng")
