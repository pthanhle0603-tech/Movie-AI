"""Soát hồ sơ của các skill: có chủ, có phiên bản, có changelog, chưa quá ngày soát lại hay ngày ngừng dùng.
  python cong-cu/soat_skill.py                      soát mọi skill và SKILLS.md
  python cong-cu/soat_skill.py --ghi                viết lại SKILLS.md từ hồ sơ trong từng SKILL.md
  python cong-cu/soat_skill.py --so-voi origin/main   thêm: skill nào đổi tệp thì phải tăng phiên bản và ghi kết quả đánh giá
Mã thoát: 0 đạt, 1 có lỗi."""
import datetime, re, subprocess, sys
from pathlib import Path
GOC = Path(__file__).resolve().parents[1]; KHO = ".claude/skills"; NGOAI = {"cinematic-director"}     # skill của người khác, giữ nguyên bản
TRANG_THAI = {"dang-dung": "Đang dùng", "sap-ngung": "Sắp ngừng", "da-ngung": "Đã ngừng"}


def ho_so(chu):
    """Đọc khối metadata trong phần đầu SKILL.md."""
    dau = re.match(r"---\r?\n(.*?)\r?\n---", chu, re.S); khoi = re.search(r"^metadata:[ \t]*\r?\n((?:[ \t]+.*(?:\r?\n|$))+)", dau[1], re.M) if dau else None
    return {m[1]: m[2].strip().strip("\"'") for m in re.finditer(r"^[ \t]+([\w-]+):[ \t]*(.*?)[ \t]*$", khoi[1], re.M)} if khoi else {}


def so(v): return tuple(map(int, v.split("."))) if re.fullmatch(r"\d+\.\d+\.\d+", v or "") else None


def ngay(s):
    try: return datetime.date.fromisoformat(s or "")
    except ValueError: return None


def muc_dau(chu):
    """(phiên bản, ngày, nội dung) của mục mới nhất trong CHANGELOG.md."""
    m = re.search(r"^## (\S+) \((\d{4}-\d{2}-\d{2})\)[ \t]*\r?\n(.*?)(?=^## |\Z)", chu, re.M | re.S); return (m[1], m[2], m[3]) if m else (None, None, "")


def soat(ten, chu, log, hom_nay):
    h, loi = ho_so(chu), []; v, n, _ = muc_dau(log)
    if not h.get("owner"): loi.append("chưa có owner")
    if not so(h.get("version")): loi.append("version phải có dạng 1.2.3")
    if not h.get("version") or v != h.get("version"): loi.append(f"CHANGELOG mới nhất là {v}, SKILL.md ghi {h.get('version')}")
    if ngay(n) and ngay(n) > hom_nay: loi.append("ngày trong CHANGELOG ở tương lai")
    tt = h.get("status")
    if tt not in TRANG_THAI: loi.append(f"status phải là một trong {', '.join(TRANG_THAI)}")
    if tt == "dang-dung":
        if not (d := ngay(h.get("review-by"))): loi.append("chưa có review-by (ngày phải soát lại)")
        elif d < hom_nay: loi.append(f"đã quá ngày soát lại {d}: đánh giá lại rồi dời ngày, hoặc cho ngừng")
    if tt in ("sap-ngung", "da-ngung"):
        if not (d := ngay(h.get("retire-on"))): loi.append("chưa có retire-on (ngày ngừng dùng)")
        elif tt == "sap-ngung" and d < hom_nay: loi.append(f"đã tới ngày ngừng {d}: chuyển sang da-ngung")
        if not h.get("replaced-by"): loi.append("chưa có replaced-by (dùng gì thay, hoặc ghi: khong-co)")
        if tt == "da-ngung" and not re.search(r"^disable-model-invocation:\s*true", chu, re.M): loi.append("đã ngừng thì phải có disable-model-invocation: true để agent không gọi nữa")
    return [f"{ten}: {x}" for x in loi]


def soat_doi(ten, cu, moi, log):
    """Skill có đổi tệp so với nhánh gốc. cu là SKILL.md cũ, None nếu skill mới."""
    a, b = so(ho_so(cu).get("version")) if cu else None, so(ho_so(moi).get("version")); loi = []
    if a and (not b or b <= a): loi.append(f"có đổi tệp mà chưa tăng phiên bản ({'.'.join(map(str, a))})")
    if a and b and b > a and not re.search(r"^[-*] Đánh giá: .*\]\([^)]+\)", muc_dau(log)[2], re.M): loi.append("mục changelog mới chưa có dòng \"- Đánh giá: ... [kết quả](đường dẫn)\"")
    return [f"{ten}: {x}" for x in loi]


def bang(ds):
    dong = ["# Các skill của xưởng", "", "`python cong-cu/soat_skill.py --ghi` viết ra từ hồ sơ trong từng SKILL.md, không sửa tay. Cách đổi một skill: [QUAN-LY-SKILL.md](QUAN-LY-SKILL.md).", "", "| Skill | Phiên bản | Người phụ trách | Trạng thái | Soát lại trước | Ngừng dùng |", "|---|---|---|---|---|---|"]
    for t, h in ds: dong.append(f"| [{t}]({KHO}/{t}/SKILL.md) ([changelog]({KHO}/{t}/CHANGELOG.md)) | {h.get('version')} | {h.get('owner')} | {TRANG_THAI.get(h.get('status'), '?')} | {h.get('review-by', '–')} | {h.get('retire-on', 'chưa định')} |")
    return "\n".join(dong + ["", "`cinematic-director` là skill của người khác (wuwangzhang1216/DirectorSKILL, giấy phép MIT), dùng nguyên bản nên theo phiên bản của tác giả.", ""])


def git(*ts): r = subprocess.run(["git", *ts], cwd=GOC, capture_output=True, text=True, encoding="utf-8"); return r.stdout if r.returncode == 0 else None


def main():
    sys.stdout.reconfigure(encoding="utf-8"); ts = sys.argv[1:]; loi, ds = [], []; doc = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    thu_muc = [p for p in sorted((GOC / KHO).iterdir()) if p.is_dir() and p.name not in NGOAI]
    for p in thu_muc: chu, log = doc(p / "SKILL.md"), doc(p / "CHANGELOG.md"); loi += soat(p.name, chu, log, datetime.date.today()); ds.append((p.name, ho_so(chu)))
    f = GOC / "SKILLS.md"
    if "--ghi" in ts: f.write_text(bang(ds), encoding="utf-8", newline="\n")
    elif doc(f) != bang(ds): loi.append("SKILLS.md không khớp hồ sơ, chạy lại với --ghi")
    if "--so-voi" in ts:
        goc = (ts + [""])[ts.index("--so-voi") + 1]; ra = git("diff", "--name-only", f"{goc}...HEAD", "--", KHO) if goc else None
        if ra is None: loi.append(f"không so được với {goc or '(thiếu tên nhánh)'}")
        for t in sorted({d.split("/")[2] for d in (ra or "").splitlines()} - NGOAI):
            if (GOC / KHO / t).is_dir(): loi += soat_doi(t, git("show", f"{goc}:{KHO}/{t}/SKILL.md"), doc(GOC / KHO / t / "SKILL.md"), doc(GOC / KHO / t / "CHANGELOG.md")); print("có đổi:", t)
            else: loi.append(f"{t}: bị xóa hẳn. Chuyển sang da-ngung trước, giữ ít nhất một lần phát hành")
    print(*(loi or [f"Đạt: {len(ds)} skill có đủ hồ sơ"]), sep="\n"); return int(bool(loi))


if __name__ == "__main__": sys.exit(main())
