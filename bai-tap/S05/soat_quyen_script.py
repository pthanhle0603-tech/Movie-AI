"""So QUYEN-SCRIPT.md với mã của mọi script trong skill: python soat_quyen_script.py
Lỗi khi: script chưa có trong bảng, bảng có script không tồn tại, hoặc mã ghi, xóa, gọi chương trình, ra mạng mà bảng ghi "không"."""
import ast, re, subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent; GOC = O.parents[1]; K = ".claude/skills/"; COT = ["ghi", "xóa", "chương trình", "mạng"]
MUC = ("Thấp", "Vừa", "Cao", "Không", "Bên trong")
XOA = {"unlink", "rmtree", "remove", "rename", "rmdir", "move"}; GHI = {"write_text", "write_bytes", "mkdir", "makedirs", "copy", "copyfile", "copytree", "save"}; MANG = {"urllib", "requests", "socket", "http", "httpx", "aiohttp", "ftplib", "smtplib"}


def lam_gi(ma):
    ra = set()
    for n in ast.walk(ast.parse(ma)):
        if isinstance(n, (ast.Import, ast.ImportFrom)): ra |= {"mạng"} if {x.split(".")[0] for x in ([n.module or ""] if isinstance(n, ast.ImportFrom) else [a.name for a in n.names]) if x != "urllib.parse"} & MANG else set()
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and re.fullmatch(r"pip|HF_HOME", n.value): ra.add("mạng")
        if not isinstance(n, ast.Call): continue
        f = n.func; ten = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""); chu = getattr(getattr(f, "value", None), "id", "")
        if chu == "subprocess" or chu == "os" and ten in ("system", "popen", "startfile"): ra.add("chương trình")
        if ten in XOA and not (ten in ("remove", "move") and chu not in ("os", "shutil")) or chu == "os" and ten == "replace": ra.add("xóa")
        if ten in GHI and not (ten == "copy" and chu != "shutil"): ra.add("ghi")
        if ten == "open" or ten == "write" and chu == "sf":
            mo = [a.value for a in [*n.args, *(k.value for k in n.keywords)] if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            if ten == "write" or any(re.fullmatch(r"[rwax]b?\+?", m) and m[0] in "wax" for m in mo): ra.add("ghi")
        if ten == "render" and any(k.arg == "write_still" for k in n.keywords): ra.add("ghi")
    return ra


def bang(chu): return {m[0].strip("` "): [c.strip() for c in m[1:]] for d in chu.splitlines() if d.startswith("| `") for m in [d.strip("|").split("|")] if len(m) == 6}


def soat(chu, tep):
    """tep: {đường dẫn: mã nguồn}. Trả về danh sách lỗi."""
    b = bang(chu); loi = [f"chưa có trong bảng: {t}" for t in tep if t not in b] + [f"bảng thừa: {t}" for t in b if t not in tep]
    for t, ma in tep.items():
        if t not in b: continue
        if not b[t][0].startswith(MUC): loi.append(f"{t}: mức tự do không hợp lệ")
        lam = lam_gi(ma)
        if "xóa" in lam and "ghi" not in lam: lam |= {"ghi"} if b[t][1] == "không" and b[t][2] == "không" else set()
        loi += [f"{t}: mã có {c} mà bảng ghi không" for i, c in enumerate(COT, 1) if c in lam and b[t][i] == "không"]
    return loi


def main():
    sys.stdout.reconfigure(encoding="utf-8"); chu = (O / "QUYEN-SCRIPT.md").read_text(encoding="utf-8")
    ds = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", K], cwd=GOC, capture_output=True, text=True, encoding="utf-8").stdout.split("\n")
    tep = {d.removeprefix(K): (GOC / d).read_text(encoding="utf-8") for d in ds if re.search(r"\.(py|sh|js|ps1)$", d) and (GOC / d).is_file() and "cinematic-director/" not in d}
    loi = soat(chu, tep); print(*loi, sep="\n"); print(f"{len(tep)} script, {len(loi)} lỗi")
    # đối chứng: bộ soát phải bắt được bảng khai sai
    t = "kiem-phim/scripts/check_timeline.py"; thu = {"script mới chưa khai": (chu, {**tep, "a/b.py": ""}), "bảng thừa": (chu + "| `a/khong-co.py` | Thấp | không | không | không | không |\n", tep)}
    for ten, ma in {"lén ra mạng": "import urllib.request", "lén xóa": "import os\nos.remove('x')", "lén ghi": "open('x', 'w')", "lén gọi chương trình": "import subprocess\nsubprocess.run(['x'])"}.items(): thu[ten] = (chu, {**tep, t: ma})
    hong = [k for k, v in thu.items() if len(soat(*v)) <= len(loi)]; print(f"Đối chứng: bắt được {len(thu) - len(hong)}/{len(thu)} cách khai sai", *hong); return bool(loi or hong)


if __name__ == "__main__": sys.exit(main())
