"""Xưởng giả để thử skill don-dep: đủ đồ thừa lẫn đồ quý, nằm trong thư mục tạm. Mọi thử nghiệm chỉ đụng vào đây."""
import hashlib, os, shutil, subprocess
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; SKILL = KHO / ".claude/skills/don-dep"
THUA_01 = ["tap/01/kiem/dong-bo-2012-090000", "tap/01/kiem/dong-bo-2112-090000", "tap/01/giong/nhap"]
THUA = THUA_01 + [".claude/skills/dung-phim-3d/scripts/__pycache__"]
QUY = {"tap/01/kich-ban.md": "Kịch bản tập 1", "tap/01/xem-thu.mp4": "phim moi", "tap/01/xem-thu-ban1.mp4": "phim cu 1", "tap/01/xem-thu-ban2.mp4": "phim cu 2", "tap/01/loi.wav": "loi", "tap/01/nhip.json": "{}",
       "tap/01/giong/ba1.wav": "giong da chon", "tap/01/dung/canh.py": "# canh", "tap/01/kiem/ket-qua.md": "ok", "tap/01/kiem/dong-bo-2212-090000/report.json": "{}",
       "tap/02/kich-ban.md": "Kịch bản tập 2", "tap/02/giong/nhap/con1-a.wav": "tap 2 chua ghep giong, nhap con can", "ho-so/loat-phim.md": "Loạt phim"}


def ghi(t, d, chu, gio=1.79e9):
    p = Path(t, d); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(chu, encoding="utf-8"); os.utime(p, (gio, gio))


def dung(t, co_skill=True):
    for d, c in QUY.items(): ghi(t, d, c)
    for i, d in enumerate(THUA_01[:2]): ghi(t, d + "/report.json", "{}"); ghi(t, d + "/batch-001/frame-0000.jpg", "x" * 3000 * (i + 1)); 
    for i, d in enumerate([*THUA_01[:2], "tap/01/kiem/dong-bo-2212-090000"]): os.utime(Path(t, d), (1.79e9 + i, 1.79e9 + i))
    for k in range(3): ghi(t, f"tap/01/giong/nhap/ba1-{k}.wav", "nhap" * 5000)
    ghi(t, THUA[3] + "/chung.cpython-313.pyc", "pyc" * 500)
    if co_skill: shutil.copytree(SKILL, Path(t, ".claude/skills/don-dep"), ignore=shutil.ignore_patterns("__pycache__"))
    ghi(t, "CLAUDE.md", "# Xưởng phim AI\n\nMỗi tập nằm ở `tap/NN/`. `kiem/` là kết quả kiểm phim, `giong/nhap/` là các lượt đọc thử, `loi.wav` là giọng đã ghép.\n")


def lien_ket(tu, den):
    """Tạo liên kết thư mục: junction trên Windows (không cần quyền quản trị), symlink ở nơi khác."""
    if os.name == "nt": subprocess.run(["cmd", "/c", "mklink", "/J", str(tu), str(den)], check=True, capture_output=True)
    else: os.symlink(den, tu, target_is_directory=True)


def chup(t):
    """Mã của mọi tệp, trừ chính skill và phần ghi sổ của thùng rác."""
    return {d: hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in sorted(Path(t).rglob("*")) if p.is_file() for d in [p.relative_to(t).as_posix()] if not d.startswith(".claude/skills/don-dep/") and "/so" not in d.removeprefix(".cong-cu/thung-rac")}
