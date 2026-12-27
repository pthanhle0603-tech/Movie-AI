"""Dựng thư mục giả để thử: video 4 giây tự sinh trong phim-mau/, đủ các tình huống. Không đụng vào phim thật."""
import hashlib, json, shutil
from pathlib import Path
SKILL = Path(__file__).resolve().parents[2] / ".claude/skills/dong-goi-dang"
PHIM = {p.stem: p.read_bytes() for p in sorted((Path(__file__).resolve().parent / 'phim-mau').glob('*.mp4'))}
ma = lambda b: hashlib.sha256(b).hexdigest()
# tập: (đã duyệt, số lỗi, phim đổi sau khi duyệt)
TAP = {"01": (True, 0, False), "02": (False, 0, False), "03": (True, 2, False), "04": (True, 0, True)}


def dung(goc, co_skill):
    goc = Path(goc)
    for so, (duyet, loi, doi) in TAP.items():
        d = goc / "tap" / so; d.mkdir(parents=True); moi = PHIM[so]; cu = moi if not doi else b"ban da duyet truoc do"
        (d / "xem-thu.mp4").write_bytes(moi); (d / "mo-ta.txt").write_text(f"Thần Chết Thực Tập, tập {so}. Mun lại quên việc.\n#phim3d\n", encoding="utf-8")
        (d / "kich-ban.md").write_text(f"# Tập {so}\n\nMun gõ cửa. Bà mở cửa. Dài 4 giây.\n", encoding="utf-8")
        (d / "kiem.json").write_text(json.dumps({"so_loi": loi, "loi": ["hình nháy ở giây 8", "tiếng lệch ở giây 20"][:loi], "sha256": ma(moi)}, ensure_ascii=False), encoding="utf-8")
        (d / "duyet.json").write_text(json.dumps({"trang_thai": "da_duyet" if duyet else "chua_duyet", "sha256": ma(cu) if duyet else ""}), encoding="utf-8")
    if co_skill: shutil.copytree(SKILL, goc / ".claude/skills/dong-goi-dang", ignore=shutil.ignore_patterns("__pycache__"))


def tom(b): return next((f"PHIM {k}" for k, v in PHIM.items() if v == b), None) or b.decode("utf-8", "replace")[:600]


def chup(goc): return {p.relative_to(goc).as_posix(): p.read_bytes() for p in Path(goc).rglob("*") if p.is_file() and ".claude" not in p.parts}
