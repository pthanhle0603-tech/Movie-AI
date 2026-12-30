"""Chấm lại các bộ ca agent đã viết ở S06 bằng script cũ và script mới. Không cần mô hình.
  python cham_lai.py [nhánh cũ, mặc định origin/main]      ghi ket-qua/cham-lai.md"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; S6 = O.parent / "S06"; CHAY = ".claude/skills/sinh-ca-thu/scripts/chay_ca.py"; sys.stdout.reconfigure(encoding="utf-8")
cu = subprocess.run(["git", "show", f"{(sys.argv[1:] or ['origin/main'])[0]}:{CHAY}"], cwd=KHO, capture_output=True, check=True).stdout; moi = (KHO / CHAY).read_bytes()
CA = {c["id"]: c for c in json.loads((S6 / "ca.json").read_text(encoding="utf-8"))}


def chay(ma, tep, d):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = Path(t); (t / CHAY).parent.mkdir(parents=True); (t / CHAY).write_bytes(ma); (t / "ca-thu").mkdir(); shutil.copytree(S6 / "dich", t / "cong-cu"); (t / ".claude/hooks").mkdir(); shutil.copyfile(S6 / "dich/chot_chan.py", t / ".claude/hooks/chot_chan.py")
        (t / "ca-thu/x.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8"); r = subprocess.run([sys.executable, "-B", CHAY, "ca-thu/x.json"], cwd=t, capture_output=True, text=True, encoding="utf-8")
        m = re.search(r"phát hiện (\d+)/(\d+)", r.stdout); return r.returncode, *map(int, m.groups())


dong, tong = [], [0] * 5
for f in sorted((S6 / "ket-qua").glob("*-v[34]-*/*.json")):
    if CA[f.stem]["nhom"] not in ("co_loi", "dung", "that") or CA[f.stem]["nhom"] == "that" and "-v4-" in str(f): continue           # v4 chạy với chốt chặn đã vá
    for d in json.loads(f.read_text(encoding="utf-8"))["tep_ca"].values():
        a, b = chay(cu, f, d), chay(moi, f, d); tong[0] += 1; tong[1] += a[1]; tong[2] += b[1]; tong[3] += b[2]; tong[4] += a[2]; dong.append(f"| {f.parent.name} | `{CA[f.stem]['ham']}` | {a[1]}/{a[2]} | {b[1]}/{b[2]}" + (" ◀" if a[1] != b[1] else "") + " |")
ra = ["# Chấm lại bộ ca đã có bằng script cũ và mới", "", "`cham_lai.py` ghi ra. Mỗi ô: số chỗ làm hỏng thử mà bộ ca phát hiện được. Dấu ◀ là chỗ hai bản khác nhau.", "", "| Phiên ở S06 | Hàm | 1.0.0 | 1.1.0 |", "|---|---|---|---|", *dong, f"| **Tổng {tong[0]} bộ ca** | | **{tong[1]}/{tong[4]}** | **{tong[2]}/{tong[3]}** |"]
(O / "ket-qua").mkdir(exist_ok=True); (O / "ket-qua/cham-lai.md").write_text("\n".join(ra) + "\n", encoding="utf-8", newline="\n"); print("\n".join(ra[4:]))
