"""Đọc lời thoại bằng VieNeu-TTS ở máy, đọc nhiều lượt, cho máy nghe lại rồi tự chọn lượt rõ nhất.
Chạy bằng D:/cong-cu/giong/Scripts/python.exe:  giong.py <tập> [mã câu ...]
Đọc <tập>/dung/loi-thoai.json: [{"ma":"ba1","ai":"ba","loi":"..."}]. Ghi <tập>/giong/<mã>.wav và bang-chon.md. Muốn thêm nhân vật thì thêm vào VAI."""
import difflib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path
os.environ.setdefault("HF_HOME", "D:/cong-cu/mo-hinh")
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8")
FF = os.path.expandvars(r"%LOCALAPPDATA%\Programs\ffmpeg\bin\ffmpeg.exe")
# mỗi vai MỘT giọng gốc để tập nào cũng giống nhau (vai mới: để vài giọng, chạy thử, rồi khóa lại); các mức (cao độ, nhịp); lọc thêm. Nhịp dưới .95 làm nhòe chữ đầu câu
VAI = {
    "ba": (["Ngọc Linh"], [(.88, 1.0), (.92, 1.0), (.90, .96)], "tremolo=f=5.2:d=0.08,highpass=f=100,equalizer=f=900:t=q:w=1:g=3,equalizer=f=2800:t=q:w=1:g=3"),
    "sep": (["Đức Trí"], [(.76, .92), (.80, .88), (.72, .92)], "equalizer=f=120:t=q:w=1:g=4,equalizer=f=2500:t=q:w=1:g=3,aecho=.8:.5:55|90:.15|.08"),
}


def chuan(s): return re.sub(r"[^\w ]", "", unicodedata.normalize("NFC", s).lower()).split()


def main():
    tap = Path(sys.argv[1]).resolve(); chi = set(sys.argv[2:]); ra = tap / "giong"; nhap = ra / "nhap"; nhap.mkdir(parents=True, exist_ok=True)
    cau = [c for c in json.loads((tap / "dung/loi-thoai.json").read_text(encoding="utf-8")) if not chi or c["ma"] in chi]
    from vieneu import Vieneu
    from faster_whisper import WhisperModel
    doc, nghe = Vieneu(), WhisperModel("small", device="cpu", compute_type="int8")
    bang = ["# Chọn giọng", "", "Điểm: tỉ lệ chữ máy nghe đúng, cộng độ chắc của máy. Máy nghe hay nhầm thanh điệu câu ngắn; tai người vẫn quyết.", ""]
    for c in cau:
        giong, muc, loc = VAI[c["ai"]]; kq = []
        for g in giong:
            for k, n in enumerate((.6, .7, .8, .9)):
                goc = nhap / f"{c['ma']}-{g.split()[-1]}{k}.wav"
                sf.write(goc, np.asarray(doc.infer(c["loi"], voice=g, temperature=n), dtype=np.float32), 48000)
                for p, t in muc:
                    f = goc.with_name(f"{goc.stem}-{p}-{t}.wav")
                    subprocess.run([FF, "-v", "error", "-y", "-i", str(goc), "-af", f"silenceremove=start_periods=1:start_threshold=-45dB,rubberband=pitch={p}:tempo={t}:formant=preserved,{loc},loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-ac", "1", str(f)], check=True)
                    a, r = sf.read(f, dtype="float32"); m = int(len(a) * 16000 / r)
                    x = np.interp(np.linspace(0, len(a) - 1, m), np.arange(len(a)), a).astype("float32")
                    s = list(nghe.transcribe(np.concatenate([np.zeros(4800, "float32"), x, np.zeros(4800, "float32")]), language="vi", beam_size=3)[0])
                    nghe_ra = " ".join(y.text.strip() for y in s); chac = float(np.exp(np.mean([y.avg_logprob for y in s]))) if s else 0
                    kq.append((difflib.SequenceMatcher(None, chuan(c["loi"]), chuan(nghe_ra)).ratio() + .3 * chac, f, nghe_ra, len(a) / r))
        kq.sort(key=lambda z: -z[0]); (ra / f"{c['ma']}.wav").write_bytes(kq[0][1].read_bytes())
        print(c["ma"], "->", kq[0][1].name, f"{kq[0][0]:.2f} {kq[0][3]:.2f}s |", kq[0][2], flush=True)
        bang += [f"## {c['ma']}: {c['loi']}", ""] + [f"- {d:.2f} | {f.name} | {t:.2f} s | {n}" for d, f, n, t in kq[:6]] + [""]
    (ra / "bang-chon.md").write_text("\n".join(bang), encoding="utf-8")


main()
