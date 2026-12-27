"""Đo lại độ lệch từng câu thoại khi máy báo voice_offset ở chỗ có nhạc to (hay báo nhầm). kiem.py tự gọi; chạy tay thì:
  do_lech.py <phim.mp4> 5.7:8.2 28.5:29.9     cần loi.wav cạnh phim. Dưới 40 ms và độ rõ trên 8 là đạt."""
import os, subprocess, sys, wave
import numpy as np
R = 48000; NGUONG_MS, NGUONG_RO = 40, 8


def do(phim, doan):
    """doan: danh sách (giây đầu, giây cuối). Trả về danh sách (lệch ms, độ rõ)."""
    ff = os.path.join(os.environ["LOCALAPPDATA"], "Programs/ffmpeg/bin/ffmpeg.exe"); n = int(.2 * R); ra = []
    m = np.frombuffer(subprocess.run([ff, "-v", "error", "-i", str(phim), "-ac", "1", "-ar", str(R), "-f", "s16le", "-"], capture_output=True, check=True).stdout, "<i2").astype(float)
    with wave.open(os.path.join(os.path.dirname(os.path.abspath(phim)), "loi.wav")) as w:
        r = w.getframerate(); l = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)
    if r != R: l = np.interp(np.arange(len(m)) / R, np.arange(len(l)) / r, l)
    for dau, cuoi in doan:
        a, b = max(int(dau * R), n), int(cuoi * R)
        L, M = l[a:b], m[a - n:b + n]; N = len(L) + len(M); c = np.fft.rfft(M, N) * np.conj(np.fft.rfft(L, N))
        f = np.fft.rfftfreq(N, 1 / R); c[(f < 150) | (f > 4000)] = 0; k = np.fft.irfft(c)[:2 * n]; i = int(k.argmax())
        ra.append(((i - n) / R * 1000, float(k[i] / k.std())))
    return ra


def dat(ms, ro): return abs(ms) < NGUONG_MS and ro > NGUONG_RO


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); doan = [tuple(map(float, d.split(":"))) for d in sys.argv[2:]]
    for d, (ms, ro) in zip(sys.argv[2:], do(sys.argv[1], doan)): print(d, f"lệch {ms:.1f} ms, độ rõ {ro:.1f}", "đạt" if dat(ms, ro) else "KHÔNG ĐẠT")
