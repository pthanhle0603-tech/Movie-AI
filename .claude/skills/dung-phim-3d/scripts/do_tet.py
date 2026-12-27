"""Sân Tết dựng sẵn: mâm cơm, cành mai, bờ rào, nhà hàng xóm, cổng, đèn dây, xe, pháo hoa. Dùng: s.tet = SanTet() trong dung_them()."""
from do_vat import *


def vl_hinh(ten, tep, sang=0, trong=False):
    """Dán ảnh; trong=True thì lấy cả phần trong suốt."""
    m = bpy.data.materials.new(ten); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tep)
    l.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .5
    if sang:
        l.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = sang
    if trong:
        l.new(t.outputs[1], b.inputs["Alpha"])
    return m


def tam(ten, w, h, m, cha=None, vt=(0, 0, 0)):
    """Tấm phẳng nhìn về -y, có toạ độ ảnh."""
    o = luoi(ten, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, cha, vt, muot=False)
    uv = o.data.uv_layers.new()
    for q, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        q.uv = c
    return o


class SanTet:
    def __init__(s):
        r = random.Random(7)
        go, go2, do_ = VL["go"], VL["go2"], vl("do_tet", "#C2241C", .55)
        vang = vl("vang_kim", "#E8C45A", .35, kim=.7)
        # mái hiên nhà mình
        hop("hien", (5.0, 1.0, .10), vl("ngoi", "#A8503A", .85, mau2="#7E3626", san=9, nhan=.6), None, (0, -.35, 3.02), .02, (.22, 0, 0))
        # hai mâm cỗ: nhà mình, nhà hàng xóm
        s.mam, s.dui = [], []
        for k, x in enumerate((0, 2.72)):
            g = rong(f"mam{k}", None, (x, -2.0, 0))
            hop(f"m_mat{k}", (1.24, .66, .05), go2 if k == 0 else go, g, (0, 0, .70), .018)
            hop(f"m_khan{k}", (.62, .672, .056), do_ if k == 0 else vl("khan_xanh", "#2F7F86", .8), g, (0, 0, .70), .012)
            for i in (-1, 1):
                for j in (-1, 1):
                    hop(f"m_c{k}{i}{j}", (.055, .055, .68), go2, g, (i * .54, j * .26, .34), .01)
            mon = rong(f"mon{k}", g, (0, 0, .728))
            # gà luộc trên đĩa
            ga = rong(f"ga{k}", mon, (.02, .02, 0)); vg = vl("ga", "#E9A93A", .35, san=60, nhan=.25)
            tien(f"dia{k}", [(.002, .004), (.10, .004), (.165, .022), (.17, .026), (.16, .024), (.10, .010), (.002, .010)], VL["su"], ga, a=40)
            cau(f"ga_t{k}", .085, vg, ga, (0, 0, .075), (1.25, .95, .85), a=28, b=18)
            ong(f"ga_c{k}", [(.08, 0, .10, .032), (.115, 0, .145, .024), (.12, -.005, .185, .024), (.135, -.012, .195, .012)], vg, ga, a=12)
            cau(f"ga_m{k}", .014, do_, ga, (.118, 0, .212), (1.2, .4, 1), a=12, b=8)
            for i in (-1, 1):
                ong(f"ga_d{k}{i}", [(-.03, i * .055, .06, .034), (-.09, i * .07, .085, .022), (-.125, i * .072, .11, .009)], vg, ga, a=12)
            # bánh chưng
            for q, (bx, by, bz) in enumerate(((.42, .10, .035), (.42, .10, .105), (-.44, .14, .035))):
                b = rong(f"bc{k}{q}", mon, (bx, by, bz)); b.rotation_euler = (0, 0, .2 * q)
                hop(f"bcv{k}{q}", (.13, .13, .066), vl("la_dong", "#4E7A3C", .7, mau2="#3A6130", san=20, nhan=.3), b, vat=.012)
                for z in (-.03, .03):
                    hop(f"bcl{k}{q}{z}", (.008, .134, .070), vl("lat", "#D9C48A", .8), b, (z, 0, 0), .001); hop(f"bcm{k}{q}{z}", (.134, .008, .070), VL["lat"], b, (0, z, 0), .001)
            # chén, đĩa dưa món, lon nước
            for q, (bx, by) in enumerate(((-.36, -.02), (.16, -.20), (-.10, -.22), (.40, -.18))):
                o = to(f"chen{k}{q}", mon, q % 2 == 0, .72); o.location = (bx, by, 0)
            for q in range(9):
                cau(f"dua{k}{q}", .016, vl(f"dua{q % 3}", ("#E7672B", "#F2EAD6", "#7DA04A")[q % 3], .5), mon, (.22 + .022 * (q % 3), .16 + .02 * (q // 3), .014 + .012 * (q % 2)), a=12, b=8)
            for q in range(3):
                tien(f"lon{k}{q}", [(.026, 0), (.03, .006), (.03, .085), (.024, .095), (.002, .095)], do_ if q % 2 else vang, mon, (-.24 + .075 * q, .22, 0), a=20, day=True)
            s.mam.append((g, mon))
        # đùi gà gắp riêng, đôi đũa
        s.dui = rong("dui"); ong("dui_t", [(0, 0, 0, .034), (0, 0, .055, .026), (0, 0, .10, .010), (0, 0, .13, .009), (0, 0, .138, .013)], VL["ga"], s.dui, a=14)
        s.dua = [ong(f"dua_{i}", [(0, 0, 0, .004), (0, 0, .24, .006)], go, None, a=8) for i in (0, 1)]
        # ghế nhựa đỏ có lưng, để trống
        s.ghe = rong("ghe_do"); nh = vl("nhua", "#D3352B", .4)
        hop("gd_m", (.40, .38, .035), nh, s.ghe, (0, 0, .44), .015)
        for i in (-1, 1):
            for j in (-1, 1):
                hop(f"gd_c{i}{j}", (.04, .04, .44), nh, s.ghe, (i * .165, j * .155, .22), .008)
            hop(f"gd_l{i}", (.035, .035, .46), nh, s.ghe, (i * .165, -.17, .66), .008)
        for z in (.62, .74, .86):
            hop(f"gd_n{z}", (.36, .025, .07), nh, s.ghe, (0, -.17, z), .01)
        # cây mai
        s.mai = rong("mai", None, (-1.12, -1.05, 0)); than = vl("than_mai", "#5B4334", .9, san=20, nhan=.5)
        tien("mai_ch", [(.17, 0), (.23, .30), (.25, .33), (.21, .32), (.002, .30)], do_, s.mai, a=36, day=True)
        canh = [[(0, 0, .3), (.03, 0, .8), (-.02, .02, 1.25), (.03, 0, 1.75)], [(.02, 0, .75), (.22, -.06, 1.05), (.34, -.10, 1.45)], [(.0, 0, .9), (-.22, .02, 1.2), (-.34, 0, 1.62)], [(0, .02, 1.2), (.18, .02, 1.5), (.22, 0, 1.92)], [(0, 0, 1.0), (-.10, -.18, 1.3), (-.16, -.26, 1.7)]]
        hoa, nhuy = vl("hoa_mai", "#FFC91F", .5, sang=.25), vl("nhuy", "#D9661F", .6)
        for k, c in enumerate(canh):
            ong(f"mai_c{k}", [(*p, (.03 if k == 0 else .018) * (1 - .22 * i)) for i, p in enumerate(c)], than, s.mai, a=10)
            for q in range(15):
                u = r.uniform(.45, 1) * (len(c) - 1); i = min(int(u), len(c) - 2); p = V(c[i]).lerp(V(c[i + 1]), u - i) + V((r.uniform(-.09, .09), r.uniform(-.09, .05), r.uniform(-.05, .09)))
                h = rong(f"hm{k}{q}", s.mai, p); h.rotation_euler = (r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(-1, 1))
                for w in range(5):
                    cau(f"hc{k}{q}{w}", .022, hoa, h, (.026 * cos(w * 1.2566), 0, .026 * sin(w * 1.2566)), (1, .3, 1), a=10, b=6)
                cau(f"hn{k}{q}", .010, nhuy, h, (0, -.008, 0), a=8, b=6)
        for k, (x, z) in enumerate(((.30, 1.18), (-.27, 1.30), (.06, 1.48), (.24, 1.62))):
            hop(f"lx{k}", (.055, .004, .085), do_, s.mai, (x, -.13, z), .002); hop(f"lxv{k}", (.022, .006, .022), vang, s.mai, (x, -.133, z), .002)
        # lưỡi hái bị treo bao lì xì
        s.lh = luoi_hai("lh_tet", 1.35); s.lh.location, s.lh.rotation_euler = (-.80, -1.42, 0), (.10, -.06, .1)
        for k in range(4):
            hop(f"lh_lx{k}", (.06, .004, .09), do_, s.lh, (.09 + .085 * k, -.012, 1.19 - .035 * k), .002); hop(f"lh_lv{k}", (.024, .006, .024), vang, s.lh, (.09 + .085 * k, -.014, 1.19 - .035 * k), .002)
        # bờ rào giữa hai nhà
        rao = vl("rao", "#B9C7A8", .85, mau2="#93A585", san=16, nhan=.35)
        for k in range(24):
            hop(f"rao{k}", (.05, .11, .82 + .03 * (k % 2)), rao, None, (1.36, -.30 - .155 * k, .40), .012)
        for z in (.25, .62):
            hop(f"raon{z}", (.04, 3.7, .06), rao, None, (1.385, -2.1, z), .01)
        # nhà hàng xóm
        hop("hx", (3.3, .2, 2.9), vl("tuong_hx", "#D98E73", .95, mau2="#C2775D", san=10, nhan=.4), None, (3.35, .02, 1.45), .01)
        hop("hx_mai", (3.7, 1.0, .10), VL["ngoi"], None, (3.35, -.35, 3.02), .02, (.22, 0, 0))
        hop("hx_cua", (.95, .1, 2.0), vl("sang_nha", "#FFB45E", .9, sang=1.6), None, (2.75, -.09, 1.0), .01)
        for i in (-1, 1):
            hop(f"hx_k{i}", (.09, .2, 2.05), go, None, (2.75 + i * .50, -.10, 1.02), .01)
        hop("hx_kt", (1.1, .2, .1), go, None, (2.75, -.10, 2.06), .01)
        # đèn dây
        bd = [vl(f"bd{k}", m_, sang=5) for k, m_ in enumerate(("#FFC46B", "#FF6A4A", "#FFE08A"))]
        for q, (a, b, y) in enumerate((((-2.0, 2.45), (1.36, 2.45), -1.0), ((1.36, 2.45), (4.6, 2.45), -1.0))):
            pt = lambda u, a=a, b=b, y=y: (a[0] + (b[0] - a[0]) * u, y, a[1] - .32 * sin(u * pi))
            ong(f"dd{q}", cung(pt, 16, .005), VL["ho"], a=6)
            for k in range(11):
                p = pt((k + .5) / 11); cau(f"db{q}{k}", .032, bd[k % 3], None, (p[0], p[1], p[2] - .04), a=14, b=10)
        # lồng đèn đỏ hai bên cửa
        ld = vl("long_den", "#E0301E", .6, sang=1.8)
        for q, x in enumerate((-.86, .86, 1.95, 3.55)):
            cau(f"ld{q}", .14, ld, None, (x, -.42, 2.02), (1, 1, .85), a=24, b=14)
            for z in (-.12, .12):
                tien(f"ldv{q}{z}", [(.05, -.015), (.055, 0), (.05, .015)], vang, None, (x, -.42, 2.02 + z), a=20)
            ong(f"ldt{q}", [(x, -.42, 1.88, .012), (x, -.42, 1.72, .018)], vang, a=8)
        # cổng và tường rào phía đường
        for i in (-1, 1):
            hop(f"cot{i}", (.26, .26, 1.75), VL["ngoai"], None, (i * .98, -5.3, .80), .02); hop(f"cotm{i}", (.36, .36, .08), VL["ngoi"], None, (i * .98, -5.3, 1.72), .02)
            hop(f"tuongd{i}", (3.4, .14, 1.0), VL["ngoai"], None, (i * 2.8, -5.3, .45), .02)
        s.cong = []
        for i in (-1, 1):
            c = rong(f"cong{i}", None, (i * .85, -5.3, 0)); mm = vl("sat", "#2E6E66", .5, kim=.3)
            for k in range(6):
                hop(f"cgs{i}{k}", (.03, .03, 1.35), mm, c, (-i * (.03 + .155 * k), 0, .74), .006)
            for z in (.12, .75, 1.38):
                hop(f"cgn{i}{z}", (.82, .035, .05), mm, c, (-i * .41, 0, z), .006)
            s.cong.append(c)
        # xe ngoài đường
        s.xe = rong("xe", None, (0, -7.6, 0)); vx = vl("xe", "#1C4E9A", .3, kim=.3)
        hop("xe_t", (1.7, 1.2, .55), vx, s.xe, (0, 0, .55), .10); hop("xe_n", (1.4, 1.0, .55), vl("kinh_xe", "#0C1420", .1), s.xe, (0, -.2, 1.02), .12)
        for i in (-1, 1):
            cau(f"xe_d{i}", .13, vl("den_xe", "#FFF1C9", sang=26), s.xe, (i * .58, .60, .58), (1, .3, .8), a=20, b=12)
        s.vali = rong("vali"); hop("va_t", (.36, .20, .50), vl("vali", "#D9A441", .5), s.vali, (0, 0, .32), .03); vong("va_q", .09, .012, VL["sat"], s.vali, (0, 0, .60), (pi / 2, 0, 0), (1, 1, 1))
        # pháo hoa: mỗi chùm nhiều hạt, bung() tính vị trí
        s.phao = []
        for k, m_ in enumerate(("#FFD23F", "#FF5A6E", "#7FE0FF", "#FFB25A")):
            v = vl(f"phao{k}", m_, sang=4); hat = [cau(f"ph{k}{q}", .055, v, a=8, b=6) for q in range(54)]
            huong = []
            for q in range(54):
                z = 1 - 2 * (q + .5) / 54; g = q * 2.39996; huong.append(V((sqrt(1 - z * z) * cos(g), sqrt(1 - z * z) * sin(g) * .5, z)))
            s.phao.append((hat, huong))
        s.tat = [s.dui, *s.dua, s.ghe, s.xe, s.vali, *[h for c, _ in s.phao for h in c]]     # vật động: tự giấu trước mỗi khung

    def bung(s, k, tam_, t, to_=1.6):
        """Chùm pháo k nổ ở tam_ được t giây."""
        if not 0 < t < 1.7:
            return
        hat, huong = s.phao[k]
        for q, (h, d) in enumerate(zip(hat, huong)):
            R = to_ * (1 - math.exp(-3.2 * t)) * (1 if q % 2 else .62)
            hien(h); h.location = V(tam_) + d * R + V((0, 0, -.35 * t * t)); h.scale = (max(.05, 1 - t / 1.7),) * 3

    def gap(s, a, b):
        """Đôi đũa từ tay a tới đầu gắp b."""
        for i, o in enumerate(s.dua):
            hien(o); e = V((.012 * (-1) ** i, 0, 0)); o.location = V(b) + e * .5
            o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(a) + e - V(b)).to_track_quat("Z", "Y")
