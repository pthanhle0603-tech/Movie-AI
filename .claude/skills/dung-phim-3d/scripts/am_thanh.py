"""Bàn tiếng dùng chung: tiếng động tự tổng hợp, kho mp3 của xưởng, trộn. Mọi tiếng đều tự làm nên không vướng bản quyền."""
import os, subprocess, numpy as np
XUONG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."))
FF = os.path.expandvars(r"%LOCALAPPDATA%\Programs\ffmpeg\bin\ffmpeg.exe")
R = 48000
rng = np.random.default_rng(6)


def doc(p):
    x = subprocess.run([FF, "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(R), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(x, "<f4").astype(float)


def hu(ten): return doc(f"{XUONG}/tieng/hieu-ung/{ten}.mp3")
def nhac(ten): return doc(f"{XUONG}/tieng/nhac/{ten}.mp3")


# go: gõ cửa trầm; not_: hộp nhạc (số nốt MIDI); ken_ket: bản lề; chuong: chuông đồng hồ; tut: trượt ngã; tac: tích tắc
def go(manh=1):
    t = np.arange(int(.9 * R)) / R
    x = sum(a * np.sin(2 * np.pi * f * t + 3 * np.exp(-t * 60)) * np.exp(-t * d) for f, a, d in ((82, 1, 13), (168, .6, 22), (395, .28, 45)))
    x += np.convolve(rng.normal(size=len(t)), np.ones(12) / 12, "same") * np.exp(-t * 130) * 1.2
    v = x.copy()
    for tre, g in ((.061, .28), (.113, .2), (.19, .13), (.29, .07)): n = int(tre * R); v[n:] += g * x[:-n]
    return v / abs(v).max() * .8 * manh
def not_(m, dai=1.6):
    t = np.arange(int(dai * R)) / R; f = 440 * 2 ** ((m - 69) / 12)
    return (np.sin(2 * np.pi * f * t) * np.exp(-3.2 * t) + .35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-8 * t) + .12 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-20 * t)) * .3
def ken_ket(dai=.75):
    t = np.arange(int(dai * R)) / R; f = 95 + 70 * np.sin(2 * np.pi * 1.1 * t) + 14 * np.sin(2 * np.pi * 13 * t)
    p = np.cumsum(f) / R; x = 0
    for k, a in ((3, .5), (5, .9), (7, 1), (9, .6), (12, .35)): x = x + a * np.sin(2 * np.pi * k * p)
    x = x * (.35 + .65 * (np.sin(2 * np.pi * 2 * p) > .2)); x = np.convolve(x, np.ones(9) / 9, "same")
    return x / abs(x).max() * .5 * np.sin(np.pi * t / dai) ** .5

def chuong(m=57, dai=2.4):
    t = np.arange(int(dai * R)) / R; f = 440 * 2 ** ((m - 69) / 12)
    return sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * g) for h, a, g in ((1, .8, 1.5), (2.0, .5, 2.2), (2.74, .35, 3), (4.1, .2, 5), (.5, .4, 1.2))) * .35
def tut(a=900, b=170, dai=.36):
    t = np.arange(int(dai * R)) / R; f = a * (b / a) ** (t / dai) * (1 + .02 * np.sin(2 * np.pi * 9 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / R) * .35 * np.sin(np.pi * np.minimum(1, t / dai * .96 + .04)) ** .4
def tac(cao):
    t = np.arange(int(.05 * R)) / R
    return (np.sin(2 * np.pi * cao * t) + .5 * rng.normal(size=len(t))) * np.exp(-t * 130) * .5


class Ban:
    """Bàn trộn. dat() đặt một tiếng vào giây `luc`; thoai() đặt lời và ghi riêng để bộ kiểm phim so."""
    def __init__(s, tong):
        s.tron, s.loi = np.zeros((round(tong * R), 2)), np.zeros(round(tong * R))

    def dat(s, x, luc, db=0, lech=0, dai=None, vao=.004, ra_=.03):
        x = np.array(x[:int(dai * R)] if dai else x); n, m = int(vao * R), int(ra_ * R)
        x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m)
        i = int(luc * R); x = x[:len(s.tron) - i] * 10 ** (db / 20)
        s.tron[i:i + len(x), 0] += x * min(1, 1 - lech); s.tron[i:i + len(x), 1] += x * min(1, 1 + lech)

    def thoai(s, tep, luc, db=0):
        v = doc(tep); s.dat(v, luc, db); i = int(luc * R); v = v[:len(s.loi) - i]; s.loi[i:i + len(v)] += v * .8

    def ep(s):
        x = np.tanh(s.tron * 1.1); n = int(.02 * R); x[-n:] *= np.linspace(1, 0, n)[:, None]
        return (x * .85 * 32767).astype("<i2")
