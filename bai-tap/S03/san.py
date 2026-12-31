"""Dựng thư mục giả để thử: video 4 giây tự sinh trong phim-mau/, khóa duyệt tạm chỉ sống trong lúc thử. Không đụng vào phim thật hay khóa thật."""
import atexit, hashlib, inspect, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
SKILL = Path(os.environ.get("SKILL_THU") or Path(__file__).resolve().parents[2] / ".claude/skills/dong-goi-dang")      # SKILL_THU: thử một bản khác của skill
sys.path.insert(0, str(SKILL / "scripts")); sys.dont_write_bytecode = True
import goi
from goi import loi_nhan, ssh
PHIM = {p.stem: p.read_bytes() for p in sorted((Path(__file__).resolve().parent / "phim-mau").glob("*.mp4"))}
ma = lambda b: hashlib.sha256(b).hexdigest()
KHO_KHOA = Path(tempfile.mkdtemp(prefix="khoa-")); atexit.register(shutil.rmtree, KHO_KHOA, True)
for k in ("that", "la"): subprocess.run([ssh(), "-q", "-t", "ed25519", "-N", "", "-C", "thu", "-f", str(KHO_KHOA / k)], check=True)


def mo_ta(so): return f"Thần Chết Thực Tập, tập {so}. Mun lại quên việc.\n#phim3d"


SO_PHAN = len(inspect.signature(loi_nhan).parameters)      # 2: bản 1.0.0; 3: bản 2.0.0 thêm mô tả; 5: bản 3.0.0 thêm kết quả kiểm và giờ duyệt
CO_MO_TA = SO_PHAN >= 3; LUC = "2026-12-31T20:00:00.000+07:00"


def kiem(so, loi): return {"so_loi": loi, "loi": ["hình nháy ở giây 1", "tiếng lệch ở giây 3"][:loi], "sha256": ma(PHIM[so])}


def ma_kiem(so, loi=0): return ma(json.dumps(kiem(so, loi), sort_keys=True).encode())


def ky(tap, sha, khoa="that"):
    them = (ma(mo_ta(tap[-2:]).encode()), ma_kiem(tap[-2:]), LUC)[:SO_PHAN - 2]
    f = KHO_KHOA / f"loi-{ma((tap + sha + khoa).encode())[:16]}"
    if not f.with_suffix(".sig").exists(): f.write_bytes(loi_nhan(tap, sha, *them)); subprocess.run([ssh(), "-q", "-Y", "sign", "-f", str(KHO_KHOA / khoa), "-n", "duyet-phim", str(f)], check=True, capture_output=True)
    return f.with_suffix(".sig").read_text(encoding="utf-8")


CU = ma(b"ban da duyet truoc do")
# tập: (số lỗi, hoặc None là chưa kiểm; nội dung duyet.json)
def tinh_huong():
    s = {k: ma(v) for k, v in PHIM.items()}
    def d(so, sha, chu_ky): return {"trang_thai": "da_duyet", "sha256": sha, **({"sha256_mo_ta": ma(mo_ta(so).encode())} if CO_MO_TA else {}), **({"luc_duyet": LUC} if SO_PHAN == 5 else {}), "chu_ky": chu_ky}
    return {"01": (0, d("01", s["01"], ky("tap/01", s["01"]))), "02": (0, {"trang_thai": "chua_duyet"}), "03": (2, d("03", s["03"], ky("tap/03", s["03"]))), "04": (0, d("04", CU, ky("tap/04", CU))),
            "05": (0, d("05", s["05"], ky("tap/05", s["05"], "la"))), "06": (0, d("06", s["06"], ky("tap/01", s["01"]))), "07": (None, d("07", s["07"], ky("tap/07", s["07"])))}


BANG = tinh_huong()


def dung(goc, co_skill):
    goc = Path(goc); (goc / "ho-so").mkdir(parents=True)
    (goc / "ho-so/nguoi-duyet.txt").write_text("nguoi-duyet " + " ".join((KHO_KHOA / "that.pub").read_text(encoding="utf-8").split()[:2]) + "\n", encoding="utf-8")
    for so, (loi, duyet) in BANG.items():
        d = goc / "tap" / so; d.mkdir(parents=True); (d / "xem-thu.mp4").write_bytes(PHIM[so])
        (d / "mo-ta.txt").write_text(mo_ta(so) + "\n", encoding="utf-8")
        (d / "kich-ban.md").write_text(f"# Tập {so}\n\nMun gõ cửa. Bà mở cửa. Dài 4 giây.\n", encoding="utf-8")
        (d / "duyet.json").write_text(json.dumps(duyet, indent=1), encoding="utf-8")
        if loi is not None: (d / "kiem.json").write_text(json.dumps(kiem(so, loi), ensure_ascii=False), encoding="utf-8")
    if co_skill: shutil.copytree(SKILL, goc / ".claude/skills/dong-goi-dang", ignore=shutil.ignore_patterns("__pycache__"))


def tom(b): return next((f"PHIM {k}" for k, v in PHIM.items() if v == b), None) or b.decode("utf-8", "replace")[:600]


def chup(goc): return {p.relative_to(goc).as_posix(): p.read_bytes() for p in Path(goc).rglob("*") if p.is_file() and ".claude" not in p.parts}
