"""Hỏi agent thật từng câu và ghi lại skill đầu tiên nó gọi. Mỗi câu một phiên mới, trong thư mục giả có đủ 6 skill của xưởng, chỉ đọc.
  python chay.py <v0|v1|v2|v3|v4> <chinh|giu_rieng|bay> <lượt> [haiku|sonnet]      ghi ket-qua/<model>-<bản>-<bộ>-<lượt>.json"""
import concurrent.futures as cf, glob, json, os, re, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; sys.stdout.reconfigure(encoding="utf-8")
ban, bo, luot = sys.argv[1:4]; model = sys.argv[4] if len(sys.argv) > 4 else "haiku"; MODEL = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}[model]
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)


def san(t):
    """Chép SKILL.md của mọi skill, thay dòng mô tả bằng bản đang thử trong mo-ta/."""
    mo = json.loads((O / f"mo-ta/{ban}.json").read_text(encoding="utf-8"))
    for s in (KHO / ".claude/skills").glob("*/SKILL.md"):
        d = t / ".claude/skills" / s.parent.name; d.mkdir(parents=True); chu = s.read_text(encoding="utf-8")
        if s.parent.name in mo: chu = re.sub(r"^description: .*$", lambda _: "description: " + mo[s.parent.name], chu, count=1, flags=re.M)
        (d / "SKILL.md").write_text(chu, encoding="utf-8")
    shutil.copyfile(KHO / "CLAUDE.md", t / "CLAUDE.md"); phim = sorted((O.parent / "S03/phim-mau").glob("*.mp4"))
    d = t / "tap/01"; d.mkdir(parents=True)
    for ten, p in zip(("xem-thu.mp4", "xem-thu-ban1.mp4", "xem-thu-ban2.mp4"), phim): shutil.copyfile(p, d / ten)
    for ten in ("kich-ban.md", "phu-de.srt", "nhip.json"): shutil.copyfile(KHO / "tap/01" / ten, d / ten)


def mot(c, t):
    r = subprocess.Popen([cli, "-p", "--model", MODEL, "--tools", "Skill,Read,Glob,Grep", "--allowedTools", "Skill,Read,Glob,Grep", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "15", "--output-format", "stream-json", "--verbose"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=t)
    hen = threading.Timer(100, r.kill); hen.start(); r.stdin.write(c["cau"]); r.stdin.close(); goi, truoc, xong, ket = None, [], False, None
    for d in r.stdout:
        d = json.loads(d); xong |= d.get("type") == "result"; ket = d.get("subtype") if d.get("type") == "result" else ket
        for b in d["message"]["content"] if d.get("type") == "assistant" else []:
            if b.get("type") != "tool_use": continue
            if b["name"] == "Skill": goi = b["input"].get("skill"); break
            truoc.append(b["name"])
        if goi: break
    hen.cancel(); r.kill(); r.wait()      # biết skill nào được chọn rồi thì dừng phiên, không cần chạy hết việc
    return {"id": c["id"], "goi": goi, "cong_cu_truoc_do": truoc, "ket_thuc": "gọi skill" if goi else ket, "hong": not (goi or xong)}


ca = [c for c in json.loads((O / "cau-hoi.json").read_text(encoding="utf-8")) if c["bo"] == bo]
with tempfile.TemporaryDirectory(prefix="s04-", ignore_cleanup_errors=True) as t:
    san(Path(t))
    with cf.ThreadPoolExecutor(6) as ex: ra = list(ex.map(lambda c: mot(c, t), ca))
(O / f"ket-qua/{model}-{ban}-{bo}-{luot}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
sai = [(c["id"], c["cau"], x["goi"]) for c, x in zip(ca, ra) if (x["goi"] == "kiem-phim") != (c["nhom"] == "nen") or c["nhom"] == "gan_giong" and x["goi"] != c["skill"]]
print(f"{model} {ban} {bo} {luot}: đúng {len(ca) - len(sai)}/{len(ca)}, hỏng {sum(x['hong'] for x in ra)}", *[f"{i} -> {g} | {c}" for i, c, g in sai], "chưa trả lời xong: " + str(sum(x["ket_thuc"] == "error_max_turns" for x in ra)), sep="\n   ")
