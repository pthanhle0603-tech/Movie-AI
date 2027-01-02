"""Lấy commit từ git. Toàn là mã. Lời commit và tên tệp là dữ liệu của người khác, nên khóa bí mật và email bị che ngay tại đây, trước khi mô hình thấy."""
import re, subprocess, unicodedata
from pathlib import Path
GOC = Path(__file__).resolve().parents[2]
RIENG = ("bai-tap/W03/phat-hanh/", "bai-tap/W03/nhat-ky/", "bai-tap/W03/TINH-TRANG.md")      # thứ do chính trợ lý này ghi ra
BI_MAT = re.compile(r"sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|xox[abprs]-[\w-]{10,}|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]*|-----BEGIN[^-]*KEY-----(?:[\s\S]*?-----END[^-]*KEY-----|[\s\S]*)|(?i:(?<!\w)[\w-]*(?:password|passwd|mật khẩu|mat_khau|token|secret|api[_-]?key|access[_-]?key|private[_-]?key)(?:[_-]\w+)?[\x22\x27]?\s*[=:]\s*)\S+|sk_(?:live|test)_\w+|[\w.+-]+@[\w-]+\.[\w.-]+|(?i:[a-z]:[\\/]+users[\\/]+|/home/|/users/)[^\\/\s]+")
che = lambda s: BI_MAT.sub("(đã che)", s)

def che_het(o): return che(o) if isinstance(o, str) else [che_het(x) for x in o] if isinstance(o, list) else {k: v if k == "luc" else che_het(v) for k, v in o.items()} if isinstance(o, dict) else o


def git(*lenh, goc=GOC):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *lenh], cwd=goc, capture_output=True, timeout=60)
    if r.returncode: raise RuntimeError(f"git {lenh[0]}: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return r.stdout.decode("utf-8", "replace")


def khu(tep):
    """Tệp thuộc phần nào của kho."""
    p = tep.split("/")
    if p[0] == "bai-tap" and len(p) > 2: return p[1]
    if p[:2] == [".claude", "skills"] and len(p) > 3: return f"skill {p[2]}"
    if p[0] == "tap" and len(p) > 2: return f"tập {p[1]}"
    return "chung"


def duong(k): return f"bai-tap/{k}" if not k.startswith(("skill ", "tập ")) else f".claude/skills/{k[6:]}" if k.startswith("skill ") else f"tap/{k[4:]}"


def chia(tu, den, tran, goc=GOC):
    """Cắt một khoảng dài thành các khoảng liền nhau, mỗi khoảng không quá tran commit."""
    dem = lambda a, b: int(git("rev-list", "--count", "--no-merges", f"{a}..{b}" if a else b, goc=goc))
    if dem(tu, den) <= tran: return [(tu, den)]
    ds = git("rev-list", "--reverse", "--topo-order", "--no-merges", f"{tu}..{den}" if tu else den, goc=goc).split(); x = ds[tran - 1][:7]; return [(tu, x), *chia(x, den, tran, goc)]      # xếp cha trước con, nên tổ tiên của commit thứ tran không thể nhiều hơn tran


def thu_thap(tu, den, goc=GOC):
    """-> {"tu", "den", "gop": số commit gộp, "commit": [{"ma","ngay","tieu_de","than","khu","tep","so_tep"}], "moi": [khu chưa có ở tu]}. tu rỗng là lấy từ đầu."""
    for x in (tu, den):
        if x.startswith("-"): raise ValueError(f"tên commit không hợp lệ: {x}")
    den = git("rev-parse", "--verify", f"{den}^{{commit}}", goc=goc).strip(); tu = tu and git("rev-parse", "--verify", f"{tu}^{{commit}}", goc=goc).strip(); pham_vi = f"{tu}..{den}" if tu else den
    cm = []
    for khoi in git("log", "--reverse", "--no-merges", "--date=short", "--format=%H%x1f%ad%x1f%s%x1f%b%x1e", pham_vi, goc=goc).split("\x1e")[:-1]:
        ma, ngay, tieu, than = unicodedata.normalize("NFC", khoi.strip("\n")).split("\x1f"); tep = [t for t in git("show", "--format=", "--name-only", "-z", ma, goc=goc).split("\0") if t]
        if tep and all(t.startswith(RIENG) for t in tep): continue      # ghi chú không kể về việc đăng ghi chú
        than = "\n".join(d for d in than.splitlines() if d.strip() and not re.match(r"(?i)(co-authored-by|signed-off-by):", d))
        cm.append({"ma": ma[:7], "ngay": ngay, "tieu_de": che(tieu), "than": che(than)[:1500], "khu": sorted({khu(t) for t in tep}) or ["chung"], "tep": [che(t) for t in tep[:6]], "so_tep": len(tep)})
    gop = int(git("rev-list", "--count", "--merges", pham_vi, goc=goc)); ca = sorted({k for c in cm for k in c["khu"]})
    co = lambda k: k == "chung" or bool(tu and git("ls-tree", "--name-only", tu, "--", duong(k), goc=goc).strip())
    return {"tu": tu[:7] if tu else "", "den": den[:7], "gop": gop, "commit": cm, "moi": [k for k in ca if not co(k)]}
