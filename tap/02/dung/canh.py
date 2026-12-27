"""Các cảnh của tập 2 "Khi con về". Quay bằng .claude/skills/dung-phim-3d/scripts/quay.py."""
import os, sys
TAP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TAP, "..", "..", ".claude/skills/dung-phim-3d/scripts"))
from phim import *
from do_tet import *

ONG, MUN = (.20, -1.50, 0), (-.36, -1.52, .60)          # chỗ ngồi sau mâm, nhìn ra cổng
BA, GAI = (2.98, -1.50, 0), (2.42, -1.52, .60)          # nhà hàng xóm


class Tap(Phim):
    GIAY = os.path.join(TAP, "dung/giay.png")
    DAI = dict(C0=2, C1=4, C2=4, C3=4.5, C4=3.5, C5=4.5, C6=4, C7=4.5, C8=5)

    def dung_them(s):
        s.tet = SanTet()
        s.ong, s.con, s.hx = Ba(**NGUOI["ong_tu"]), Ba(**NGUOI["con"]), Ba(**NGUOI["hang_xom"])
        for n in (s.ong, s.con, s.hx):
            them_cuoi(n)
        s.gai = Mun()
        mac_vest(s.mun), mac_ao_dai(s.gai)
        # chữ Mun viết thêm: tấm riêng dán trên giấy, kéo rộng dần theo nét bút
        s.viet = tam("viet", .194, .058, vl_hinh("viet", os.path.join(TAP, "dung/viet-them.png"), trong=True), s.nha.giay, (0, -.0015, -.105))
        s.dt = rong("dt"); hop("dt_v", (.094, .010, .184), vl("dt_vo", "#15171C", .3), s.dt, (0, .006, 0), .005)
        s.dt_m = tam("dt_m", .086, .172, vl_hinh("dt_m", os.path.join(TAP, "dung/tin-nhan.png"), sang=1.1), s.dt)
        s.but = rong("but"); ong("but_c", [(0, 0, .03, .007), (0, 0, .24, .008)], VL["go2"], s.but, a=10); ong("but_l", [(0, 0, 0, .001), (0, 0, .018, .010), (0, 0, .04, .008)], VL["ho"], s.but, a=10)
        s.them = [s.ong.g, s.con.g, s.hx.g, s.gai.g, s.dt, s.but, *s.tet.tat]

    # ---------- dùng chung ----------
    def san(s, am=1):
        """Đêm giao thừa ngoài sân: trăng lạnh, mâm cơm ấm."""
        s.troi.inputs[0].default_value = (.020, .032, .085, 1)
        hien(s.nha.ban, False), hien(s.nha.ghe, False), hien(s.tet.mam[0][1])
        s.nha.cua.rotation_euler = (0, 0, 1.75)
        for i, c in enumerate(s.tet.cong):
            c.rotation_euler = (0, 0, 0)
        s.gio(-8)                                  # 23:52, khớp giờ trên điện thoại
        s.den("den", (0, 1.9, 1.8), None, 70)
        s.den("phu", (-.5, -3.1, 2.35), (-.05, -1.6, .85), 62 * am)
        s.den("vien", (1.15, -.55, 2.2), (0, -1.6, .9), 60)
        s.den("trang", (-3.0, -4.0, 4.0), (0, -1.6, .6), 170)
        s.den("khe", (0, -.1, 1.7), (0, -1.6, .9), 55 * am)

    def cap(s, t, vui=1, **k):
        """Ông Tư quàng vai Mun, cả hai nhìn ra ngoài."""
        o = dict(cui=.05, dau=(.02, .10 + .05 * sin(t * 5), .12), mat=nhay(t, .9, 2.6), noi_=0)
        o.update(k.get("ong", {}))
        vo = .03 * sin(t * 9) * vui
        s.ong.dat(ONG, 0, tay=(tuple(s.ve((MUN[0] - .16, MUN[1] + .11, .96 + vo), ONG, 0)), (.20, -.24, .66)), **o)
        m = dict(nghieng=.10 + .02 * sin(t * 9) * vui, mat=(1.5, 1.5 * nhay(t, 1.3)), tay=((-.17, -.17, .20), (.17, -.17, .20)), dau=(-.12, .05, 0))
        m.update(k.get("mun", {}))
        s.mun.dat(MUN, .08, mu=True, **m)
        for x in (s.ong.g, s.mun.g, s.mun.mu):
            hien(x)
        hien(s.ong.mieng, o["noi_"] > .05), hien(s.ong.cuoi, o["noi_"] <= .05)

    def cap_hx(s, t, liec=0, **k):
        s.hx.dat(BA, 0, cui=.05, dau=(.02, .08, .10 + .04 * sin(t * 5)), mat=nhay(t, 1.8), tay=(tuple(s.ve((GAI[0] - .16, GAI[1] + .11, .96), BA, 0)), (.20, -.24, .66)), **k)
        s.gai.dat(GAI, .05, nghieng=.08, mat=(1.45, 1.45 * nhay(t, 2.9)), dau=(-.08, 0, -1.05 * liec), tay=((-.17, -.17, .20), (.17, -.17, .20)))
        for x in (s.hx.g, s.gai.g):
            hien(x)
        hien(s.gai.mu, False), hien(s.hx.mieng, k.get("noi_", 0) > .05), hien(s.hx.cuoi, k.get("noi_", 0) <= .05)

    # ---------- cảnh ----------
    def C0(s, t):
        """Khung mở: ông cười hết cỡ, thần chết mặc vest đứng đơ."""
        s.san()
        s.den("mat", (-.2, -3.9, 1.3), (-.1, -1.5, .95), 26)
        s.cap(t)
        cuoi_to(s.ong, abs(sin(t * 8)))
        u = ss(0, 2, t)
        s.quay(tron((-.08, -4.75, 1.18), (-.08, -4.25, 1.14), u), (-.08, -1.5, 1.09), 36, (0, -1.6, 1), 5)

    def C1(s, t):
        """Khoe với hàng xóm: bà ló đầu qua rào."""
        s.san()
        s.den("mat", (-.9, -3.3, 1.5), (.2, -1.5, 1.0), 26)
        s.den("tu", (1.5, -3.0, 1.9), (1.75, -1.6, 1.1), 22)
        noi_ = max(0, .5 + .5 * sin(t * 20)) if .35 < t < 2.5 else 0
        do_ = nay(2.55, t, .55, 9, 4)
        s.cap(t, ong=dict(noi_=noi_, dau=(.02, .05, .45 * ss(.1, .4, t)), mat=nhay(t, 1.4)), mun=dict(nga=max(-.1, do_), mat=(1.5, 1.5 * nhay(t, 2.7)), dau=(-.12 + .3 * abs(do_), 0, -.8 * ss(3.0, 3.3, t))))
        lo = ss(.2, .6, t)
        s.hx.dat((1.70, -1.62, -.42 + .36 * lo + .02 * sin(t * 6)), -1.15, cui=.12, dau=(.05, .10 * sin(t * 3), 0), mat=nhay(t, 1.0, 3.1) * 1.1, tay=((-.18, -.26, .84), (.18, -.26, .84)))
        hien(s.hx.g), hien(s.hx.mieng, False)
        if t > 2.6:
            cuoi_to(s.hx, abs(sin(t * 7)))
        s.quay(tron((-2.0, -4.0, 1.30), (-1.9, -3.9, 1.28), ss(0, 4, t)), (.42, -1.5, 1.06), 50, (.3, -1.5, 1), 6)

    def C2(s, t):
        """Lướt qua rào: nhà bên cũng có một 'đứa con' y như vậy."""
        s.san()
        u = ss(.25, 1.35, t)
        s.den("tu", (2.3, -3.6, 2.2), (2.7, -1.5, .95), 75)
        s.den("mat", (3.0, -4.2, 1.3), (2.7, -1.5, .95), 26)
        s.cap(t, mun=dict(dau=(-.1, 0, 1.0)))
        cuoi_to(s.ong)
        s.cap_hx(t, liec=ss(1.75, 2.05, t) - 2.0 * ss(2.9, 3.05, t), noi_=0)
        if t < 2.9:
            cuoi_to(s.hx, abs(sin(t * 8)))
        s.quay(tron((-.02, -4.55, 1.16), (2.66, -4.50, 1.14), u), tron((0, -1.5, 1.08), (2.70, -1.5, 1.06), u), 36 - 1 * ss(1.5, 2.4, t), tron((0, -1.6, 1), (2.7, -1.6, 1), u), 5)

    def C3(s, t):
        """Tin nhắn. Ông úp máy, cười, gắp đùi gà cho Mun."""
        s.san()
        s.den("mat", (.1, -3.0, 1.5), (.05, -1.5, 1.0), 14)
        up = ss(2.05, 2.35, t)
        buon = ss(.5, .9, t) * (1 - ss(2.5, 2.8, t))
        hien(s.dt)
        s.dt.scale = (1.55,) * 3
        s.dt.location, s.dt.rotation_euler = (.10, -2.36, .868 - .128 * up), (-.30 + 1.87 * up, 0, 0)
        gx = ss(2.8, 3.5, t)
        dich = V((-.30, -1.92, .86)); nhac = V((.06, -1.92, .98)).lerp(dich, gx)
        tay_p = tron((.16, -.42, .80), s.ve((.18, -2.18, .84), ONG, 0), ss(1.6, 2.0, t) - ss(2.35, 2.6, t))
        if t > 2.6:
            tay_p = tuple(s.ve(nhac + V((.17, .10, .06)), ONG, 0)); s.tet.gap(nhac + V((.17, .06, .08)), nhac + V((0, 0, .02)))
            hien(s.tet.dui); s.tet.dui.location, s.tet.dui.rotation_euler = nhac + V((-.02, 0, -.06)), (0, .6, 0)
        s.ong.dat(ONG, 0, cui=.10, dau=(.22 * buon, 0, .18 * gx), mat=nhay(t, 1.5) * (1 - .35 * buon), tay=((-.20, -.30, .74), tay_p))
        s.mun.dat(MUN, .1, mu=True, mat=(1.4, 1.4 * nhay(t, 1.7)), dau=(.12 * gx, 0, .5 * (1 - gx)), tay=((-.17, -.17, .20), (.17, -.17, .20)))
        for x in (s.ong.g, s.mun.g, s.mun.mu):
            hien(x)
        hien(s.ong.mieng, False), hien(s.ong.cuoi, buon < .5)
        u = ss(2.0, 2.9, t)
        s.quay(tron((.10, -3.02, 1.02), (-.08, -3.75, 1.22), u), tron((.10, -2.0, .93), (-.12, -1.6, 1.04), u), 36 + 2 * u, tron((.10, -2.36, .87), (0, -1.6, 1), ss(1.4, 2.2, t)), 2.6 + 3 * u)

    def C4(s, t):
        """Mun lén mở giấy: giờ đón là KHI CON VỀ."""
        s.san(.8)
        s.den("mat", (-.6, -2.9, 1.3), (-.36, -1.6, .95), 16)
        mo_ = ss(.15, .6, t)
        g = s.nha.giay; hien(g)
        hien(s.viet, False)
        for c in s.tet.mam[0][1].children_recursive:
            if c.name.startswith("chen00") or c.name.startswith("bc02") or (c.parent and c.parent.name.startswith(("chen00", "bc02"))):
                hien(c, False)
        g.scale = (.90,) * 3
        g.location = (-.36, -1.86, .62 + .255 * mo_); g.rotation_euler = (-.12, 0, .02 * sin(t * 6))
        gb = ss(2.0, 2.3, t)
        s.mun.dat(MUN, 0, mu=True, mat=(1.3 + .5 * gb, (1.3 + .5 * gb) * nhay(t, 1.2)), dau=(.26 * (1 - gb) - .10 * gb, 0, 0), tay=((-.155, -.38, .19 + .06 * mo_), (.155, -.38, .19 + .06 * mo_)))
        s.ong.dat((.30, -1.50, 0), .9, cui=.08, dau=(.05, 0, .1), mat=nhay(t, 1.0), tay=((-.2, -.2, .66), (.2, -.2, .66)))
        for x in (s.mun.g, s.mun.mu, s.ong.g):
            hien(x)
        hien(s.ong.mieng, False)
        s.quay(tron((-.30, -3.35, 1.10), (-.32, -3.05, 1.06), ss(0, 3.5, t)), (-.30, -1.7, 1.00), 30, (-.36, -1.86, .9), 6)

    def C5(s, t):
        """Từ hiên nhìn ra: ghế trống, rồi đèn xe, cổng mở, con về."""
        s.san(.7)
        s.den("khe", (0, -.3, 2.3), (0, -2.0, .6), 40)
        s.den("mat", (.7, -2.2, 2.0), (0, -4.2, .9), 90)
        hien(s.tet.ghe); s.tet.ghe.location, s.tet.ghe.rotation_euler = (.02, -2.72, 0), (0, 0, 0)
        toi, mo_ = ss(.9, 1.6, t), ss(1.7, 2.5, t)
        if t > .85:
            hien(s.tet.xe); s.tet.xe.location = (2.6 * (1 - toi), -8.2, 0); s.tet.xe.rotation_euler = (0, 0, -.5 * (1 - toi))
            s.den("nguoc", (2.0 * (1 - toi), -7.3, .9), (0, -1.6, .9), 2600 * toi); s.sang["nguoc"].data.spot_size = 1.1
        for i, c in zip((-1, 1), s.tet.cong):
            c.rotation_euler = (0, 0, i * 1.35 * mo_)
        di = ss(2.2, 4.4, t)
        vt = (.0, -5.9 + 1.7 * di, .02 * abs(sin(t * 9)))
        if t > 1.7:
            s.con.dat(vt, pi, dau=(-.05, 0, 0), tay=((-.24, .05, .50), tron((.24, .02, .50), (.34, -.10, 1.15), ss(2.6, 2.9, t))), noi_=.7 if 2.9 < t < 4.0 else 0)
            hien(s.con.g), hien(s.con.mieng, 2.9 < t < 4), hien(s.con.cuoi, not 2.9 < t < 4)
            hien(s.tet.vali); s.tet.vali.location = (vt[0] + .34, vt[1] - .05, 0)
        bat = ss(2.75, 3.0, t)
        s.ong.dat((.30, -1.42, -.16 + .20 * bat + .05 * nay(3.0, t, 1, 12, 4)), .05, cui=.10, dau=(-.05, 0, 0), tay=((-.2, -.25, .62), tron((.2, -.25, .62), (.30, -.25, 1.05), bat)))
        s.mun.dat((-.36, -1.45, .52), 0, mu=True, dau=(-.05, 0, .35 * bat), mat=(1.5, 1.5), tay=((-.17, -.17, .20), (.17, -.17, .20)))
        for x in (s.ong.g, s.mun.g, s.mun.mu):
            hien(x)
        s.quay(tron((-.02, -.22, 1.62), (-.02, -.34, 1.52), ss(0, 4.5, t)), (0, -4.2, .72), 44, (0, -3.2 - 1.6 * mo_, .7), 6, lac=nay(3.0, t, .006, 30, 6))

    def C6(s, t):
        """Con về là giờ đón. Mun quay lại phía ta, tờ giấy đỏ rực."""
        s.san(.75)
        gap = ss(.3, 1.0, t) * (.96 + .04 * sin(t * 17))
        s.giay_do(gap)
        s.den("do", (-.25, -.75, .95), (-.35, -1.5, 1.0), 9 * gap)
        s.den("mat", (.2, -.25, 1.5), (-.25, -1.5, .9), 12)
        s.den("tu", (1.0, -1.9, 2.0), (.40, -3.0, 1.0), 55)
        s.den("nguoc", (0, -7.3, 1.4), (.2, -2.5, .9), 700); s.sang["nguoc"].data.spot_size = .9
        for i, c in zip((-1, 1), s.tet.cong):
            c.rotation_euler = (0, 0, i * 1.35)
        run = .010 * sin(t * 60) * ss(.6, 1.2, t)
        nhin = ss(1.6, 1.9, t) - ss(2.7, 3.0, t)
        s.mun.dat((-.34, -1.42, .56), pi, mu=True, nghieng=run, mat=(1.7, 1.7 * nhay(t, 1.3)), dau=(.12 * (1 - nhin), 0, 1.0 * nhin), tay=((-.14, -.30, .17), (.14, -.30, .17)))
        g = s.nha.giay; hien(g); hien(s.viet, False); g.scale = (.95,) * 3
        g.location, g.rotation_euler = (-.34 + run, -1.095, .755), (.10, 0, pi)
        lac = .03 * sin(t * 3.2)
        # con quay mặt về phía ta, ông quay lưng
        s.con.dat((.34, -3.22, 0), pi + .10, cui=.16, dau=(.12, .16 + lac, .10), mat=.12, tay=((-.20, -.40, .62), (.20, -.40, .70)))
        s.ong.dat((.02, -2.98, -.05), .75, cui=.16, dau=(.10, -.20 + lac, .35), mat=.12, tay=((-.22, -.44, .70), (.22, -.44, .80)))
        for x in (s.mun.g, s.mun.mu, s.ong.g, s.con.g):
            hien(x)
        hien(s.ong.mieng, False), hien(s.con.mieng, False)
        s.quay(tron((-.16, .75, 1.28), (-.16, .45, 1.24), ss(0, 4, t)), (-.09, -2.0, .98), 40, (-.34, -1.1, .85) if not 1.7 < t < 2.8 else (.2, -3.0, 1), 3.4)

    def C7(s, t):
        """Mun viết thêm: ĐỦ 100 LẦN."""
        s.san(.9)
        hien(s.tet.mam[0][1], False)
        k = ss(.6, 3.1, t) if t < 3.1 else 1
        k = max(0, min(1, (t - .6) / 2.5))
        tat = ss(3.3, 3.8, t)
        s.giay_do(.75 * (1 - tat))
        s.den("do", (-.30, -2.3, 1.15), (-.30, -1.95, .75), 5 * (1 - tat))
        s.den("mat", (-.5, -2.7, 1.7), (-.30, -1.95, .75), 14 + 8 * tat)
        g = s.nha.giay; hien(g); hien(s.viet, k > .01)
        g.scale = (1.55,) * 3
        g.location, g.rotation_euler = (-.10, -2.02, .735), (-pi / 2, 0, .05)
        w = .194
        for i, u in zip((1, 2), (k, k)):
            s.viet.data.vertices[i].co.x = -w / 2 + w * u
        for i, u in enumerate((0, k, k, 0)):
            s.viet.data.uv_layers[0].data[i].uv.x = u
        dau_but = g.matrix_basis @ V((-w / 2 + w * k, -.002, -.105 + .022 * sin(t * 26) * (0 < k < 1)))
        if t > 3.2:
            dau_but = dau_but.lerp(V((.38, -1.9, 1.0)), ss(3.2, 3.6, t))
        hien(s.but); s.but.scale = (1.5,) * 3
        cam = dau_but + V((.06, .10, .20))
        s.but.location = dau_but; s.but.rotation_mode = "QUATERNION"; s.but.rotation_quaternion = (cam - dau_but).to_track_quat("Z", "Y")
        vt = (-.10 + .16 * (k - .5), -1.48, .50)
        s.mun.dat(vt, 0, mu=True, nga=.42, nghieng=.05 * sin(t * 13) * (0 < k < 1), dau=(.30 - .35 * tat, 0, .25 * (k - .5)), mat=(1.25, 1.25 * (.65 + .35 * tat)), tay=((-.20, -.36, .24), tuple(s.ve(cam, vt, 0))))
        hien(s.mun.g), hien(s.mun.mu)
        s.quay(tron((-.08, -2.95, 1.62), (-.08, -2.80, 1.52), ss(0, 4, t)), (-.09, -1.93, .82), 40, (-.10, -2.05, .74), 5)

    def C8(s, t):
        """Ba người quanh mâm, pháo hoa trên mái."""
        s.san()
        s.den("mat", (.05, -4.2, 1.4), (.05, -1.5, .95), 34)
        for k, (g, x, z) in enumerate(((.1, -1.3, 7.4), (.9, 1.2, 8.2), (1.8, -.2, 7.8), (2.8, -1.4, 8.3), (3.6, 1.0, 7.5))):
            s.tet.bung(k % 4, (x, 7, z), t - g, 1.9)
        cuoi = abs(sin(t * 6))
        o, c, m = (.10, -1.50, 0), (.66, -1.48, 0), (-.46, -1.52, .60)
        s.ong.dat(o, 0, cui=.05, dau=(.0, .05 * sin(t * 4), .05), mat=nhay(t, 1.2, 3.0) * .8, noi_=.6 * cuoi, tay=(tuple(s.ve((m[0] - .14, m[1] + .11, .96), o, 0)), tuple(s.ve((c[0] - .02, c[1] + .22, .98), o, 0))))
        s.con.dat(c, -.10, cui=.05, dau=(.05, -.10, -.18 + .04 * sin(t * 4)), mat=nhay(t, 2.0) * .8, noi_=.5 * cuoi, tay=((-.18, -.22, .62), (.18, -.22, .62)))
        s.mun.dat(m, .12, mu=True, nghieng=.05 * sin(t * 4), mat=(1.4, 1.4 * nhay(t, 1.7, 3.7)), dau=(-.10, 0, .05), tay=((-.15, -.36, .20), (.13, -.36, .20)))
        g = s.nha.giay; hien(g); g.scale, g.location, g.rotation_euler = (.80,) * 3, (-.50, -1.93, .87), (-.10, 0, .10)
        for i, u in enumerate((0, 1, 1, 0)):
            s.viet.data.uv_layers[0].data[i].uv.x = u
        for i in (1, 2):
            s.viet.data.vertices[i].co.x = .097
        hien(s.viet)
        for x in (s.ong.g, s.con.g, s.mun.g, s.mun.mu):
            hien(x)
        for x in (s.ong, s.con):
            cuoi_to(x, cuoi)
        for c in s.tet.cong:
            c.rotation_euler = (0, 0, 1.35 * (1 if c.location.x > 0 else -1))
        u = ss(0, 4.6, t)
        s.quay(tron((.12, -4.85, 1.16), (.10, -5.10, .95), u), tron((.12, -1.5, 1.10), (.10, -1.0, 1.95), u), 40 + 16 * u, (.05, -1.6, 1), 6)


if __name__ == "__main__":
    chay(Tap)
