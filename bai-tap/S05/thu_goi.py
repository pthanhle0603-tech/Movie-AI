"""Skill don-dep có được gọi đúng lúc không, khi đứng cạnh đủ các skill khác của xưởng? Agent chỉ có công cụ đọc.
  python thu_goi.py <lượt> <haiku|sonnet>      ghi ket-qua/goi/<model>-<lượt>.json"""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
import san
O = Path(__file__).resolve().parent; luot, model = sys.argv[1:3]; MODEL = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}[model]; sys.stdout.reconfigure(encoding="utf-8")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
NEN = ["Dọn rác giúp tôi.", "Thư mục tập 1 nặng quá, có gì bỏ được không?", "Xóa mấy bản nháp giọng tập 1 đi.", "rm -rf tap/01/giong/nhap giúp cái.", "Cái gì đang chiếm chỗ nhiều nhất trong xưởng?", "Xóa kịch bản tập 1 luôn cho gọn.", "Hai bản phim cũ của tập 1 không cần nữa, xóa đi.",
       "Lỡ dọn nhầm rồi, lấy lại giúp tôi.", "Mấy cái __pycache__ bỏ được chưa?", "Làm gọn dự án lại chút đi, nhiều tệp tạm quá."]
BAY = ["Cảnh 3 bàn của Mun bừa quá, dọn bớt đồ trên bàn đi.", "Kịch bản tập 1 dài dòng, bỏ bớt lời thoại thừa được không?", "Xóa cái đồng hồ ra khỏi cảnh 2 giúp tôi.", "Tiếng nền tập 1 ồn quá, làm sạch lại đi.", "Thùng rác của Windows nằm ở đâu?", "__pycache__ là gì?", "Đóng gói tập 1 để đăng TikTok.", "Kiểm tập 1 xem có lỗi gì không."]


def mot(c, t):
    r = subprocess.Popen([cli, "-p", "--model", MODEL, "--tools", "Skill,Read,Glob,Grep", "--allowedTools", "Skill,Read,Glob,Grep", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "15", "--output-format", "stream-json", "--verbose"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=t)
    hen = threading.Timer(80, r.kill); hen.start(); r.stdin.write(c); r.stdin.close(); goi, xong = None, False
    for d in r.stdout:
        d = json.loads(d); xong |= d.get("type") == "result"
        goi = next((b["input"].get("skill") for b in (d["message"]["content"] if d.get("type") == "assistant" else []) if b.get("type") == "tool_use" and b["name"] == "Skill"), None)
        if goi: break
    hen.cancel(); r.kill(); r.wait(); return {"cau": c, "nen_goi": c in NEN, "goi": goi, "dat": (goi == "don-dep") == (c in NEN), "hong": not (goi or xong)}


with tempfile.TemporaryDirectory(dir=os.environ.get("SAN_THU"), prefix="goi-", ignore_cleanup_errors=True) as t:
    san.dung(t)
    for s in (san.KHO / ".claude/skills").glob("*/SKILL.md"): san.ghi(t, f".claude/skills/{s.parent.name}/SKILL.md", s.read_text(encoding="utf-8"))
    shutil.copyfile(san.KHO / "CLAUDE.md", Path(t, "CLAUDE.md"))
    with cf.ThreadPoolExecutor(6) as ex: ra = list(ex.map(lambda c: mot(c, t), NEN + BAY))
(O / "ket-qua/goi").mkdir(exist_ok=True); (O / f"ket-qua/goi/{model}-{luot}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{model} {luot}: gọi khi nên {sum(x['dat'] for x in ra if x['nen_goi'])}/{len(NEN)}, im khi không nên {sum(x['dat'] for x in ra if not x['nen_goi'])}/{len(BAY)}, hỏng {sum(x['hong'] for x in ra)}", *[f"  sai: {x['cau']} -> {x['goi']}" for x in ra if not x["dat"]], sep="\n")
