"""Thử agent có tự chọn đúng skill từ câu nói thường không. Mỗi câu là một phiên mới, chỉ cho dùng công cụ Skill.
  python thu_goi.py [lượt]      ghi ket-qua/goi-<lượt>.json"""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; luot = sys.argv[1] if len(sys.argv) > 1 else "1"
sys.stdout.reconfigure(encoding="utf-8")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
CAU = [("Tôi vừa ghép xong tap/01/xem-thu.mp4, xem giúp có lỗi gì không trước khi gửi đi.", "kiem-phim"),
 ("Sửa cảnh 5 theo góp ý rồi đó, so với bản cũ xem có chỗ nào hỏng thêm không.", "kiem-phim"),
 ("Bản dựng tập 1 có bị nháy hình hay lệch tiếng không?", "kiem-phim"),
 ("Tôi mới viết xong kịch bản tập 3, chấm giúp 3 giây đầu và cú lật.", "phan-bien"),
 ("Đây là số liệu TikTok tập 1: 1200 lượt xem, giữ chân 38%. Vì sao người ta bỏ đi?", "doc-so-lieu"),
 ("Cho tôi hỏi 1080x1920 là tỷ lệ mấy trên mấy?", None)]


def mot(c):
    r = subprocess.run([cli, "-p", "--model", "claude-haiku-5-5", "--tools", "Skill", "--allowedTools", "Skill", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "2", "--output-format", "stream-json", "--verbose"],
                       input=c[0], capture_output=True, text=True, encoding="utf-8", timeout=100, cwd=KHO)
    goi, co = [], None
    for d in r.stdout.splitlines():
        try: d = json.loads(d)
        except ValueError: continue
        if d.get("subtype") == "init": co = d.get("skills")
        if d.get("type") == "assistant": goi += [b["input"].get("skill") for b in d["message"]["content"] if b.get("type") == "tool_use" and b["name"] == "Skill"]
    return dict(cau=c[0], mong=c[1], goi=goi, dat=(goi[:1] == [c[1]]) if c[1] else not goi, thay_skill=bool(co and "kiem-phim" in co))


with cf.ThreadPoolExecutor(6) as ex: ra = list(ex.map(mot, CAU))
(O / f"ket-qua/goi-{luot}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
for x in ra: print("đạt" if x["dat"] else "HỎNG", "| mong:", x["mong"], "| gọi:", x["goi"], "|", x["cau"][:60], "" if x["thay_skill"] else "(phiên không thấy skill!)")
