"""Quay phim bằng Blender, chạy bằng Python thường.
  quay.py <tập> thu C3@1 C3@2.4 ...      khung thử 540x960, ghép thành <khung>/thu.jpg
  quay.py <tập> that [C3 C4 ...] [--cao 1920] [--may 2]     quay thật; không nêu cảnh thì quay mọi cảnh có mã đã đổi
Khung nằm ở D:/cong-cu/khung/<tập>/ (ngoài thư mục đồng bộ Drive). Đổi mã trong scripts/ dùng chung thì thêm --het để quay lại tất cả."""
import argparse, ast, hashlib, json, shutil, subprocess, sys, time
from pathlib import Path

BL, KHO = "D:/cong-cu/blender-5.2.6-windows-x64/blender.exe", Path("D:/cong-cu/khung")
sys.stdout.reconfigure(encoding="utf-8")


def doc(canh):
    """Tên cảnh -> dấu vân tay của mã cảnh đó, và số giây khai trong DAI."""
    ma = canh.read_text(encoding="utf-8")
    lop = next(n for n in ast.parse(ma).body if isinstance(n, ast.ClassDef))
    ham = {n.name: hashlib.md5(ast.get_source_segment(ma, n).encode()).hexdigest()[:12] for n in lop.body if isinstance(n, ast.FunctionDef)}
    dai = next(n for n in lop.body if isinstance(n, ast.Assign) and n.targets[0].id == "DAI").value
    return ham, {k.arg: ast.literal_eval(k.value) for k in dai.keywords}


def chay(canh, ra, cao, mau, viec):
    nk = ra.parent / f"nhat-ky-{viec[0].replace('@', '-')}.txt"         # ghi ra tệp: để trong ống dẫn thì ống đầy là Blender đứng hình
    v = subprocess.Popen([BL, "-b", "--factory-startup", "-P", str(canh), "--", str(ra), str(cao), str(mau), *viec], stdout=open(nk, "wb"), stderr=subprocess.STDOUT); v.nk = nk
    return v


def xem(vs):
    loi = False
    for v in vs:
        v.wait(); o = v.nk.read_text(encoding="utf-8", errors="replace")
        for d in o.splitlines():
            if d.startswith("XONG") or "Error" in d and "Shadow buffer" not in d or "canh.py" in d and "line" in d: print(d)
        loi |= "Traceback" in o or v.returncode != 0
    return loi


def ghep(ds, ra, cot=6, w=330):
    from PIL import Image, ImageDraw
    h = w * 16 // 9
    t = Image.new("RGB", (cot * (w + 6), -(-len(ds) // cot) * (h + 20)), "#888")
    for i, f in enumerate(ds):
        k = Image.open(f).convert("RGB").resize((w, h)); x, y = i % cot * (w + 6), i // cot * (h + 20)
        t.paste(k, (x, y + 18)); ImageDraw.Draw(t).text((x + 3, y + 4), f.stem, fill="white")
    t.save(ra, quality=88); print("XEM", ra)


p = argparse.ArgumentParser(); p.add_argument("tap", type=Path); p.add_argument("kieu", choices=("thu", "that")); p.add_argument("canh", nargs="*")
p.add_argument("--cao", type=int, default=1920); p.add_argument("--mau", type=int, default=24); p.add_argument("--may", type=int, default=2); p.add_argument("--het", action="store_true")
a = p.parse_args(); tap = a.tap.resolve(); canh = tap / "dung/canh.py"; goc = KHO / f"tap-{tap.name}"
if a.kieu == "thu":
    ra = goc / "thu"; shutil.rmtree(ra, ignore_errors=True); ra.mkdir(parents=True)
    n = min(a.may, len(a.canh)); loi = xem([chay(canh, ra, 960, 20, a.canh[i::n]) for i in range(n)])
    if not list(ra.glob("*.png")): sys.exit(f"KHÔNG RA KHUNG NÀO, đọc {goc}/nhat-ky-*.txt")
    ghep(sorted(ra.glob("*.png"), key=lambda f: (int(f.stem.split("-")[0][1:]), f.stem)), goc / "thu.jpg"); sys.exit(loi)
ra = goc / "that"; ra.mkdir(parents=True, exist_ok=True); so = goc / "da-quay.json"
cu = json.loads(so.read_text(encoding="utf-8")) if so.exists() else {}
ham, dai = doc(canh); dau = {c: f"{ham[c]}-{a.cao}-{a.mau}" for c in dai}
can = a.canh or [c for c in dai if a.het or cu.get(c) != dau[c] or len(list(ra.glob(f"{c}-*.png"))) < round(dai[c] * 24)]
for c in can:                                    # khung cũ của cảnh đã đổi mã thì bỏ; quay dở cùng mã thì quay tiếp
    if a.het or cu.get(c) not in (dau[c], "dở-" + dau[c]):
        for f in ra.glob(f"{c}-*.png"): f.unlink()
    cu[c] = "dở-" + dau[c]
so.write_text(json.dumps(cu, ensure_ascii=False), encoding="utf-8")
nhom = [[] for _ in range(a.may)]
con = {c: round(dai[c] * 24) - len(list(ra.glob(f"{c}-*.png"))) for c in can}      # chia đều theo số khung còn thiếu
for c in sorted(can, key=lambda c: -con[c]): min(nhom, key=lambda n: sum(con[x] for x in n)).append(c)
bd = time.time(); print("QUAY", [x for x in nhom if x], flush=True)
loi = xem([chay(canh, ra, a.cao, a.mau, n) for n in nhom if n])
def thieu(): return [c for c in can if len(list(ra.glob(f"{c}-*.png"))) < round(dai[c] * 24)]
for lan in range(2):                             # card 4 GB đôi khi sập khi hai máy cùng quay: quay nốt bằng một máy
    if not thieu(): break
    for f in sorted(ra.glob("*.png"), key=lambda f: -f.stat().st_mtime)[:4]:
        if not f.read_bytes().endswith(b"IEND\xaeB`\x82"): f.unlink()      # khung ghi dở
    print("QUAY NỐT", thieu(), flush=True); loi = xem([chay(canh, ra, a.cao, a.mau, thieu())])
loi = bool(loi or thieu())
for c in can:
    if len(list(ra.glob(f"{c}-*.png"))) >= round(dai[c] * 24): cu[c] = dau[c]
so.write_text(json.dumps(cu, ensure_ascii=False), encoding="utf-8")
print(f"HẾT {time.time() - bd:.0f} giây", "CÓ LỖI" if loi else ""); sys.exit(loi)
