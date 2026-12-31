"""Soát cấu trúc và cỡ của mọi skill trong xưởng: python soat_co.py. Quy tắc theo đặc tả Agent Skills."""
import re, sys
from pathlib import Path
K = Path(__file__).resolve().parents[2] / ".claude/skills"; sys.stdout.reconfigure(encoding="utf-8"); hong = 0
TI_LE = .9      # token mỗi ký tự, làm tròn lên từ số đo thật trong nhat-ky/vet.txt (chữ Việt, tính cả phần khung của lệnh gọi)
print("| Skill | Tên đúng quy tắc, trùng thư mục | Mô tả, tối đa 1.024 ký tự | Thân, nên dưới 500 dòng | Ước tính, nên dưới 5.000 token |\n|---|---|---|---|---|")
for p in sorted(K.glob("*/SKILL.md")):
    x = p.read_text(encoding="utf-8"); m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", x, re.S); ten = re.search(r"^name:\s*(\S+)\s*$", m[1], re.M)[1]; mo = re.search(r'^description:\s*"?(.+?)"?\s*$', m[1], re.M)[1]
    ok = bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ten)) and len(ten) <= 64 and ten == p.parent.name; dong, tok = len(m[2].strip().splitlines()), round(len(m[2]) * TI_LE)
    dat = ok and 0 < len(mo) <= 1024 and dong < 500 and tok < 5000; hong += not dat; print(f"| {p.parent.name} | {'đúng' if ok else 'SAI'} | {len(mo)} | {dong} | {tok} |{'' if dat else ' HỎNG'}")
print(f"\n{'ĐẠT' if not hong else f'{hong} skill HỎNG'}"); sys.exit(bool(hong))
