"""Soát cấu trúc skill: tên, mô tả, độ dài, tệp được nhắc tới có thật. Chỉ cần Python 3."""
import re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); K = Path(__file__).resolve().parents[2] / ".claude/skills/kiem-phim"
s = (K / "SKILL.md").read_text(encoding="utf-8"); dau, than = re.match(r"---\n(.*?)\n---\n(.*)", s, re.S).groups()
m = dict(x.split(": ", 1) for x in dau.splitlines() if ": " in x); nhac = {x for x in re.findall(r"`((?:references|scripts)/[\w./-]+)`", than)} | {"scripts/kiem.py", "scripts/qa_video.py", "scripts/check_timeline.py"}
THU = {"tên chỉ có chữ thường, số, gạch nối, tối đa 64 ký tự": bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", m["name"])) and len(m["name"]) <= 64,
 "tên trùng tên thư mục": m["name"] == K.name, f"mô tả dưới 1024 ký tự ({len(m['description'])})": 0 < len(m["description"]) <= 1024, "mô tả nói dùng khi nào": "Dùng " in m["description"],
 f"phần thân dưới 500 dòng ({len(than.splitlines())})": len(than.splitlines()) < 500, f"tệp được nhắc tới có thật ({len(nhac)})": all((K / x).exists() for x in nhac)}
for t, d in THU.items(): print("đạt " if d else "HỎNG", t)
sys.exit(not all(THU.values()))
