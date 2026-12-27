"""Các cảnh của tập NN. Quay bằng .claude/skills/dung-phim-3d/scripts/quay.py."""
import os, sys
TAP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TAP, "..", "..", ".claude/skills/dung-phim-3d/scripts"))
from phim import *


class Tap(Phim):
    GIAY = os.path.join(TAP, "dung/giay.png")
    DAI = dict(C0=1.5, C1=2)

    def dung_them(s):
        """Vật chỉ dùng trong tập này. Ví dụ: s.meo = ...; s.them = [s.meo]"""

    def C0(s, t):
        """Khung mở: thấy mặt nhân vật ngay khung 0."""
        s.den("trang", (-1.6, -4.2, 2.6), (0, -2.2, .5), 300)
        s.den("vien", (1.7, -3.1, 1.6), (0, -2.2, .5), 170)
        s.den("mat", (.5, -.6, 1.0), (0, -2.2, .5), 20)
        hien(s.nha.trang, True)
        s.mun.dat((0, -2.2, 0), pi, mat=(1.3, 1.3 * nhay(t, .8)), mu=True)
        hien(s.mun.g), hien(s.mun.mu, True)
        s.quay(tron((-.10, -.62, .20), (-.07, -.86, .24), ss(0, 1.5, t)), (.02, -2.2, .66), 54, (0, -2.05, .45), 6)

    def C1(s, t):
        """Trong bếp, bà Sáu nhìn ra người xem."""
        s.trong()
        s.den("mat", (.3, .9, 1.5), (0, 2.4, 1.0), 16)
        hien(s.nha.ban, False), hien(s.nha.ghe, False)
        s.ba.dat((0, 2.5, 0), 0, noi_=max(0, .5 + .5 * sin(t * 21)), mat=nhay(t, .6), dau=(0, .06 * sin(t * 3), 0))
        hien(s.ba.g)
        s.quay((0, .55, 1.05), (0, 2.5, .95), 42, (0, 2.3, 1.1), 4)


if __name__ == "__main__":
    chay(Tap)
