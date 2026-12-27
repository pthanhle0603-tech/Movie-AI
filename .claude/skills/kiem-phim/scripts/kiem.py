"""Kiểm một bản dựng. Chạy bằng D:/cong-cu/kiem/Scripts/python.exe:
  kiem.py <phim.mp4> [--ban-truoc phim-cu.mp4 --cho-sua 12:15 ...]
Tìm sẵn nhip.json, loi.wav, phu-de.srt nằm cạnh phim (ghep.py tạo). Ghi vào thư mục kiem/ cạnh phim:
  hinh/ (nháy, đứng hình, chữ, độ to, chỗ lặp), dong-bo-<giờ>/ (tiếng, phụ đề, so bản cũ), soi/ (từng giây, cỡ lớn), ket-qua.md
Ghi thêm kiem.json cạnh phim: số lỗi máy bắt được và mã sha256 của đúng bản vừa kiểm. Skill dong-goi-dang đọc tệp này."""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path
from PIL import Image, ImageDraw
import do_lech

DAY = Path(__file__).resolve().parent
FF = os.path.expandvars(r"%LOCALAPPDATA%\Programs\ffmpeg\bin")
MT = {**os.environ, "PATH": FF + os.pathsep + os.environ["PATH"], "PYTHONUTF8": "1"}
sys.stdout.reconfigure(encoding="utf-8")


def chay(*l):
    return subprocess.Popen([str(x) for x in l], env=MT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")


def soi(phim, ra):
    """Mỗi giây hai khung, bốn khung một tấm, cao 1100: đủ lớn để thấy tay xuyên mặt, mép bị cắt."""
    ra.mkdir(parents=True, exist_ok=True)
    for f in ra.glob("*.jpg"): f.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(phim), "-vf", "fps=2,scale=-2:1100", "-q:v", "3", str(ra / "k%03d.jpg")], env=MT, check=True, shell=False, executable=os.path.join(FF, "ffmpeg.exe"))
    ds = sorted(ra.glob("k*.jpg"))
    for i in range(0, len(ds), 4):
        ks = [Image.open(x) for x in ds[i:i + 4]]; w, h = ks[0].size
        t = Image.new("RGB", (4 * w + 18, h + 26), "#222")
        for j, k in enumerate(ks):
            t.paste(k, (j * (w + 6), 26)); ImageDraw.Draw(t).text((j * (w + 6) + 4, 6), f"{(i + j) / 2:.1f} s", fill="white")
        t.save(ra / f"tam-{i // 8:02d}{'ab'[i // 4 % 2]}.jpg", quality=88)
    for f in ds: f.unlink()
    return len(ds)


def tach_loi(phim, ra, db, ma_thoat):
    """(lỗi thật, báo nhầm đã đo lại). Phần nào không chạy xong cũng tính là lỗi."""
    that, nham = [f"{t}: không chạy xong" for t, m in ma_thoat.items() if m not in (0, 1)], []
    if ma_thoat.get("Nhịp") == 1: that.append("Nhịp: có lỗi, xem ket-qua.md")
    if ma_thoat.get("Hình và độ to") == 1: that += [f"Hình và độ to: {c['check']}, {c['detail']}" for c in json.loads((ra / "hinh/report.json").read_text(encoding="utf-8"))["checks"] if c["level"] == "FAIL"]
    if ma_thoat.get("Đồng bộ") == 1:
        for x in json.loads((db / "report.json").read_text(encoding="utf-8"))["issues"]:
            if x["level"] != "FAIL": continue
            ten = f"Đồng bộ: {x['code']} ở giây {x.get('at')}"
            if x["code"] in ("voice_offset", "voice_drift") and x.get("at") is not None:
                ms, ro = do_lech.do(phim, [(x["at"], x["at"] + 1.4)])[0]; ten += f", đo lại lệch {ms:.1f} ms, độ rõ {ro:.1f}"
                if do_lech.dat(ms, ro): nham.append(ten); continue
            that.append(ten)
    if any(m == 1 for m in ma_thoat.values()) and not that and not nham: that.append("có phần báo lỗi mà không đọc được chi tiết")
    return that, nham


def main():
    p = argparse.ArgumentParser(); p.add_argument("phim", type=Path); p.add_argument("--ban-truoc", type=Path); p.add_argument("--cho-sua", action="append", default=[])
    a = p.parse_args(); phim = a.phim.resolve(); ra = phim.parent / "kiem"; ra.mkdir(exist_ok=True)
    nhip, loi, sub = (phim.parent / x for x in ("nhip.json", "loi.wav", "phu-de.srt"))
    n = json.loads(nhip.read_text(encoding="utf-8")) if nhip.exists() else None
    sha = lambda: hashlib.sha256(phim.read_bytes()).hexdigest()
    (phim.parent / "kiem.json").unlink(missing_ok=True); ma = sha()          # kiểm dở dang thì không để lại kết quả cũ
    db = ra / time.strftime("dong-bo-%d%m-%H%M%S")
    l1 = [sys.executable, DAY / "qa_video.py", phim, "--out", ra / "hinh"] + (["--beats", nhip] if n else []) + (["--loop"] if n and n["meta"].get("loop") else [])
    l2 = [sys.executable, DAY / "dong-bo/video_qa.py", "audit", phim, "--out", db, "--no-timeline"]
    if loi.exists(): l2 += ["--reference", loi]
    if sub.exists(): l2 += ["--captions", sub]
    if n: l2 += ["--size", f"{n['meta']['w']}x{n['meta']['h']}", "--fps", n["meta"]["fps"]]
    if a.ban_truoc: l2 += ["--baseline", a.ban_truoc.resolve()] + [x for c in a.cho_sua for x in ("--allow", c, "--allow-audio", c)]
    viec = [("Nhịp", chay(sys.executable, DAY / "check_timeline.py", nhip))] if n else []
    viec += [("Hình và độ to", chay(*l1)), ("Đồng bộ", chay(*l2))]
    k = soi(phim, ra / "soi"); ma_thoat = {}; dong = [f"# Kiểm {phim.name}, {time.strftime('%d/%m/%Y %H:%M')}", ""]
    for ten, v in viec:
        o = v.communicate()[0]; ma_thoat[ten] = v.returncode
        dong += [f"## {ten}: {'đạt' if v.returncode == 0 else 'có lỗi, phải xem' if v.returncode == 1 else 'KHÔNG CHẠY XONG'} (mã {v.returncode})", "", "```", o.strip()[-5000:], "```", ""]
        if ten == "Đồng bộ" and (db / "report.json").exists():
            b = json.loads((db / "report.json").read_text(encoding="utf-8"))
            dong += ["- " + json.dumps(x, ensure_ascii=False) for x in b["issues"]] + [""]
    that, nham = tach_loi(phim, ra, db, ma_thoat)
    dong += [f"## Tổng: {len(that)} lỗi máy bắt được", "", *[f"- LỖI {x}" for x in that], *[f"- báo nhầm, đã loại: {x}" for x in nham], ""]
    if sha() != ma: sys.exit("Phim bị đổi trong lúc kiểm, chạy lại.")
    (phim.parent / "kiem.json").write_text(json.dumps({"so_loi": len(that), "loi": that, "bao_nham_da_loai": nham, "sha256": ma, "luc": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False, indent=1), encoding="utf-8")
    dong += [f"## Soi mắt: {k} khung trong kiem/soi", "", "Máy không bắt được lỗi dựng 3D. Phải mở từng tấm."]
    (ra / "ket-qua.md").write_text("\n".join(dong), encoding="utf-8"); print("\n".join(dong))


main()
