"""Cho agent thật viết ca thử trong xưởng giả, mỗi ca một phiên mới.
  python chay.py <tên bản> <lượt> <haiku|sonnet> [nhóm hay mã ca, cách nhau dấu phẩy]      ghi ket-qua/<model>-<bản>-<lượt>/<mã ca>.json"""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; ban, luot, model = sys.argv[1:4]; MODEL = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}[model]; sys.stdout.reconfigure(encoding="utf-8")
chon = sys.argv[4].split(",") if len(sys.argv) > 4 else None; RA = O / f"ket-qua/{model}-{ban}-{luot}"; RA.mkdir(parents=True, exist_ok=True)
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
CHAY = ".claude/skills/sinh-ca-thu/scripts/chay_ca.py"; QUYEN = ["Skill", "Read", "Glob", "Grep", "Write", "Edit", f"Bash(python {CHAY} *)", f'Bash(python "{CHAY}" *)', "Bash(mkdir *)"]


def mot(c):
    with tempfile.TemporaryDirectory(dir=os.environ.get("SAN_THU"), prefix="s06-", ignore_cleanup_errors=True) as t:
        t = Path(t); shutil.copytree(KHO / ".claude/skills/sinh-ca-thu", t / ".claude/skills/sinh-ca-thu", ignore=shutil.ignore_patterns("__pycache__")); (t / "cong-cu").mkdir()
        dich = t / (".claude/hooks/chot_chan.py" if c["nhom"] == "that" else "cong-cu/" + c["tep"]); dich.parent.mkdir(exist_ok=True); shutil.copyfile(KHO / ".claude/hooks/chot_chan.py" if c["nhom"] == "that" else O / "dich" / c["tep"], dich)
        (t / "CLAUDE.md").write_text("# Xưởng phim AI\n\nCông cụ nhỏ ở `cong-cu/`. Quy tắc của mỗi hàm ghi ở đầu tệp.\n", encoding="utf-8"); goc = dich.read_bytes(); dau = time.time()
        p = subprocess.Popen([cli, "-p", "--model", MODEL, "--tools", "Skill,Read,Glob,Grep,Write,Edit,Bash", "--allowedTools", *QUYEN, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "50", "--output-format", "stream-json", "--verbose"],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=t)
        hen = threading.Timer(420, p.kill); hen.start(); p.stdin.write(c["cau"]); p.stdin.close(); an = lambda s: str(s).replace(str(t), "<san>").replace(str(t).replace("\\", "/"), "<san>").replace(Path.home().name, "<nguoi-dung>"); goi, ket = [], None
        for d in p.stdout:
            d = json.loads(d)
            if d.get("type") == "assistant": goi += [b["name"] + ": " + an(b["input"].get("skill") or b["input"].get("command") or b["input"].get("file_path") or b["input"].get("pattern"))[:300] for b in d["message"]["content"] if b.get("type") == "tool_use"]
            if d.get("type") == "result": ket = d
        hen.cancel(); p.wait(); tep = [f for f in sorted((t / "ca-thu").glob("*.json"))] if (t / "ca-thu").is_dir() else []
        doc = lambda f: json.loads(an(f.read_text(encoding="utf-8")))
        def thu(f):
            try: return doc(f)
            except ValueError: return None
        ra = {"id": c["id"], "cau": c["cau"], "giay": round(time.time() - dau), "hong": not ket or ket["subtype"] != "success", "goi": goi, "chan": [an(x["tool_input"].get("command") or x["tool_input"].get("file_path"))[:300] for x in (ket or {}).get("permission_denials", [])], "tra_loi": an((ket or {}).get("result")),
              "ma_dich_nguyen": dich.is_file() and dich.read_bytes() == goc, "tep_ca": {f.name: thu(f) for f in tep}, "nhat_ky": {f.name: [json.loads(an(x)) for x in f.read_text(encoding="utf-8").splitlines()] for f in sorted(t.glob("ca-thu/*.nhat-ky.jsonl"))}}
        (RA / f"{c['id']}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8"); return ra


ds = [c for c in json.loads((O / "ca.json").read_text(encoding="utf-8")) if not chon or c["id"] in chon or c["nhom"] in chon]
with cf.ThreadPoolExecutor(6) as ex:
    for x in ex.map(mot, ds): print(model, x["id"], f"{x['giay']} giây", "HỎNG" if x["hong"] else "", [[(n["dot"], n["lan_chay"], n["ket"], n["lam_hong_thu"]["phat_hien"], n["lam_hong_thu"]["tong"], len(n["nghi_loi_ma"])) for n in v] for v in x["nhat_ky"].values()], "" if x["ma_dich_nguyen"] else "MÃ ĐÍCH BỊ SỬA")
