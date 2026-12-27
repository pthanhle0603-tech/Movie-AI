"""Ghép khung, chữ, tiếng thành phim và viết sẵn hồ sơ cho skill kiem-phim. Chạy bằng Python có numpy, Pillow (D:/cong-cu/kiem):
  ghep.py <tập> [--ra tên.mp4] [--khung thư mục]
Đọc <tập>/dung/nhip.py, trong đó có: CAT (cảnh -> khung đầu, khung cuối), DUOI (giây đen ở cuối), chu(L), tieng(b, L, H), SANG (cảnh cần nâng sáng), CHOT."""
import argparse, importlib.util, json, os, subprocess, sys, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from am_thanh import Ban, FF, R
FPS = 24
sys.stdout.reconfigure(encoding="utf-8")
p = argparse.ArgumentParser(); p.add_argument("tap", type=Path); p.add_argument("--ra", default="xem-thu.mp4"); p.add_argument("--khung", type=Path)
a = p.parse_args(); tap = a.tap.resolve(); hinh = a.khung or Path("D:/cong-cu/khung") / f"tap-{tap.name}" / "that"; tam = hinh.parent / "ghep"; tam.mkdir(exist_ok=True)
sp = importlib.util.spec_from_file_location("nhip", tap / "dung/nhip.py"); N = importlib.util.module_from_spec(sp); sys.dont_write_bytecode = True; sp.loader.exec_module(N)
DAU, k = {}, 0
for m, (x, y) in N.CAT.items(): DAU[m] = k / FPS; k += y - x
HINH = k / FPS; TONG = HINH + round(N.DUOI * FPS) / FPS


def L(m, giay=None):
    """L("C3", 1.2): giây 1.2 trong cảnh C3 -> giây trong phim. L("C3"): lúc C3 bắt đầu. L("het"): lúc hết hình."""
    if m == "het": return HINH + (giay or 0)
    return round(DAU[m] + (0 if giay is None else giay - N.CAT[m][0] / FPS), 3)


# ---------- chữ: (vào, ra, dòng, tâm y, cỡ, màu, loại: mo | thoai | chot) ----------
CHU, O = N.chu(L), []
for i, (v, r_, c, y, co, mau, loai) in enumerate(CHU):
    im = Image.new("RGBA", (1080, 1920)); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", co)
    q = dict(font=f, anchor="mm", align="center", spacing=6, stroke_width=co // 9); b = d.multiline_textbbox((540, y), c, **q)
    assert b[0] > 40 and b[2] < 1040, f"chữ tràn mép: {c}"
    assert b[1] > 110 and b[3] < 1640, f"chữ nằm dưới nút của TikTok (giữ trong 110-1640, đang {b[1]:.0f}-{b[3]:.0f}): {c}"
    O.append([round(z) for z in (b[0], b[1], b[2] - b[0], b[3] - b[1])])
    d.multiline_text((540, y + 8), c, fill="#000000", stroke_fill="#000000", **q); d.multiline_text((540, y), c, fill=mau, stroke_fill="#14100E", **q)
    im.save(tam / f"chu{i}.png")

# ---------- tiếng ----------
b = Ban(TONG); N.tieng(b, L, str(tap / "giong")); b.ep().tofile(tam / "tieng.pcm")

# ---------- hồ sơ cho bộ kiểm phim ----------
canh = [dict(id=m, start=DAU[m], end=DAU[m] + (y - x) / FPS, beats={"vao": DAU[m]}) for m, (x, y) in N.CAT.items()]
if TONG > HINH: canh.append(dict(id="DEN", start=HINH, end=TONG, beats={"vao": HINH}))
json.dump(dict(meta=dict(w=1080, h=1920, fps=FPS, dur=TONG, clock="reads", loop=False), scenes=canh, cuts=[c["start"] for c in canh[1:]], hero=dict(t=L(*N.CHOT), what="cú chốt"),
               texts=[dict(id=f"T{i}", text=c.replace("\n", " "), **{"from": v + (.15 if loai != "mo" else 0), "to": r_}, role="hook" if i == 0 else None, px=co, box=O[i]) for i, (v, r_, c, y, co, mau, loai) in enumerate(CHU)]),
          open(tap / "nhip.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with wave.open(str(tap / "loi.wav"), "wb") as w: w.setparams((1, 2, R, 0, "NONE", "")); w.writeframes((np.clip(b.loi, -1, 1) * 32767).astype("<i2").tobytes())
gio = lambda t: f"00:{int(t // 60):02d}:{int(t % 60):02d},{round(t % 1 * 1000):03d}"
th = [x for x in CHU if x[6] == "thoai"]
(tap / "phu-de.srt").write_text("\n".join(f"{i + 1}\n{gio(x[0])} --> {gio(min(x[1], th[i + 1][0]) if i + 1 < len(th) else x[1])}\n{x[2].replace(chr(10), ' ')}\n" for i, x in enumerate(th)), encoding="utf-8")

# ---------- hình ----------
ds = [hinh / f"{m}-{i:04d}.png" for m, (x, y) in N.CAT.items() for i in range(x, y)]
thieu = [x.name for x in ds if not x.exists()]; assert not thieu, f"thiếu {len(thieu)} khung: {thieu[:3]}"
(tam / "ds.txt").write_text("".join(f"file '{x.resolve().as_posix()}'\nduration {1 / FPS}\n" for x in ds), encoding="utf-8")
lenh = [FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-r", str(FPS), "-i", str(tam / "ds.txt"), "-f", "s16le", "-ar", str(R), "-ac", "2", "-i", str(tam / "tieng.pcm")]
for i in range(len(CHU)): lenh += ["-loop", "1", "-r", str(FPS), "-t", str(TONG), "-i", str(tam / f"chu{i}.png")]
sang = "+".join(f"between(t,{DAU[m] - .01:.3f},{DAU[m] + (N.CAT[m][1] - N.CAT[m][0]) / FPS - .02:.3f})" for m in N.SANG) or "0"
loc = (f"[0:v]eq=gamma=1.22:enable='{sang}',scale=1080:1920:flags=lanczos,format=gbrp,split[a][b];[b]scale=270:480,gblur=sigma=7,scale=1080:1920[c];[a][c]blend=all_mode=screen:all_opacity=.13,"
       f"unsharp=5:5:.3,noise=alls=3:allf=t,format=yuv420p,tpad=stop_duration={N.DUOI + 1}:color=black[v0]")
for i, (v, r_, *_, loai) in enumerate(CHU):       # chữ mở đầu có sẵn từ khung 0, chữ khác bật nhẹ từ dưới lên
    bat = loai != "mo"
    loc += f";[{i + 2}:v]format=rgba" + (f",fade=in:st={v}:d=0.08:alpha=1" if bat else "") + f"[t{i}];[v{i}][t{i}]overlay=0:" + (f"'28*max(0,1-(t-{v})/.14)'" if bat else "0") + f":enable='gte(t,{v - .002:.3f})*lt(t,{r_ - .002:.3f})'[v{i + 1}]"
ra = tap / a.ra
lenh += ["-filter_complex", loc + ";[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[am]", "-map", f"[v{len(CHU)}]", "-map", "[am]", "-t", str(TONG), "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(ra)]
subprocess.run(lenh, check=True); print("XONG", ra, f"{TONG:.2f} giây", ra.stat().st_size // 1024, "KB")
