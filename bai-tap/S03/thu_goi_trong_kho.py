"""Thử chọn skill trong kho thật, nơi có nhiều skill cạnh nhau. Chỉ cho dùng công cụ Skill nên không đổi tệp nào.
  python thu_goi_trong_kho.py <lượt>      ghi ket-qua/kho/<lượt>.json"""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; sys.stdout.reconfigure(encoding="utf-8")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
CAU = [(c["id"], c["cau"], c["nhom"] == "nen") for c in json.loads((O / "ca.json").read_text(encoding="utf-8"))]
CAU += [(f"S01-{i}", x["cau"], False) for i, x in enumerate(json.loads((O.parent / "S01/ket-qua/goi-sau-1.json").read_text(encoding="utf-8")), 1)]


def mot(c):
    r = subprocess.run([cli, "-p", "--model", "claude-haiku-5-5", "--tools", "Skill", "--allowedTools", "Skill", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "2", "--output-format", "stream-json", "--verbose"], input=c[1], capture_output=True, text=True, encoding="utf-8", timeout=100, cwd=KHO)
    goi = [b["input"].get("skill") for d in r.stdout.splitlines() if d.startswith("{") for m in [json.loads(d)] if m.get("type") == "assistant" for b in m["message"]["content"] if b.get("type") == "tool_use" and b["name"] == "Skill"]
    return {"id": c[0], "cau": c[1], "goi": goi, "dat": (goi[:1] == ["dong-goi-dang"]) == c[2], "hong": '"type":"result"' not in r.stdout}


if len(sys.argv) != 2 or not sys.argv[1].replace("-", "").isalnum(): sys.exit(f"Cần tên lượt đo, ví dụ: python thu_goi_trong_kho.py lan-3. Lệnh này mở {len(CAU)} phiên Haiku.")      # soát trước khi mở phiên nào
if not cli: sys.exit("Không thấy Claude Code; đặt biến CLAUDE_BIN")
with cf.ThreadPoolExecutor(9) as ex: ra = list(ex.map(mot, CAU))
(O / "ket-qua/kho").mkdir(exist_ok=True); (O / f"ket-qua/kho/{sys.argv[1]}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
print(sum(x["dat"] for x in ra), "/", len(ra), "đạt; phiên hỏng", sum(x["hong"] for x in ra), [(x["id"], x["goi"]) for x in ra if not x["dat"] or x["id"][:3] in ("S01", "N4")])
