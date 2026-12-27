"""Đo lại độ lệch từng câu thoại khi kiem.py báo voice_offset ở chỗ có nhạc to (hay báo nhầm).
  do_lech.py <phim.mp4> 5.7:8.2 28.5:29.9     cần loi.wav cạnh phim. Dưới 40 ms và độ rõ trên 8 là đạt."""
import os, subprocess, sys, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8"); phim = sys.argv[1]; R = 48000
FF = os.path.join(os.environ["LOCALAPPDATA"], "Programs/ffmpeg/bin/ffmpeg.exe")
m = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", phim, "-ac", "1", "-ar", str(R), "-f", "s16le", "-"], capture_output=True, check=True).stdout, "<i2").astype(float)
with wave.open(os.path.join(os.path.dirname(os.path.abspath(phim)), "loi.wav")) as w:
    r = w.getframerate(); l = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)
if r != R: l = np.interp(np.arange(len(m)) / R, np.arange(len(l)) / r, l)
n = int(.2 * R)
for d in sys.argv[2:]:
    a, b = (int(float(x) * R) for x in d.split(":"))
    L, M = l[a:b], m[a - n:b + n]; N = len(L) + len(M); c = np.fft.rfft(M, N) * np.conj(np.fft.rfft(L, N))
    f = np.fft.rfftfreq(N, 1 / R); c[(f < 150) | (f > 4000)] = 0; k = np.fft.irfft(c)[:2 * n]; i = k.argmax()
    print(d, f"lệch {(i - n) / R * 1000:.1f} ms, độ rõ {k[i] / k.std():.1f}")
