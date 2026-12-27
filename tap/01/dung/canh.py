"""Các cảnh của tập 1. Quay bằng .claude/skills/dung-phim-3d/scripts/quay.py."""
import os, sys
TAP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TAP, "..", "..", ".claude/skills/dung-phim-3d/scripts"))
from phim import *


class Tap(Phim):
    GIAY = os.path.join(TAP, "dung/giay.png")
    DAI = dict(C0=1.125, C1=2.125, C2=3, C3=4, C4=2.75, C5=2.75, C6=3, C7=4, C8=4, C9=5, C10=3)

    def dung_them(s):
        """Hàng thần chết chờ ăn cháo."""
        mau = ("#3E7C8A", "#D9A441", "#6B8F4E", "#C46A8E", "#C8322B")
        s.nho = [Mun(k) for k in mau]
        s.to_nho = [to(f"to_nho{i}", m.than, False, .95) for i, m in enumerate(s.nho)]
        s.lon = [Truong() for _ in range(3)]
        for i, x in enumerate(s.lon):
            h = mu_len(f"lon_mu{i}", x.dung, mau[(i * 2 + 1) % 5])
            h.location, h.scale = (.02, .06, 2.96), (1.9,) * 3
        s.them = [m.g for m in s.nho] + [x.dung for x in s.lon] + [x.cui for x in s.lon]

    def C0(s, t):
        """Chính diện: thần chết bé xíu trước mặt trăng, dộng lưỡi hái xuống đất."""
        dong = ss(.18, .34, t)
        nen = nay(.34, t, .07, 24, 7)
        s.den("trang", (-1.6, -4.2, 2.6), (0, -2.2, .5), 300)
        s.den("vien", (1.7, -3.1, 1.6), (0, -2.2, .5), 170)
        s.den("mat", (.5, -.6, 1.0), (0, -2.2, .5), 20)
        hien(s.nha.trang, True)
        s.suong(t, -2.7)
        to_ = 1.25 + .25 * dong
        s.mun.dat((0, -2.2, 0), pi, tay=((-.27, -.10, .36 + .08 * (1 - dong)), (.15, -.12, .26)), mat=(to_, to_ * nhay(t, .80) * (.55 + .45 * dong)), dau=(-.10 - .10 * dong, 0, .05 * sin(t * 3)), dan=1 + nen)
        hien(s.mun.g), hien(s.mun.mu, False)
        z = .16 * (1 - dong)
        s.hai((.30, -2.12, z), (.36 + nen, -2.12, z + 1.1), 0, 1.05)
        hien(s.lh)
        s.quay(tron((-.10, -.62, .20), (-.07, -.86, .24), ss(0, 1.1, t)), (.02, -2.2, .66), 54, (0, -2.05, .45), 6, lac=nay(.34, t, .012, 50, 8))

    def C1(s, t):
        """Ngang: vung lưỡi hái gõ cửa, bị nó kéo ngã ngửa, cửa hé thì bật dậy."""
        s.ngoai(0)
        s.trong()
        s.den("trang", (-1.2, -4.0, 3.6), (0, -.8, .5), 430)
        s.den("mat", (2.2, -1.2, 1.5), (0, -1.0, .5), 48)
        he = ss(1.55, 2.1, t)
        s.nha.cua.rotation_euler = (0, 0, .55 * he)
        s.den("khe", (.45, .5, 1.2), (.1, -1.2, .2), 160 * he)
        vung = ss(.12, .40, t)
        phi = -.30 - .15 * ss(0, .14, t) + 1.07 * vung - 2.12 * ss(.52, .86, t) ** 1.5
        nga = ss(.60, .92, t)
        day = ss(1.62, 1.86, t)
        nam = nga * (1 - day)
        phi += 1.5 * day
        goc = -(.98 * nam + nay(.92, t, .16, 20, 6))
        vt = (0, -1.02 - .16 * nga, .02 + .02 * nam + .10 * sin(pi * day))
        g = 2.35 - .55 * nam
        L = 1.30
        chan = (-.20, vt[1] + .10 - .10 * nam, .10 + .02 * nam)
        dinh = (-.20, chan[1] + L * sin(phi), max(.04, chan[2] + L * cos(phi)))
        s.hai(chan, dinh, 2.9 if phi > -1.2 else 2.2, 1.12)
        hien(s.lh)
        tru = s.ve(V(chan).lerp(V(dinh), .24), vt, g)
        gio_ = (-.20, -.02, .42 + .03 * sin(t * 30)), (.20, -.02, .42 - .03 * sin(t * 30))
        tay = [tuple(V(a).lerp(V(b), nam)) for a, b in zip(((.15, -.14, .27), tuple(tru)), gio_)]
        dap = .07 * sin(t * 26) * nam
        mo_ = 1.1 + .55 * ss(.5, .75, t)
        s.mun.dat(vt, g, nga=goc, tay=tay, mat=(mo_, mo_ * nhay(t, 1.25, 1.42)), dau=(.35 * nam - .12, 0, .10 * sin(t * 12) * nam), chan=None if nam < .1 else ((-.07, -.10, -.08 + dap), (.07, -.10, -.08 - dap)), dan=1 + nay(1.86, t, .08, 22, 7))
        hien(s.mun.g), hien(s.mun.mu, False)
        s.quay(tron((2.75, -1.62, .72), (2.60, -1.58, .70), ss(0, 2, t)), (.0, -.97, .56), 41, (0, -1.0, .5), 5, lac=nay(.92, t, .012, 45, 7) + nay(.40, t, .006, 50, 9))

    def C2(s, t):
        mo_ = ss(.15, .85, t)
        s.nha.cua.rotation_euler = (0, 0, 1.62 * mo_)
        s.ngoai(10)
        s.trong()
        s.den("mat", (.35, -1.3, .75), (0, .4, 1.15), 11)
        s.den("nguoc", (-.3, 1.9, 2.0), (0, -.8, .2), 90 * mo_)
        s.suong(t, -1.55)
        toi = ss(.72, 1.25, t)                      # bà đứng sâu trong nhà, cửa mở xong mới bước ra: đứng gần là cửa quét xuyên người
        nhun = sin(pi * 3 * toi) if 0 < toi < 1 else 0
        xuong = ss(1.75, 2.15, t)
        quay_ = .34 * (ss(1.05, 1.3, t) - ss(1.4, 1.65, t)) - .30 * (ss(1.4, 1.65, t) - ss(1.75, 2.0, t))
        s.ba.dat((.02, 1.55 - 1.13 * toi, .035 * abs(nhun)), 0, cui=.10 + .12 * xuong, dau=(-.12 + .52 * xuong, .10 * xuong, quay_), tay=((-.33, .02, .80) if mo_ > .02 else (-.2, -.16, .52), (.20, -.17, .60)), mat=nhay(t, 1.35, 2.4) * (1 + .15 * xuong))
        hien(s.ba.g)
        s.mun.dat((.02, -.62, 0), pi, tay=((-.15, -.10, .28), (.17, -.12, .30)), dau=(-.32 * ss(.4, 1.2, t), 0, 0))
        hien(s.mun.g), hien(s.mun.mu, False)
        s.hai((-.22, -.60, .02), (-.27, -.56, 1.1), 2.2)
        hien(s.lh)
        s.quay((.42, -2.95, .52), (.04, .1, .86), 35, (0, 1.4 - 1.05 * toi, 1.1) if t > .45 else (0, -.5, .5), 5)

    def C3(s, t):
        s.nha.cua.rotation_euler = (0, 0, 1.62)
        s.ngoai(0)
        s.trong()
        s.den("trang", (-1.2, -4.0, 3.6), (0, -.6, .6), 330)
        s.den("mat", (2.0, -.9, 1.7), (0, -.6, .8), 36)
        s.den("nguoc", (-.1, 1.5, 1.6), (0, -.9, .4), 150)
        s.suong(t, -1.2)
        gio_, voi, nhac = ss(.05, .35, t), ss(1.95, 2.4, t), ss(2.5, 3.0, t)
        noi_ = max(0, .5 + .5 * sin(t * 21)) if .55 < t < s.NOI and not 1.25 < t < 1.5 else 0
        lac = nay(2.6, t, .30, 8, 1.6)
        doi = ss(.45, .65, t) * (1 - ss(1.75, 1.95, t))            # Mun nhảy tưng, giơ giấy đòi bà nhìn
        nhun = abs(sin((t - .45) * 9.5)) * doi
        vt = tron((.10, -1.12, -.02 + .11 * nhun), (.16, -.86, .34), nhac)
        g = 2.55 - 1.55 * nhac
        tg = .27 + .13 * doi + .04 * nhun
        s.mun.dat(vt, g, nghieng=lac + .05 * sin(t * 9.5) * doi, dan=(1 + .06 * nhac) * (1 + .05 * (nhun - .5) * doi),
                  tay=(tron((-.15, -.12, .26), (-.10, -.25, tg - .06), gio_), tron((.15, -.12, .26), (.10, -.25, tg - .06), gio_)) if nhac < .05 else ((-.21, -.05, .17 + .05 * sin(t * 15)), (.21, -.05, .17 - .05 * sin(t * 15))),
                  mat=(1 + .2 * doi + .35 * nhac, (1 + .2 * doi + .35 * nhac) * nhay(t, 1.35)), dau=(-.35 * (1 - nhac) - .10 * doi, 0, 0),
                  chan=None if nhac < .1 and doi < .1 else ((-.06, -.05 + .05 * sin(t * 15), -.05), (.06, -.05 - .05 * sin(t * 15), -.05)))
        hien(s.mun.g), hien(s.mun.mu, False)
        bv, bh = (0, -.42, .0), .45
        soi = ss(.35, .95, t) * (1 - ss(1.75, 2.1, t))             # bà cúi sát, đẩy gọng kính
        nam = s.ve(V(vt) + Matrix.Rotation(g, 3, "Z") @ V((lac * .6, .15, .625)), bv, bh)
        kinh = ss(.45, .75, t) * (1 - ss(1.3, 1.6, t))
        s.ba.dat(bv, bh, cui=.22 + .16 * soi - .10 * nhac + .06 * voi * (1 - nhac), dau=(.22 + .06 * soi - .14 * nhac, .08 * sin(t * 3), -.05 + .10 * sin(t * 2.2) * soi), noi_=noi_, mat=nhay(t, .3, 1.7) * (1 - .30 * soi),
                 tay=(tuple(V((-.2, -.18, .56)).lerp(nam, voi)), tuple(V((.19, -.18, .60)).lerp(V((.10, -.36, .80)), kinh))))
        hien(s.ba.g)
        gi = s.nha.giay
        hien(gi, True)
        p = V(vt) + Matrix.Rotation(g, 3, "Z") @ V((0, -.30, tg + .05))
        roi = ss(2.55, 3.5, t)
        gi.location = p if nhac <= 0 else tron(p, (.55, -1.25, .0), roi)
        gi.rotation_euler = (-.15 - 1.3 * roi, .5 * sin(roi * 9) + .13 * sin(t * 19) * doi, 1.15)
        s.hai((-.16, -1.50, -.05), (-.20, -1.46, 1.0), 1.2)
        hien(s.lh)
        gan = ss(.3, 1.7, t) * (1 - ss(2.3, 2.9, t))
        s.quay(tron((2.62, -1.72, .90), (2.22, -1.52, .90), gan), tron((.05, -.86, .70), (.05, -.93, .72), gan), 38, (.05, -.75, .8), 5)

    def C4(s, t):
        s._ban(t)
        s.den("mat", (-.2, .8, 1.5), (-.55, 2.4, .9), 12)
        s.den("khe", (-.4, .5, .35), (-.55, 2.4, .5), 8)
        s.gio(-4 + 4 * min(1, math.floor(t * 4 + .5) / 10))      # nhảy từng nấc, sắp điểm nửa đêm
        gap = ss(.4, 1.5, t) * (.86 + .14 * sin(t * 17))
        s.giay_do(gap)
        rung = ss(.6, 1.6, t)
        gi = s.nha.giay
        hien(gi)
        gi.scale = (.72,) * 3
        gi.location = (-.20 + .006 * rung * sin(t * 71), 1.90, .828 + .014 * rung * abs(sin(t * 31)))
        gi.rotation_euler = (-.38, .07 * rung * sin(t * 53), .10)
        s.den("do", (-.22, 1.55, 1.05), (-.35, 2.4, .95), 6 * gap)
        an = [ss(a, a + .22, t) - ss(a + .42, a + .66, t) for a in (.05, .80, 1.55, 2.25)]
        k = max(an)
        no_ = ss(.3, .9, t)
        to_ = 1 + .30 * no_
        tay_p = tron((.17, -.30, .19), (.125, -.25, .345), k)
        s.mun.dat((-.55, 2.42, .64), 0, tay=((-.17, -.26, .17), tay_p), chan=((-.07, -.17, -.13 + .025 * sin(t * 5)), (.07, -.17, -.13 - .025 * sin(t * 5))), mat=(to_, to_ * nhay(t, 1.5)),
                  dau=(.10 * k - .06 * no_, .05 * sin(t * 2.5) * no_, 0), nghieng=.03 * sin(t * 5) * no_)
        hien(s.mun.g), hien(s.mun.mu, False)
        th = s.nha.thia
        hien(th)
        th.location = V((-.55, 2.42, .64)) + V(tay_p) + V((-.05 - .045 * k, -.035, -.03 + .035 * k))
        th.rotation_euler = (.5, .9 + .4 * k, 0)
        s.ba.dat((.12, 2.98, 0), -.45, cui=.16, dau=(.18, .08 * sin(t * 1.6), -.15), tay=((-.10, -.24, .62), (.10, -.24, .62)), mat=nhay(t, 1.2, 3.0))
        hien(s.ba.g)
        s.quay(tron((-.33, .22, 1.14), (-.33, .42, 1.16), ss(0, 2.75, t)), (-.33, 2.4, 1.13), 45, (-.55, 2.3, 1.0), 2.8)

    def C5(s, t):
        t *= 1.25
        s._ban(t, False)
        s.gio(0)
        do_ = .985 + .015 * sin(t * 15)              # đỏ liền với cuối C4; dưới .95 là ngả hồng
        s.giay_do(do_)
        hien(s.nha.chao)
        s.nha.chao.location = (-.80, 1.98, .726)
        s.khoi((-.86, 2.02, .80), t, .05)
        s.den("mat", (.1, 1.0, 1.7), (-.45, 2.5, 1.0), 10)
        xu, lui = ss(.1, .95, t), ss(1.25, 1.8, t)
        cui_, giau = ss(1.7, 2.3, t), ss(2.4, 3.1, t)
        mu_z = 1.175 - .10 * xu
        mv = (-.62, 2.42, .52)
        s.mun.dat(mv, .15, tay=(tron((-.10, -.22, .22), (-.24, .10, .24), giau), tron((.10, -.22, .22), (.12, -.24, .225), giau)), chan=((-.07, -.17, -.13), (.07, -.17, -.13)), mat=(1.2, 1.2 * nhay(t, 1.05, 2.5) * (1 - .3 * cui_)),
                  dau=(.32 * cui_ - .1 * xu * (1 - cui_), .10 * cui_, .12 * cui_), dan=1 - nay(.95, t, .10, 16, 6), mu=xu >= 1)
        hien(s.mun.g)
        hien(s.mun.mu, True)
        m = s.mun.mu
        if xu < 1:
            m.location = (.012, .02, .215 + mu_z - 1.075)
        bv, bh = (-.14, 2.66, 0), -.95
        hai_ = [s.ve((mv[0] + d * .13, mv[1] - .02, mu_z + .03), bv, bh) for d in (-1, 1)]
        # tay phải bà ở phía xa người xem
        s.ba.dat(bv, bh, cui=.16, dau=(.12 + .10 * cui_, .10, .12), mat=nhay(t, .6, 2.2) * (1 - .5 * ss(2.0, 2.4, t)),
                 tay=(tuple(hai_[0].lerp(V((-.16, -.22, .66)), lui)), tuple(hai_[1].lerp(V((.12, -.24, .62)), lui))))
        hien(s.ba.g)
        gi = s.nha.giay
        hien(gi)
        vong_ = (-1.20, 2.08, .84)                  # đưa vòng ra ngoài tay áo, đi thẳng là xuyên người
        gi.location = tron(tron((-.64, 2.15, .83), vong_, giau), tron(vong_, (-.95, 2.66, .76), giau), giau)
        s.den("do", (-.62, 1.75, 1.05), (-.60, 2.4, .9), 5 * (1 - giau))
        gi.scale = (.62, .62, .62)
        gi.rotation_euler = (-.7 + .7 * giau, .2 - .5 * giau, .2)
        s.quay(tron((-.38, .42, 1.25), (-.40, .72, 1.20), ss(0, 4, t)), (-.42, 2.5, 1.02), 40, (-.55, 2.3, 1.0), 3.2)

    def C6(s, t):
        s.trong()
        s.den("vien", (1.9, 1.6, 2.2), (.7, 3.5, .5), 26)
        s.den("mat", (.0, 1.9, 1.3), (.6, 3.3, .5), 9)
        s.den("tu", (.98, 3.55, 1.9), (.98, 3.8, .4), 30 * ss(1.3, 1.6, t))
        di, giat = ss(0, 1.05, t), ss(1.2, 1.35, t)
        x = -.10 + .62 * di + .08 * ss(1.05, 1.3, t)
        buoc = sin(t * 13) * (1 - ss(1.0, 1.15, t))
        quay_ = ss(1.5, 1.95, t)
        s.mun.dat((x, 3.16, .015 * abs(buoc)), 1.35 - .15 * giat + 1.35 * quay_ , nghieng=.08 * buoc + nay(1.2, t, .22, 12, 4), tay=((-.17, -.13, .22), tron((.17, -.13, .22), (.26, .10, .42), ss(.9, 1.15, t) - ss(1.6, 1.9, t))),
                  mat=(1.1 + .45 * quay_, 1.1 + .45 * quay_), mu=True, dau=(-.1 * quay_, 0, 0))
        hien(s.mun.g)
        hien(s.mun.mu, True)
        s.nha.canh[0].rotation_euler = (0, 0, -(.34 * ss(1.2, 1.75, t) + nay(1.7, t, .05, 9, 3)))
        s.quay((.86, .95, .74), (.72, 3.3, .60), 37, (.5, 3.2, .5), 4)

    def C7(s, t):
        mo_ = ss(.1, .75, t)
        s.trong()
        s.den("den", (-.2, 1.9, 2.1), None, 60)
        s.den("tu", (.98, 3.30, 2.02), (.98, 3.9, .7), 30)
        s.den("mat", (.6, 1.3, 1.6), (.95, 3.7, 1.0), 30)
        s.nha.canh[0].rotation_euler = (0, 0, -.34 - 1.72 * mo_ - nay(.75, t, .08, 10, 3))
        s.nha.canh[1].rotation_euler = (0, 0, 2.06 * mo_ + nay(.75, t, .08, 10, 3))
        for i, h in enumerate(s.nha.hai):
            h.rotation_euler = (0, nay(.45 + .03 * i, t, .055, 7 + i % 3, 1.1), 0)
        giat = nay(.6, t, .15, 18, 5)
        nhin = ss(1.6, 2.2, t)
        s.mun.dat((.86, 2.98, .06 * max(0, sin(min(pi, max(0, (t - .5) * 9))))), pi - .35 + 2.6 * nhin, nghieng=giat, tay=((-.20, -.10, .34), (.20, -.10, .34)), mat=(1.65, 1.65 * nhay(t, 2.7)), mu=True, dau=(-.32 * (1 - nhin), 0, 0))
        hien(s.mun.g)
        hien(s.mun.mu, True)
        ra = ss(2.45, 2.85, t)
        s.ba.dat((1.95 - .64 * ra, 2.72, 0), -.35, cui=.14, dau=(.04, -.20 * ra, .1), tay=((-.20, -.20, .60), tron((.2, -.18, .56), (.10, -.30, .86), ra)), mat=.35 if t > 3.1 else nhay(t, 3.1))
        hien(s.ba.g, ra > 0)
        s.quay(tron((.70, 1.35, .72), (.62, .28, 1.02), ss(0, 2.2, t)), tron((.92, 3.5, .82), (.95, 3.5, 1.06), ss(0, 2.2, t)), 44, (.95, 3.4, 1.0), 6)

    def C8(s, t):
        b = ss(.45, .62, t)
        dap = nay(.6, t, .16, 16, 3)
        s.nha.cua.rotation_euler = (0, 0, 1.75 * b + dap * .5)
        toi = ss(.6, 1.2, t)
        hien(s.nha.ban, False), hien(s.nha.ghe, False)
        s.trong(nay(.6, t, .32, 7, .55))
        for k, v in (("den", 62), ("phu", 34), ("vien", 12)):
            s.sang[k].data.energy = v * (1 - .72 * toi) * (.55 if .62 < t < .70 or .8 < t < .86 else 1)
        s.den("nguoc", (.1, -4.6, 1.5), (0, 1.8, .7), 5200 * b)
        s.sang["nguoc"].data.spot_size = 1.0
        s.den("trang", (0, -3.4, 3.2), (0, -1.6, .8), 420 * b)
        s.den("mat", (-.3, 3.9, 1.6), (.3, 2.2, .8), 16)
        di = ss(.7, 3.7, t)
        hien(s.tr.dung, True)
        s.tr.dung.location = (.02, -2.9 + 1.75 * di, -.06 + .03 * abs(sin(t * 4)))
        s.tr.dung.rotation_euler = (0, .03 * sin(t * 4), pi)
        s.tr.dung.scale = (.88, .88, .88)
        run = .012 * sin(t * 55) * toi
        chay = ss(.8, 1.35, t)
        s.ba.dat((.46, 2.15, 0), pi - .25 - 1.75 * ss(.85, 1.35, t), cui=.10, dau=(-.12 * toi, .12 * ss(2, 2.6, t), .0), tay=((-.2, -.2, .60), (.2, -.2, .60)))
        hien(s.ba.g)
        s.mun.dat(tron((-.12, 1.55, .05 * abs(sin(t * 16)) * (1 - chay)), (.13, 2.38, 0), chay), pi - 1.15 * ss(1.2, 1.6, t) , nghieng=run + .10 * ss(1.4, 1.8, t), tay=((-.17, -.12, .30), (.19, -.14, .34)), mat=(1.6, 1.6), mu=True, dau=(-.2, 0, 0))
        hien(s.mun.g)
        hien(s.mun.mu, True)
        s.quay((.06, 4.0, .98), (.10, .6, 1.10), 50, (0, 1.6, 1.0), 6, lac=nay(.62, t, .022, 40, 5) + .004 * sin(t * 50) * ss(1.5, 3.5, t))

    def C9(s, t):
        s.nha.cua.rotation_euler = (0, 0, 1.75)
        s.trong(.10 * sin(t * 2.2) * math.exp(-.4 * t))
        for k, v in (("den", 60), ("phu", 26), ("vien", 14)):
            s.sang[k].data.energy = v * (.35 + .65 * ss(1.9, 2.7, t))
        s.den("trang", (-1.6, -3.4, 3.4), (0, -.5, 1.4), 260)
        s.den("mat", (.35, 2.4, 1.7), (0, .4, 1.3), 5 + 45 * ss(1.7, 2.4, t))
        s.den("khe", (1.5, -1.6, 1.8), (0, -.2, 1.5), 60)
        vao = ss(.1, 1.6, t)
        chia = ss(2.2, 2.9, t)
        lac = nay(1.6, t, .10, 7, 2.5)
        vt = (0, -.62 + .50 * vao, -.02 + .06 * (1 - vao))
        s.tr.dat_cui(vt, pi, tron((0, .05, .78), (0, -.52, 1.06), chia), dau=(.28 * (1 - vao) - .05 + .16 * chia + .10 * nay(3.3, t, 1, 9, 3), .16 * ss(2.9, 3.4, t) + lac, 0), mat=nhay(t, 2.0, 3.2, 3.45))
        hien(s.tr.cui)
        bat = ss(2.9, 3.3, t)
        s.ba.dat((-.41, 1.55, 0), .75, cui=.05, dau=(-.15 + .12 * bat, .1 * bat, 0), tay=((-.2, -.2, .60), (.2, -.2, .60)))
        hien(s.ba.g)
        hien(s.nha.ban, False), hien(s.nha.ghe, False)
        s.mun.dat((.30, 1.45, 0), -1.0 - 1.95 * ss(3.4, 3.85, t), tay=((-.17, -.10, .24), (.17, -.10, .24)), mat=(1.4, 1.4), mu=True, dau=(-.35, .15 * bat, 0))
        hien(s.mun.g)
        hien(s.mun.mu, True)
        u = ss(0, 1.8, t)
        s.quay((.02, 3.95, tron((.55,), (1.00,), u)[0]), (.0, .2, tron((.60,), (1.20,), u)[0]), 34, (0, .5, 1.5), 4.5)

    def C10(s, t):
        """Ngoài sân: cả hàng thần chết ôm tô chờ tới lượt, kéo tới tận mặt trăng."""
        s.nha.cua.rotation_euler = (0, 0, 1.75)
        s.den("trang", (-3.2, -1.2, 4.4), (0, -3.6, .4), 620)
        s.den("vien", (2.6, -6.5, 3.0), (0, -3.4, .8), 260)
        s.den("nguoc", (0, 1.6, 2.2), (0, -2.6, .3), 420)
        hien(s.nha.trang, True)
        s.suong(t, -4.6)
        len_ = ss(1.0, 1.35, t)
        for i, (m, b) in enumerate(zip(s.nho, s.to_nho)):
            nh = abs(sin(t * 7 + i * 1.3))
            tre = ss(.95 + .09 * i, 1.2 + .09 * i, t)
            z = .27 + .07 * tre
            m.dat((-.27 + .22 * sin(i * 1.9), -1.85 - .66 * i, .04 * nh + .08 * tre * nh), pi + .12 * sin(i * 2.3), nghieng=.05 * sin(t * 5 + i), mat=(1.35, 1.35 * nhay(t, .55 + .13 * i)), mu=True,
                  tay=((-.115, -.23, z), (.115, -.23, z)), dau=(-.12 - .10 * tre, 0, .06 * sin(t * 3 + i * 2)))
            b.location = (0, -.27, z - .03)
            hien(m.g), hien(m.mu, True)
        for i, x in enumerate(s.lon):
            hien(x.dung, True)
            x.dung.location = ((-1.15, 1.15, -.75)[i], (-5.2, -6.2, -7.3)[i], .04 * abs(sin(t * 4 + i)))
            x.dung.rotation_euler = (0, .04 * sin(t * 3.2 + i * 2), pi + (-.18, .18, -.05)[i])
            x.dung.scale = ((.74, .84, .95)[i],) * 3
        s.ba.dat((.36, -1.42, -.02), -.12, cui=.04, dau=(.06, 0, -.20 + .10 * sin(t * 6)), tay=((-.27, .02, .52), tron((.27, .02, .52), (.24, -.46, .98 + .04 * sin(t * 14)), ss(.25, .55, t))))
        hien(s.ba.g)
        u = ss(0, 2.4, t)
        s.quay(tron((-.05, .02, 1.22), (-.02, .35, 1.62), u), tron((-.02, -3.0, .74), (.02, -5.0, 1.12), u), 54, (0, -2.4, .5), 7)


Tap.NOI = 2.65          # giây bà ngậm miệng ở C3, theo độ dài lời đọc
if __name__ == "__main__":
    chay(Tap)
