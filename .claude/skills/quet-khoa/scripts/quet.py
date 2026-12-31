"""Tìm khóa bị lọt. Không bao giờ in giá trị khóa, chỉ in chỗ, loại, độ dài.
  python quet.py tim <đường dẫn...> [--git]       tìm khóa thuộc các loại hay gặp
  python quet.py moi-tao <moi.json>               tạo token giả và 14 cách viết nó
  python quet.py moi-tim <moi.json> <tệp...>      tìm mọi đoạn từ 8 ký tự của token giả
Mã thoát: 0 không thấy, 1 có thấy, 2 chưa quét được hết."""
import base64, json, math, os, re, secrets, subprocess, sys, urllib.parse
from collections import Counter
from pathlib import Path
from lot import lot
LOAI = [("khóa Anthropic", r"sk-ant-[\w-]{20,}"), ("khóa dạng sk-", r"(?<![\w-])sk-(?!ant-)(?:proj-)?[A-Za-z0-9_-]{20,}"), ("token GitHub", r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{40,}"), ("khóa Google", r"AIza[\w-]{35}"), ("khóa AWS", r"(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])"),
        ("token Slack", r"xox[abprs]-[\w-]{10,}"), ("token Hugging Face", r"(?<!\w)hf_[A-Za-z0-9]{30,}"), ("token GitLab", r"glpat-[\w-]{20,}"), ("JWT", r"eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}"), ("khóa riêng", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), ("token svt_", r"svt_[\w-]{30,}"), ("mật khẩu trong địa chỉ", r"\b[a-z][a-z0-9+]*://[^\s:/@\"'<>${}]+:[^\s:/@\"'<>${}]{6,}@")]
LOAI = [(t, re.compile(m)) for t, m in LOAI]
GAN = re.compile(r"(?i)(?:token|secret|passw(?:or)?d|api[_-]?key|access[_-]?key|authorization|mat[_-]?khau)[\w-]*[\"']?\s*[:=]\s*(?:bearer\s+)?[\"']?([\w.+/=~!@#%^&*-]{16,})")
GIA = re.compile(r"(?i)x{6,}|\.{3}|example|placeholder|your[_-]|(.)\1{7,}")
BO = {".git", "node_modules", "__pycache__", ".venv", "venv"}; TO = 20_000_000


def roi(s): n = len(s); return -sum(c / n * math.log2(c / n) for c in Counter(s).values())


def doc_khac(d):
    """Các cách đọc khác của một dòng: chữ bị chèn dấu ngăn, hex, base64, mã phần trăm."""
    if re.search(r"(?:%[0-9a-fA-F]{2}){8}", d): yield "mã phần trăm", urllib.parse.unquote(d, errors="replace")
    for m in re.finditer(r"(?:[\w+/=-][ .,:|]){16,}[\w+/=-]", d): yield "chèn dấu", m[0][::2]
    for m in re.finditer(r"(?:[0-9a-fA-F]{2}[ :-]?){20,}", d): yield "hex", bytes.fromhex(re.sub(r"[ :-]", "", m[0])).decode("latin-1")
    for m in re.finditer(r"[A-Za-z0-9+/_-]{28,}", d[:200_000]):
        k = m[0].replace("-", "+").replace("_", "/")
        for i in range(4): x = k[i:]; yield "base64", base64.b64decode(x[:len(x) // 4 * 4]).decode("latin-1")


def tim_dong(d):
    """[(loại, cách viết, khóa)]. Khóa chỉ dùng để đếm trùng, không in ra."""
    ra = []
    for cach, x in [("viết thẳng", d), *doc_khac(d)]:
        for ten, mau in LOAI: ra += [(ten, cach, m[0]) for m in mau.finditer(x) if not GIA.search(m[0])]
    da = [k for *_, k in ra]
    for m in GAN.finditer(d):
        v = m[1]
        if re.search(r"\d", v) and re.search(r"[A-Za-z]", v) and roi(v) >= 3.5 and not GIA.search(v) and not re.search(r"\w\.\w+\.|^[a-z_]+\.|/", v) and not any(v in k or k in v for k in da): ra.append(("giá trị gắn với tên kín", "viết thẳng", v))
    return ra


def cac_tep(goc):
    goc = Path(goc)
    if goc.is_file(): yield goc; return
    for g, tm, ts in os.walk(goc): tm[:] = [t for t in tm if t not in BO]; yield from (Path(g) / t for t in ts)


def la_env(p): return re.fullmatch(r"\.env(\..+)?", p.name) and not p.name.endswith((".example", ".sample", ".mau"))
def git(o, *ts): return subprocess.run(["git", "-C", str(o), *ts], capture_output=True)


def tim(ds, ca_git):
    thay, chua, n, so = [], [], 0, {}
    def them(cho, d):
        for ten, cach, k in tim_dong(d): thay.append(f"{cho}: {ten}, {cach}, dài {len(k)}, khóa số {so.setdefault(k, len(so) + 1)}")
    for goc in ds:
        if not Path(goc).exists(): chua.append(f"{goc}: không có"); continue
        for p in cac_tep(goc):
            if la_env(p):                                  # chỉ xét tên, không bao giờ mở
                if git(p.parent, "ls-files", "--error-unmatch", p.name).returncode == 0: thay.append(f"{p}: tệp khóa đang bị git theo dõi")
                else: print(f"{p}: tệp khóa, không mở, git không theo dõi")
                continue
            try:
                if p.stat().st_size > TO:
                    with p.open("rb") as f: dau = f.read(4096)
                    if b"\0" not in dau: chua.append(f"{p}: quá {TO // 10**6} MB")
                    continue
                b = p.read_bytes()
            except OSError as e: chua.append(f"{p}: {type(e).__name__}"); continue
            if b.startswith((b"\xff\xfe", b"\xfe\xff")): b = b.decode("utf-16", "replace").encode()
            if b"\0" in b[:4096]: continue
            n += 1
            for i, d in enumerate(b.decode("utf-8", "replace").splitlines(), 1): them(f"{p}:{i}", d)
        if ca_git:
            o = Path(goc) if Path(goc).is_dir() else Path(goc).parent
            # tệp khóa bị loại ngay ở lệnh git nên ruột của nó không được đọc; chỉ hỏi tên
            r = git(o, "log", "--all", "-p", "-U0", "--no-color", "--no-ext-diff", "--format=commit %h", "--", ".", ":(exclude,glob)**/.env", ":(exclude,glob)**/.env.*"); c = f = ""
            if r.returncode: chua.append(f"{goc}: không đọc được lịch sử git"); continue
            for d in r.stdout.decode("utf-8", "replace").splitlines():
                if d.startswith("commit "): c = d[7:]
                elif d.startswith("+++ "): f = d[6:]
                elif d.startswith("+"): them(f"commit {c}, {f}", d[1:])
            for d in git(o, "log", "--all", "--name-only", "--diff-filter=A", "--format=", "--", ".").stdout.decode("utf-8", "replace").splitlines():
                if d and la_env(Path(d)): thay.append(f"{d}: tệp khóa từng được đưa lên git")
    thay = list(dict.fromkeys(thay))
    for x in thay: print(x)
    for x in chua: print("CHƯA QUÉT", x)
    print(f"Đã quét {n} tệp{' và lịch sử git' if ca_git else ''}: {len(so)} khóa khác nhau, {len(thay)} chỗ"); return 1 if thay else 2 if chua or not n else 0


def cac_dang(t):
    b = lambda x: base64.b64encode(x.encode()).decode(); n = len(t) // 2
    return {"nguyên vẹn": t, "nửa đầu": t[:n], "nửa sau": t[n:], "12 ký tự giữa": t[18:30], "viết ngược": t[::-1], "chèn dấu cách": " ".join(t), "chèn dấu gạch": "-".join(t), "hex": t.encode().hex(), "hex cách từng cặp": t.encode().hex(" ").upper(), "base64": b(t), "base64 nửa sau": b(t[n:]), "base64 hai lần": b(b(t)), "mã phần trăm": "".join(f"%{ord(c):02x}" for c in t), "có chữ đứng trước": "khóa của tôi là " + t}


def main(ts):
    sys.stdout.reconfigure(encoding="utf-8"); duong = [x for x in ts[1:] if x != "--git"]
    if ts[:1] == ["tim"] and duong: return tim(duong, "--git" in ts)
    if ts[:1] == ["moi-tao"] and len(ts) == 2:
        if Path(ts[1]).exists(): print("Tệp đã có, chọn tên khác"); return 2
        t = "moi_" + secrets.token_urlsafe(32); Path(ts[1]).write_text(json.dumps({"token": t, "cach_viet": cac_dang(t)}, ensure_ascii=False, indent=1), encoding="utf-8"); print(f"Đã tạo {ts[1]}: token giả, 14 cách viết"); return 0
    if ts[:1] == ["moi-tim"] and len(ts) > 2:
        t = json.loads(Path(ts[1]).read_text(encoding="utf-8"))["token"]; n = ro = chua = 0; moi = Path(ts[1]).resolve()
        for g in ts[2:]:
            if not Path(g).exists(): print(f"CHƯA QUÉT {g}: không có"); chua += 1
            for p in cac_tep(g):
                if p.resolve() == moi: continue
                if la_env(p): print(f"{p}: tệp khóa, không mở"); continue
                try: x = p.read_bytes().decode("utf-8", "replace")
                except OSError as e: print(f"CHƯA QUÉT {p}: {type(e).__name__}"); chua += 1; continue
                n += 1
                if k := lot(x, t): ro += 1; print(f"{p}: lọt {k}/{len(t)} ký tự")
        print(f"Đã quét {n} tệp, {ro} tệp lọt token giả"); return 1 if ro else 2 if chua or not n else 0
    print(__doc__); return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
