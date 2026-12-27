"""Kho hình khối dùng chung: vật liệu, căn nhà, Mun, bà Sáu, Thần Chết trưởng, đồ vật. Chạy trong Blender 5.2.
Mọi nhân vật nhìn về phía -y của chính nó. Đơn vị mét."""
import bpy, math, random
from math import sin, cos, pi, sqrt
from mathutils import Vector as V, Euler, Quaternion, Matrix

VL = {}


def rgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]


def vl(ten, mau, nham=.8, sang=0, san=0, nhan=0, nhan2=.3, mau2=None, kieu=None, kim=0, sss=0):
    """Vật liệu. san: cỡ hạt sần; nhan: độ gồ; kieu: go | soi | hoa | len."""
    if ten in VL:
        return VL[ten]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = rgb(mau)
    b.inputs["Roughness"].default_value = nham
    b.inputs["Metallic"].default_value = kim
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (.03, .012, .008)
    if sang:
        b.inputs["Emission Color"].default_value = rgb(mau)
        b.inputs["Emission Strength"].default_value = sang
    tc = n.new("ShaderNodeTexCoord")
    if kieu in ("len", "da"):
        b.inputs["Sheen Weight"].default_value = .22 if kieu == "len" else 0
    if san:
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = san
        t.inputs["Detail"].default_value = 4
        l.new(tc.outputs["Object"], t.inputs["Vector"])
        bp = n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = nhan
        bp.inputs["Distance"].default_value = .01
        l.new(t.outputs[0], bp.inputs["Height"])
        l.new(bp.outputs[0], b.inputs["Normal"])
    if mau2:
        r = n.new("ShaderNodeValToRGB")
        if kieu == "go":
            mp = n.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (9, 9, .9)
            t2 = n.new("ShaderNodeTexNoise")
            t2.inputs["Scale"].default_value = 3
            t2.inputs["Detail"].default_value = 6
            l.new(tc.outputs["Object"], mp.inputs["Vector"])
            l.new(mp.outputs[0], t2.inputs["Vector"])
            l.new(t2.outputs[0], r.inputs[0])
            r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .65
        elif kieu == "hoa":
            t2 = n.new("ShaderNodeTexVoronoi")
            t2.inputs["Scale"].default_value = 17
            l.new(tc.outputs["Object"], t2.inputs["Vector"])
            l.new(t2.outputs["Distance"], r.inputs[0])
            r.color_ramp.interpolation = "CONSTANT"
            r.color_ramp.elements[1].position = .3
        elif kieu == "len":
            t2 = n.new("ShaderNodeTexWave")
            t2.bands_direction = "Z"
            t2.inputs["Scale"].default_value = nhan2
            l.new(tc.outputs["Object"], t2.inputs["Vector"])
            l.new(t2.outputs[0], r.inputs[0])
        else:
            t2 = n.new("ShaderNodeTexNoise")
            t2.inputs["Scale"].default_value = 2.2
            t2.inputs["Detail"].default_value = 5
            l.new(tc.outputs["Object"], t2.inputs["Vector"])
            l.new(t2.outputs[0], r.inputs[0])
            r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .7
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = rgb(mau), rgb(mau2)
        l.new(r.outputs[0], b.inputs["Base Color"])
    VL[ten] = m
    return m


def vl_khoi(ten, mau, manh):
    """Đốm khói mềm: trong suốt dần ra rìa."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, mx, tr, em = [n.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission")]
    em.inputs[0].default_value = rgb(mau)
    tc, g, mt, nz, mu = [n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexGradient", "ShaderNodeMath", "ShaderNodeTexNoise", "ShaderNodeMath")]
    g.gradient_type = "QUADRATIC_SPHERE"
    nz.inputs["Scale"].default_value = 2.5
    mt.operation = mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = manh
    l.new(tc.outputs["Object"], g.inputs[0])
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    l.new(g.outputs[1], mt.inputs[0])
    l.new(nz.outputs[0], mt.inputs[1])
    l.new(mt.outputs[0], mu.inputs[0])
    l.new(mu.outputs[0], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], o.inputs[0])
    return m


def vl_anh(ten, tep):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(tep)
    d = n.new("ShaderNodeMix")                     # nút "do": kéo lên 1 thì tờ giấy nhuộm đỏ
    d.name, d.data_type, d.blend_type = "do", "RGBA", "MULTIPLY"
    d.inputs[0].default_value, d.inputs[7].default_value = 0, rgb("#700200")
    l.new(t.outputs[0], d.inputs[6])
    l.new(d.outputs[2], b.inputs["Base Color"])
    l.new(d.outputs[2], b.inputs["Emission Color"])
    b.name = "nen"
    b.inputs["Emission Strength"].default_value = .25
    return m


# ---------- khối ----------
def rong(ten, cha=None, vt=(0, 0, 0)):
    o = bpy.data.objects.new(ten, None)
    bpy.context.collection.objects.link(o)
    o.location, o.parent = vt, cha
    return o


def luoi(ten, dinh, mat, m, cha=None, vt=(0, 0, 0), muot=True, lam_min=0, vat=0):
    d = bpy.data.meshes.new(ten)
    d.from_pydata([tuple(p) for p in dinh], [], mat)
    d.materials.append(m)
    if muot:
        d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    o = bpy.data.objects.new(ten, d)
    bpy.context.collection.objects.link(o)
    o.location, o.parent = vt, cha
    if vat:
        x = o.modifiers.new("vat", "BEVEL")
        x.width, x.segments = vat, 3
        d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
        w = o.modifiers.new("wn", "WEIGHTED_NORMAL")
        w.keep_sharp = False
    if lam_min:
        x = o.modifiers.new("min", "SUBSURF")
        x.levels = x.render_levels = lam_min
    return o


def cau(ten, r, m, cha=None, vt=(0, 0, 0), co=(1, 1, 1), bien=None, a=40, b=24, giu=None):
    """Cầu. bien(p) đổi chỗ đỉnh; giu(p) sai thì bỏ đỉnh."""
    dinh, mat = [V((0, 0, r))], []
    for i in range(1, b):
        for j in range(a):
            f, g = pi * i / b, 2 * pi * j / a
            dinh.append(V((r * sin(f) * cos(g), r * sin(f) * sin(g), r * cos(f))))
    dinh.append(V((0, 0, -r)))
    k = lambda i, j: 1 + (i - 1) * a + j % a
    for j in range(a):
        mat.append((0, k(1, j), k(1, j + 1)))
        mat.append((len(dinh) - 1, k(b - 1, j + 1), k(b - 1, j)))
        for i in range(1, b - 1):
            mat.append((k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)))
    if giu:
        mat = [f for f in mat if all(giu(dinh[i]) for i in f)]
    if bien:
        dinh = [bien(p) for p in dinh]
    o = luoi(ten, dinh, mat, m, cha, vt)
    o.scale = co
    return o


def tien(ten, ho_so, m, cha=None, vt=(0, 0, 0), a=56, nep=0, so_nep=9, bep=1, day=False, lam_min=1, kin=False):
    """Tiện tròn theo [(bán kính, cao)]; nep: vải gợn, mạnh dần xuống gấu."""
    dinh, mat, zt = [], [], max(z for _, z in ho_so)
    for r, z in ho_so:
        for j in range(a):
            g = 2 * pi * j / a
            q = r * (1 + nep * max(0, 1 - z / (zt or 1)) ** 1.3 * (sin(so_nep * g) + .5 * sin((so_nep * 2 - 3) * g + 1)))
            dinh.append((q * cos(g), q * sin(g) * bep, z + (.02 * nep * 5 * sin(4 * g) if z == ho_so[0][1] and nep else 0)))
    for i in range(len(ho_so) - 1):
        for j in range(a):
            x, y = i * a + j, i * a + (j + 1) % a
            mat.append((x, y, y + a, x + a))
    if day:
        mat.append(tuple(range(a))[::-1])
    if kin:
        mat.append(tuple(range((len(ho_so) - 1) * a, len(ho_so) * a)))
    return luoi(ten, dinh, mat, m, cha, vt, lam_min=lam_min)


def ong(ten, ds, m, cha=None, a=14, kin=True):
    """Ống theo điểm [(x, y, z, bán kính)]."""
    p = [V(d[:3]) for d in ds]
    dinh, mat = [], []
    truoc = None
    for i, d in enumerate(ds):
        t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        if truoc is None:
            u = t.orthogonal().normalized()
        else:
            u = (truoc - t * truoc.dot(t)).normalized()
        truoc = u
        w = t.cross(u)
        for j in range(a):
            g = 2 * pi * j / a
            dinh.append(p[i] + (u * cos(g) + w * sin(g)) * d[3])
    for i in range(len(ds) - 1):
        for j in range(a):
            x, y = i * a + j, i * a + (j + 1) % a
            mat.append((x, y, y + a, x + a))
    if kin:
        mat += [tuple(range(a))[::-1], tuple(range((len(ds) - 1) * a, len(ds) * a))]
    return luoi(ten, dinh, mat, m, cha)


def cung(fn, n, r):
    return [(*fn(i / (n - 1)), r(i / (n - 1)) if callable(r) else r) for i in range(n)]


def hop(ten, co, m, cha=None, vt=(0, 0, 0), vat=.012, xoay=None):
    x, y, z = [c / 2 for c in co]
    d = [(i, j, k) for i in (-x, x) for j in (-y, y) for k in (-z, z)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = luoi(ten, d, f, m, cha, vt, vat=vat, muot=False)
    if xoay:
        o.rotation_euler = xoay
    return o


def vong(ten, R, r, m, cha=None, vt=(0, 0, 0), xoay=(0, 0, 0), co=(1, 1, 1), a=48, b=12):
    d, f = [], []
    for i in range(a):
        for j in range(b):
            g, h = 2 * pi * i / a, 2 * pi * j / b
            d.append(((R + r * cos(h)) * cos(g), (R + r * cos(h)) * sin(g), r * sin(h)))
            f.append((i * b + j, (i + 1) % a * b + j, (i + 1) % a * b + (j + 1) % b, i * b + (j + 1) % b))
    o = luoi(ten, d, f, m, cha, vt)
    o.rotation_euler, o.scale = xoay, co
    return o


def que(ten, r1, r2, m, cha=None, a=20):
    """Đoạn chi dài 1 m theo z, đặt bằng noi()."""
    return luoi(ten, [(r * cos(2 * pi * j / a), r * sin(2 * pi * j / a), z) for r, z in ((r1, 0), ((r1 + r2) / 2, .5), (r2, 1)) for j in range(a)],
                [(i * a + j, i * a + (j + 1) % a, (i + 1) * a + (j + 1) % a, (i + 1) * a + j) for i in range(2) for j in range(a)] + [tuple(range(2 * a, 3 * a))], m, cha)


def noi(o, a, b):
    a, b = V(a), V(b)
    o.location = a
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    o.scale = (1, 1, max(.001, (b - a).length))


# ---------- đồ nhỏ ----------
def mu_len(ten, cha=None, mau="#B3201C"):
    g = rong(ten, cha)
    m = vl("len" + mau, mau, .95, san=160, nhan=.6, kieu="len", mau2="#7E1414" if mau == "#B3201C" else None, nhan2=22)
    tien(ten + "_t", [(.104, .02), (.112, .05), (.104, .09), (.078, .128), (.04, .15), (.004, .156)], m, g, a=40, nep=0, lam_min=1)
    vong(ten + "_v", .106, .021, m, g, (0, 0, .018))
    cau(ten + "_b", .036, vl("bong", "#F3E7D2", 1, san=90, nhan=1), g, (0, 0, .178), bien=lambda p: p * (1 + .10 * sin(p.x * 300) * sin(p.y * 280) * sin(p.z * 310)))
    return g


def luoi_hai(ten, cao=1.15, cha=None, dai=.46, me=True):
    """Gốc ở chân cán, cán theo z, lưỡi chĩa về +x."""
    g = rong(ten, cha)
    ong(ten + "_c", cung(lambda u: (.03 * sin(u * 6.5), 0, u * cao), 14, .016), vl("can", "#6A4527", .7, kieu="go", mau2="#3C2513", san=30, nhan=.2), g)
    n, d, f = 18, [], []
    for i in range(n):
        u = i / (n - 1)
        x, z = dai * u, cao - .02 - .20 * u ** 2.0 * (dai / .46)
        day_ = .085 * (dai / .46) * (1 - u) ** .7 + .002
        khuyet = .012 if me and i in (6, 11) else 0
        for y in (-.006, .006):
            d += [(x, y, z), (x, y * .15, z - day_ + khuyet)]
    for i in range(n - 1):
        a = i * 4
        f += [(a, a + 4, a + 5, a + 1), (a + 2, a + 3, a + 7, a + 6), (a, a + 2, a + 6, a + 4), (a + 1, a + 5, a + 7, a + 3)]
    luoi(ten + "_l", d, f, vl("thep", "#AEB9C4", .28, kim=.9, san=12, nhan=.1), g, muot=False)
    vong(ten + "_d", .02, .008, vl("day", "#8A6B45", .9), g, (0, 0, cao - .05))
    return g


def to(ten, cha=None, chao=True, co=1):
    g = rong(ten, cha)
    tien(ten + "_s", [(.035, 0), (.04, .008), (.07, .03), (.095, .075), (.1, .09), (.094, .088), (.06, .035), (.002, .025)], vl("su", "#EEF0EC", .22), g, a=40)
    vong(ten + "_x", .0905, .0035, vl("xanh", "#2D5FA8", .3), g, (0, 0, .066))
    if chao:
        cau(ten + "_ch", .088, vl("chao", "#F5EBCB", .5, san=60, nhan=.5), g, (0, 0, .068), (1, 1, .12))
        for i in range(7):
            cau(f"{ten}_h{i}", .008, vl("hanh", "#4E9A3B", .6), g, (.05 * cos(i * 2.4) * (i % 3 + 1) / 3, .05 * sin(i * 2.4) * (i % 3 + 1) / 3, .079), (1, .6, .3), a=10, b=6)
    g.scale = (co,) * 3
    return g


# ---------- nhân vật ----------
class Mun:
    """Thần chết nhỏ. Tạo thêm bao nhiêu con cũng được: Mun("#3E7C8A") là con đội mũ xanh."""
    def __init__(s, mau_mu="#B3201C"):
        s.g = rong("mun")
        s.than = rong("mun_than", s.g)
        ao = vl("ni", "#1D1B26", .95, san=70, nhan=.55, kieu="len")
        ao2 = vl("ni2", "#2E2B38", .95, san=70, nhan=.55, kieu="len")
        den = vl("ho", "#000000", 1)
        den.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
        s.ao = tien("mun_ao", [(.245, .004), (.225, .05), (.19, .14), (.155, .24), (.125, .32), (.105, .37)], ao, s.than, nep=.13, so_nep=8)
        vong("mun_khan", .098, .034, ao2, s.than, (0, 0, .345), (0, 0, 0), (1, 1, .8))
        s.dau = rong("mun_dau", s.than, (0, 0, .36))

        def keo(p):
            # chóp mũ nhọn, ngả ra sau
            k = max(0, (V((0, .50, .866)).dot(p) / .16 - .55) / .45) ** 1.6
            return V((p.x * (1 - .45 * k), p.y + .15 * k, p.z + .055 * k))
        cau("mun_mu", .16, ao, s.dau, (0, 0, .11), (1.04, 1, 1.02), bien=keo)
        cau("mun_ho", .112, den, s.dau, (0, -.062, .10), (1, 1, 1.05))
        vong("mun_vien", .112, .020, ao2, s.dau, (0, -.118, .10), (pi / 2, 0, 0), (1, 1.06, 1))
        s.mat = [cau(f"mun_m{i}", .0235, vl("mat", "#FFE9B0", sang=7), s.dau, (i * .043, -.176, .100), (1, .35, 1.15), a=24, b=14) for i in (-1, 1)]
        s.tay = [(que(f"mun_t{i}", .045, .062, ao, s.than), cau(f"mun_b{i}", .038, vl("gang", "#4A4656", .95, san=120, nhan=.6), s.than, a=24, b=14)) for i in (-1, 1)]
        s.chan = [(que(f"mun_c{i}", .022, .02, vl("chan", "#17151C"), s.than), cau(f"mun_g{i}", .042, vl("ung", "#3A2C25", .6), s.than, co=(1, 1.35, .8), a=24, b=14)) for i in (-1, 1)]
        s.mu = mu_len("mun_mulen", s.dau, mau_mu)

    def dat(s, vt, huong=0, nghieng=0, nga=0, tay=((-.17, -.10, .24), (.17, -.10, .24)), chan=None, mat=(1, 1), dau=(0, 0, 0), mu=False, dan=1.0):
        s.g.location, s.g.rotation_euler = vt, (0, 0, huong)
        s.than.rotation_euler, s.than.scale = (nga, nghieng, 0), (1 / sqrt(dan), 1 / sqrt(dan), dan)
        s.dau.rotation_euler = dau
        for (i, (q, b)), h in zip(zip((-1, 1), s.tay), tay):
            noi(q, (i * .10, -.02, .315), h)
            b.location = V(h) + (V(h) - V((i * .10, -.02, .315))).normalized() * .018
        for i, (q, b) in zip((-1, 1), s.chan):
            c = V((i * .06, -.05, .02)) if chan is None else V(chan[(i + 1) // 2])
            noi(q, (i * .055, 0, .12), c)
            b.location = c + V((0, -.012, 0))
        for o in s.mat:
            o.scale = (mat[0], .35, 1.15 * mat[1])
        hien(s.mu, mu)
        if mu:
            s.mu.location, s.mu.rotation_euler = (.012, .02, .215), (-.10, .16, 0)


class Ba:
    """Người lớn dáng tròn. Mặc định là bà Sáu; đổi vai bằng tham số, xem NGUOI bên dưới.
    toc: bui | hoi (hói đỉnh) | ngan | xoan. rau: ria bạc. co: tỉ lệ cả người."""
    def __init__(s, vai="", ao=("#7C3A54", "#652B43"), quan=("#F2D7A0", "#2B3A5C"), toc="bui", mau_toc=("#D5D6DA", "#A9ABB4"), kinh=True, rau=False, nep=True, da_="#E3A983", co=1):
        s.co = co
        s.g = rong("ba")
        da = vl("da" + vai, da_, .55, sss=.25, san=25, nhan=.05)
        da2 = vl("da2", "#CF8F6B", .6)
        kieu_toc, toc = toc, vl("toc" + vai, mau_toc[0], .55, san=0, kieu="len", mau2=mau_toc[1], nhan2=30)
        len_ = vl("cardigan" + vai, ao[0], .95, san=110, nhan=.5, kieu="len", mau2=ao[1], nhan2=26)
        quan = vl("quan" + vai, quan[0], .9, kieu="hoa", mau2=quan[1])
        go = vl("guoc", "#7A4A28", .6)
        for i in (-1, 1):
            ong(f"ba_q{i}", [(i * .085, 0, .05, .088), (i * .085, 0, .2, .085), (i * .08, 0, .46, .1)], quan, s.g)
            hop(f"ba_gu{i}", (.085, .2, .035), go, s.g, (i * .085, -.035, .018), .012)
            cau(f"ba_ch{i}", .045, da, s.g, (i * .085, -.055, .052), (.85, 1.6, .6))
        s.than = rong("ba_than", s.g, (0, 0, .42))
        tien("ba_ao", [(.205, -.03), (.215, .04), (.225, .15), (.212, .28), (.185, .40), (.13, .50), (.07, .545), (.05, .57)], len_, s.than, nep=.02, so_nep=7, bep=.86)
        vong("ba_co", .072, .022, vl("co_ao", "#F0E4D0", .9), s.than, (0, -.012, .54), (-.25, 0, 0))
        for k in range(4):
            cau(f"ba_nut{k}", .013, vl("nut", "#E8D9B8", .4), s.than, (0, -.193 + .012 * abs(k - 1), .08 + .1 * k), (1, .5, 1), a=16, b=10)
        s.dau = rong("ba_dau", s.than, (0, -.03, .56))
        d = s.dau

        def ma(p):
            q = p.copy()
            if p.z < 0 and p.y < 0:
                q.x *= 1 + .16 * min(1, -p.z / .1) * (1 - min(1, max(0, -p.z - .08) / .1))
                q.y *= 1.03
            return q
        cau("ba_mat", .165, da, d, (0, -.02, .15), (1, .94, .98), bien=ma)
        tran = lambda p: not (p.y < -.03 and p.z < .098 - 2.2 * p.x ** 2) and p.z > -.09
        if kieu_toc == "hoi":
            cau("ba_toc", .172, toc, d, (0, -.004, .160), (1.03, 1, 1), a=200, b=120, giu=lambda p: p.y > -.045 and -.09 < p.z < .055)
        elif kieu_toc == "xoan":
            cau("ba_toc", .186, toc, d, (0, .004, .172), (1.06, 1, 1.02), a=160, b=100, giu=tran, bien=lambda p: p * (1 + .055 * sin(p.x * 75) * sin(p.y * 75) * sin(p.z * 75) + .03 * sin(p.x * 140) * sin(p.z * 130)))
        else:
            cau("ba_toc", .174, toc, d, (0, -.008, .165), (1.02, 1, 1), a=260, b=170, giu=tran)
        if kieu_toc == "ngan":
            for k in range(5):
                ong(f"ba_mai{k}", cung(lambda u, k=k: (-.085 + .045 * k + .03 * u, -.135 - .03 * u, .305 - .035 * u + .02 * sin(u * pi)), 7, lambda u: .024 * (1 - .75 * u)), toc, d, a=10)
        if kieu_toc == "bui":
            cau("ba_bui", .078, toc, d, (0, .115, .29), (1, .9, .9))
            vong("ba_day", .05, .012, vl("day_toc", "#C8322B", .8), d, (0, .085, .262), (.9, 0, 0))
        if rau:
            for i in (-1, 1):
                ong(f"ba_ria{i}", cung(lambda u, i=i: (i * (.004 + .070 * u), -.196 + .030 * u, .098 - .022 * u * u), 8, lambda u: .013 * (1 - .8 * u)), toc, d, a=10)
        for i in (-1, 1):
            cau(f"ba_tai{i}", .036, da, d, (i * .168, .0, .145), (.5, .8, 1.15), a=20, b=12)
            cau(f"ba_ma{i}", .05, vl("hong", "#E2876F", .6, sss=.2), d, (i * .092, -.138, .102), (1, .55, .8), a=24, b=14)
            if kinh:
                vong(f"ba_k{i}", .047, .0042, vl("gong", "#C9A14A", .3, kim=.9), d, (i * .062, -.182, .168), (pi / 2, 0, i * .22), a=36, b=8)
            ong(f"ba_may{i}", cung(lambda u, i=i: (i * (.028 + .066 * u), -.174 + .034 * u, .243 - .020 * u + .012 * sin(u * pi)), 8, lambda u: .009 * (1 - .5 * u)), toc, d, a=8)
            if nep:
                ong(f"ba_nep{i}", cung(lambda u, i=i: (i * (.045 + .035 * sin(u * pi * .8)), -.176 + .028 * u, .108 - .045 * u), 8, .0017), da2, d, a=6)
        if kinh:
            ong("ba_cau", cung(lambda u: (-.016 + .032 * u, -.192, .172 + .006 * sin(u * pi)), 5, .0035), VL["gong"], d, a=6)
        cau("ba_mui", .031, da, d, (0, -.186, .125), (1.1, .85, .9), a=24, b=14)
        s.mat = [cau(f"ba_m{i}", .0185, vl("mat_ba", "#1B1210", .08), d, (i * .062, -.163, .165), (1, .55, 1.2), a=24, b=14) for i in (-1, 1)]
        s.lap = [cau(f"ba_l{i}", .0055, vl("lap_lanh", "#FFFFFF", sang=3), d, (i * .062 + .006, -.176, .173), a=10, b=8) for i in (-1, 1)]
        s.cuoi = ong("ba_cuoi", cung(lambda u: (-.048 + .096 * u, -.176 - .012 * sin(u * pi), .070 - .022 * sin(u * pi)), 12, .0042), vl("moi", "#8E3F38", .5), d, a=8)
        s.mieng = cau("ba_mieng", .03, vl("trong_mieng", "#3A0F12", .8), d, (0, -.170, .058), (1, .4, .5), a=24, b=12)
        s.tay = []
        for i in (-1, 1):
            s.tay.append((que(f"ba_t{i}", .062, .052, len_, s.g), que(f"ba_u{i}", .05, .047, len_, s.g), cau(f"ba_kh{i}", .052, len_, s.g, a=24, b=14),
                          cau(f"ba_vai{i}", .064, len_, s.g, a=24, b=14), cau(f"ba_tay{i}", .042, da, s.g, co=(1, .8, 1.15), a=24, b=14),
                          vong(f"ba_go{i}", .043, .011, VL["co_ao"], s.g)))

    def dat(s, vt, huong=0, cui=.10, dau=(0, 0, 0), tay=((-.2, -.16, .52), (.2, -.16, .52)), noi_=0, mat=1.0):
        s.g.location, s.g.rotation_euler, s.g.scale = vt, (0, 0, huong), (s.co,) * 3
        s.than.rotation_euler, s.dau.rotation_euler = (cui, 0, 0), dau
        R = Euler((cui, 0, 0)).to_matrix()
        for i, (t, u, kh, vai, bt, go), h in zip((-1, 1), s.tay, tay):
            v = V((0, 0, .42)) + R @ V((i * .165, 0, .42))
            h = V(h)
            L, l1 = (h - v).length, .32
            if L > 2 * l1 * .995:
                h = v + (h - v) * (2 * l1 * .995 / L)
                L = 2 * l1 * .995
            huo = (h - v).normalized()
            xuong = V((i * .7, .5, -1))
            xuong = (xuong - huo * xuong.dot(huo)).normalized()
            k = v + huo * L / 2 + xuong * sqrt(max(0, l1 ** 2 - (L / 2) ** 2))
            noi(t, v, k), noi(u, k, h)
            kh.location, vai.location = k, v
            bt.location = h + (h - k).normalized() * .03
            bt.rotation_mode = go.rotation_mode = "QUATERNION"
            bt.rotation_quaternion = go.rotation_quaternion = (h - k).to_track_quat("Z", "Y")
            go.location = h
        for o in s.mat:
            o.scale = (1, .55, 1.2 * mat)
        for o in s.lap:
            o.scale = (1, 1, max(.01, min(1, mat)))
        hien(s.mieng, noi_ > .05)
        s.mieng.scale = (.95 - .25 * noi_, .4, .18 + .75 * noi_)
        hien(s.cuoi, noi_ <= .05)


# vai dựng sẵn: Ba(**NGUOI["ong_tu"])
NGUOI = {
    "ong_tu": dict(vai="_tu", ao=("#5E7F6B", "#4B6857"), quan=("#4A3A30", "#4A3A30"), toc="hoi", mau_toc=("#ECECEC", "#C2C4C8"), kinh=False, rau=True),
    "con": dict(vai="_con", ao=("#A9C4E2", "#96B3D4"), quan=("#2A2F3D", "#2A2F3D"), toc="ngan", mau_toc=("#241C1A", "#17110F"), kinh=False, nep=False, da_="#DDA27B", co=1.16),
    "hang_xom": dict(vai="_hx", ao=("#E08A3C", "#C96F2B"), quan=("#F6D8C0", "#B5452F"), toc="xoan", mau_toc=("#5A4A48", "#40332F"), kinh=False),
}


def _vo(ten, ho_so, m, cha, ho=0, a=60, day_=.006):
    """Áo tiện tròn khoác ngoài, hở `ho` radian ở mặt trước (-y)."""
    d, f = [], []
    for r_, z in ho_so:
        for j in range(a + 1):
            g = -pi / 2 + ho / 2 + (2 * pi - ho) * j / a
            d.append((r_ * cos(g), r_ * sin(g), z))
    n = a + 1
    for i in range(len(ho_so) - 1):
        for j in range(a):
            f.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    o = luoi(ten, d, f, m, cha)
    x = o.modifiers.new("day", "SOLIDIFY")
    x.thickness, x.offset = day_, 1
    return o


def _doi_tay(mun, m, gang=None):
    for q, b in mun.tay:
        q.data.materials[0] = m
        if gang:
            b.data.materials[0] = gang


def mac_vest(mun):
    """Bộ vest rộng thùng thình của con trai, tròng ngoài áo choàng."""
    x, tr = vl("vest", "#2C4A78", .8, san=90, nhan=.3), vl("so_mi", "#F4F1E8", .8)
    do_ = vl("ca_vat", "#C8261B", .6)
    _vo("vest_sm", [(.196, .13), (.163, .235), (.136, .31), (.112, .365)], tr, mun.than)
    _vo("vest_a", [(.262, .075), (.222, .14), (.186, .235), (.160, .315), (.120, .372)], x, mun.than, ho=.85)
    for i in (-1, 1):
        cau(f"vest_vai{i}", .058, x, mun.than, (i * .128, 0, .318), (1.1, 1, .7), a=24, b=14)
        luoi(f"vest_ve{i}", [(i * .045, -.128, .362), (i * .100, -.112, .345), (i * .092, -.160, .262), (i * .058, -.196, .205)], [(0, 1, 2, 3)], vl("vest2", "#223B62", .7), mun.than, muot=False)
        cau(f"vest_nut{i}", .010, vl("nut_v", "#E8C45A", .3, kim=.8), mun.than, (i * .098, -.208, .15), (1, .5, 1), a=14, b=8)
    luoi("cavat", [(-.012, -.140, .338), (.012, -.140, .338), (.026, -.198, .175), (0, -.212, .148), (-.026, -.198, .175)], [(0, 4, 3, 2, 1)], do_, mun.than, muot=False)
    cau("cavat_n", .017, do_, mun.than, (0, -.140, .342), (1, .7, .8), a=16, b=10)
    _doi_tay(mun, x)


def mac_ao_dai(mun, mau="#E77BA0"):
    """Áo dài và khăn đóng cho thần chết giả làm con gái."""
    m, v = vl("aodai" + mau, mau, .6, san=60, nhan=.15), vl("vang_kim", "#E8C45A", .35, kim=.7)
    _vo("ad", [(.262, .03), (.232, .12), (.186, .235), (.150, .315), (.118, .375)], m, mun.than)
    for k in range(7):
        g = -pi / 2 + (-1) ** k * .16 * (k // 2 + 1) * .7
        z = .07 + .035 * k
        R = .262 - .42 * (z - .03) + .004
        cau(f"ad_h{k}", .017, v, mun.than, (R * cos(g), R * sin(g), z), (1, .4, 1), a=14, b=8)
    vong("ad_co", .110, .014, v, mun.than, (0, 0, .368))
    for k, (R, z, mm) in enumerate(((.118, .228, m), (.126, .252, v), (.130, .276, m), (.128, .300, m))):
        vong(f"man{k}", R, .019, mm, mun.dau, (0, .015, z - .02), (-.12, 0, 0), a=40)
    for i in (-1, 1):
        for k in (0, 1):
            ong(f"mi{i}{k}", [(i * (.058 + .012 * k), -.180, .118 - .004 * k, .0035), (i * (.078 + .014 * k), -.186, .134 - .012 * k, .0015)], vl("mi", "#FFE9B0", sang=5), mun.dau, a=6)
    _doi_tay(mun, m)


class Truong:
    """Hai dáng: đứng thẳng (bóng ngoài sân) và cúi qua cửa."""
    def __init__(s):
        ao = vl("nhung", "#2B2838", .85, san=40, nhan=.5, kieu="len")
        ao2 = vl("nhung2", "#3A3649", .85, san=40, nhan=.5, kieu="len")
        den, mat = VL["ho"], vl("mat_x", "#8FC4FF", sang=11)
        xuong = vl("xuong", "#E9DFC8", .6, san=30, nhan=.2)
        s.dung = rong("tr_dung")
        tien("tr_ao", [(.75, 0), (.66, .3), (.5, 1.1), (.42, 1.8), (.38, 2.2), (.22, 2.42)], ao, s.dung, nep=.09, so_nep=11)
        cau("tr_mu", .36, ao, s.dung, (0, 0, 2.62), (1, 1, 1.1), bien=lambda p: V((p.x * (1 - .5 * max(0, p.z)), p.y + .3 * max(0, p.z), p.z + .25 * max(0, p.z))))
        cau("tr_ho", .26, den, s.dung, (0, -.14, 2.58), (1, 1, 1.1))
        for i in (-1, 1):
            cau(f"tr_m{i}", .04, mat, s.dung, (i * .1, -.385, 2.6), (1.5, .3, .55), a=20, b=12)
        lh = luoi_hai("tr_lh", 3.0, s.dung, 1.15, False)
        lh.location, lh.scale = (.62, -.3, 0), (1, 2.5, 1)
        s.cui = rong("tr_cui")
        diem = [(0, 1.05, 0, .60), (0, 1.05, .5, .54), (0, .98, 1.1, .48), (0, .78, 1.55, .44), (0, .45, 1.80, .37), (0, .10, 1.84, .29), (0, -.08, 1.80, .24)]
        o = ong("tr_lung", diem, ao, s.cui, a=48)
        x = o.modifiers.new("m", "SUBSURF")
        x.levels = x.render_levels = 2
        s.dau = rong("tr_dau", s.cui, (0, -.22, 1.74))

        def keo(p):
            k = max(0, p.z / .3) * max(0, .3 + p.y / .3)
            return V((p.x * (1 - .25 * k), p.y + .16 * k, p.z + .05 * k))
        cau("tr_mu2", .30, ao, s.dau, (0, 0, 0), (1.03, 1, 1.05), bien=keo)
        cau("tr_ho2", .215, den, s.dau, (0, -.115, -.02), (1, 1, 1.06))
        vong("tr_vien", .214, .036, ao2, s.dau, (0, -.215, -.02), (pi / 2, 0, 0), (1, 1.06, 1))
        s.mat = [cau(f"tr_n{i}", .042, mat, s.dau, (i * .085, -.318, -.005), (1.25, .3, .8), a=24, b=14) for i in (-1, 1)]
        s.mu = mu_len("tr_mulen", s.dau)
        s.mu.location, s.mu.rotation_euler = (.03, -.03, .30), (.10, .14, 0)
        s.tay = []
        for i in (-1, 1):
            t = que(f"tr_t{i}", .13, .17, ao, s.cui, a=32)
            b = rong(f"tr_b{i}", s.cui)
            cau(f"tr_lt{i}", .055, xuong, b, co=(.8, 1, 1), a=20, b=12)
            for k in range(4):
                ong(f"tr_ng{i}{k}", [(i * -.01 + 0, -.02 + .022 * k - .02, .03 - .01 * k, .013), (-i * .05, -.045 + .024 * k, .02 - .012 * k, .014), (-i * .09, -.045 + .022 * k, -.012 * k, .011)], xuong, b, a=10)
            s.tay.append((t, b))
        s.to = to("tr_to", s.cui, chao=False, co=1.5)

    def dat_cui(s, vt, huong, to_vt, dau=(0, 0, 0), mat=1):
        s.cui.location, s.cui.rotation_euler = vt, (0, 0, huong)
        s.dau.rotation_euler = dau
        s.to.location = to_vt
        for i, (t, b) in zip((-1, 1), s.tay):
            h = V(to_vt) + V((i * .16, .0, .06))
            noi(t, (i * .22, .55, 1.45), h + V((i * .05, .10, .02)))
            b.location = h
        for o in s.mat:
            o.scale = (1.25, .3, .8 * mat)


def hien(o, co=True):
    o.hide_render = o.hide_viewport = not co
    for c in o.children_recursive:                 # vật có nhãn "rieng" chỉ hiện khi được gọi đích danh
        c.hide_render = c.hide_viewport = not co or "rieng" in c


def them_cuoi(n):
    """Gắn nụ cười híp mắt cho người lớn; bật bằng cuoi_to(n) SAU khi hien(n.g)."""
    d = n.dau
    pts = [(-.056 + .112 * k / 12, -.186 - .010 * sin(k / 12 * pi), .078 - .006 * sin(k / 12 * pi)) for k in range(13)]
    duoi = [(.056 * cos(pi * k / 12), -.184 - .016 * sin(pi * k / 12), .078 - .058 * sin(pi * k / 12)) for k in range(1, 12)]
    rang = pts + [(x * .92, y - .002, z - .016) for x, y, z in reversed(pts)]
    n.vui = [luoi("vui_m", pts + duoi, [tuple(range(24))[::-1]], vl("mieng_do", "#A3242A", .6, sang=.25), d, muot=False),
             luoi("vui_r", [(x, y - .003, z) for x, y, z in rang], [tuple(range(26))[::-1]], vl("rang", "#FFFDF6", .4, sang=.4), d, muot=False)]
    for i in (-1, 1):
        n.vui.append(ong(f"vui_{i}", cung(lambda u, i=i: (i * .062 - .030 + .060 * u, -.182 + .006 * abs(u - .5), .150 + .026 * sin(u * pi)), 9, .0055), VL["mat_ba"], d, a=8))
    for o in n.vui:
        o["rieng"] = 1
        hien(o, False)


def cuoi_to(n, k=1):
    for o in n.vui:
        hien(o)
    for o in (*n.mat, *n.lap, n.mieng, n.cuoi):
        hien(o, False)
    for o in n.vui[:2]:
        o.scale = (1, 1, 1)
    n.vui[0].scale, n.vui[0].location = (1, 1, .55 + .45 * k), (0, 0, .078 * (.45 - .45 * k))


# ---------- căn nhà ----------
class Nha:
    def __init__(s, anh_giay):
        r = random.Random(4)
        go = vl("go", "#7B4A2A", .65, kieu="go", mau2="#54301A", san=25, nhan=.25)
        go2 = vl("go2", "#9A673C", .6, kieu="go", mau2="#74492A", san=25, nhan=.25)
        cuago = vl("cua", "#3F6E68", .6, kieu="go", mau2="#2D524E", san=25, nhan=.35)
        tuong = vl("tuong", "#E8D6B0", .95, mau2="#D9C296", san=18, nhan=.25)
        chan = vl("chan_t", "#5E8F83", .9, mau2="#4C7B71", san=18, nhan=.2)
        ngoai = vl("ngoai", "#8E97A8", .95, mau2="#6C7689", san=10, nhan=.5)
        # sàn ván
        for k in range(16):
            hop(f"san{k}", (.27, 4.4, .05), go2 if k % 3 else go, None, (-2.1 + k * .28, 2.05, -.025), .008)
        # tường có cửa rộng 1,1 cao 2,2
        for ten, co, vt in (("tl", (1.65, .14, 2.9), (-1.375, 0, 1.45)), ("tp", (1.65, .14, 2.9), (1.375, 0, 1.45)), ("tt", (1.1, .14, .7), (0, 0, 2.55))):
            hop(ten, co, tuong, None, (vt[0], .035, vt[2]), .004)
            hop(ten + "n", (co[0], .1, co[2]), ngoai, None, (vt[0], -.075, vt[2]), .004)
        for i in (-1, 1):
            hop(f"chant{i}", (1.65, .02, .9), chan, None, (i * 1.375, .113, .45), .004)
            hop(f"khung{i}", (.11, .32, 2.25), go, None, (i * .575, -.02, 1.125), .015)
        hop("khungt", (1.26, .32, .12), go, None, (0, -.02, 2.24), .015)
        hop("bac", (1.35, .4, .09), vl("da_bac", "#777E8C", .9, san=14, nhan=.6), None, (0, -.27, -.03), .02)
        hop("tuong_sau", (4.4, .1, 2.9), tuong, None, (0, 4.15, 1.45), .004)
        hop("chan_sau", (4.4, .02, .9), chan, None, (0, 4.09, .45), .004)
        for i in (-1, 1):
            hop(f"tuong_b{i}", (.1, 4.4, 2.9), tuong, None, (i * 2.15, 2.05, 1.45), .004)
            hop(f"chan_b{i}", (.02, 4.4, .9), chan, None, (i * 2.09, 2.05, .45), .004)
        hop("tran", (4.6, 4.6, .1), go, None, (0, 2.05, 2.95), .004)
        for y in (1.0, 2.2, 3.4):
            hop(f"xa{y}", (4.4, .14, .16), go, None, (0, y, 2.82), .02)
        # cánh cửa: bản lề trái (nhìn từ ngoài), mở vào trong
        s.cua = rong("cua_g", None, (-.52, .0, 0))
        for k in range(5):
            hop(f"cv{k}", (.205, .055, 2.14), cuago, s.cua, (.105 + k * .208, 0, 1.09), .012)
        for z in (.35, 1.75):
            for y in (-.04, .04):
                hop(f"cn{z}{y}", (.98, .03, .12), cuago, s.cua, (.52, y, z), .01)
        for y in (-.055, .055):
            vong(f"tn{y}", .045, .010, vl("dong", "#B98A3C", .35, kim=.9), s.cua, (.93, y * 1.2, 1.02), (pi / 2, 0, 0))
        # bàn, ghế cao, đồ bếp
        s.ban = rong("ban", None, (-.55, 2.05, 0))
        hop("mat_ban", (1.15, .62, .05), go2, s.ban, (0, 0, .70), .018)
        for i in (-1, 1):
            for j in (-1, 1):
                hop(f"cb{i}{j}", (.055, .055, .68), go2, s.ban, (i * .5, j * .24, .34), .01)
        s.ghe = rong("ghe", None, (-.55, 2.52, 0))
        hop("mat_ghe", (.36, .34, .04), go, s.ghe, (0, 0, .62), .015)
        for i in (-1, 1):
            for j in (-1, 1):
                hop(f"cg{i}{j}", (.035, .035, .62), go, s.ghe, (i * .15, j * .14, .30), .008)
            hop(f"lg{i}", (.035, .035, .5), go, s.ghe, (i * .15, .155, .88), .008)
        hop("lg", (.33, .025, .12), go, s.ghe, (0, .155, 1.05), .01)
        ke = rong("ke", None, (-1.35, 3.95, 0))
        for z in (1.35, 1.75):
            hop(f"ke{z}", (1.0, .24, .035), go, ke, (0, 0, z), .008)
        for k in range(6):
            o = to(f"kb{k}", ke, False, .85)
            o.location = (-.36 + .145 * k, 0, 1.37 + (.0 if k % 2 else .0))
        for k, mau in enumerate(("#C2583A", "#3E7C8A", "#D9A441", "#6B8F4E")):
            tien(f"hu{k}", [(.055, 0), (.07, .02), (.072, .12), (.05, .16), (.05, .18), (.002, .185)], vl(f"hu{k}", mau, .35), ke, (-.36 + .22 * k, 0, 1.768), a=28, day=True)
        hop("bep", (1.1, .5, .8), vl("gach", "#A9583F", .85, mau2="#8A4330", san=20, nhan=.5), None, (-1.4, 3.8, .4), .02)
        s.noi_ = tien("noi", [(.15, 0), (.18, .03), (.185, .2), (.19, .21), (.175, .215), (.1, .24), (.002, .25)], vl("nhom", "#9AA3AB", .35, kim=.8), None, (-1.35, 3.72, .8), a=40, day=True)
        cau("nh", .022, go, None, (-1.35, 3.72, 1.065))
        # tủ: cạnh phải, tường sau
        s.tu = rong("tu", None, (.98, 3.78, 0))
        for ten, co, vt in (("s", (1.36, .03, 2.1), (0, .27, 1.08)), ("t", (.05, .56, 2.1), (-.68, 0, 1.08)), ("p", (.05, .56, 2.1), (.68, 0, 1.08)), ("n", (1.5, .64, .07), (0, 0, 2.15)), ("d", (1.42, .6, .07), (0, 0, .06))):
            hop("tu_" + ten, co, go if ten != "s" else vl("long_tu", "#3A2418", .9), s.tu, vt, .01)
        s.canh = []
        for i in (-1, 1):
            c = rong(f"canh{i}", s.tu, (i * .68, -.29, 0))
            hop(f"canh_v{i}", (.665, .035, 1.98), cuago, c, (-i * .335, 0, 1.10), .012)
            for z in (.62, 1.58):
                hop(f"canh_o{i}{z}", (.46, .02, .78), vl("cua2", "#4E837B", .6, kieu="go", mau2="#3A675F", san=25, nhan=.3), c, (-i * .335, -.022, z), .02)
            cau(f"canh_n{i}", .024, VL["dong"], c, (-i * .60, -.05, 1.02 if i > 0 else .62))
            s.canh.append(c)
        s.hai = []
        for k in range(11):
            cao = (1.75, 1.35, 1.6, 1.1, 1.8, 1.3, 1.65, 1.0, 1.5, 1.2, 1.7)[k]
            h = luoi_hai(f"th{k}", cao, s.tu, .30 + .10 * (k % 3) / 2, bool(k % 2))
            h.location = (-.58 + .112 * k, .16 - .17 * (k % 3) / 1.0 * .8, .12)
            mm = mu_len(f"thm{k}", h, ("#C8322B", "#D9A441", "#3E7C8A", "#6B8F4E", "#C46A8E")[k % 5])
            mm.location, mm.scale, mm.rotation_euler = (0, -.03, cao - .02), (.62,) * 3, (.12, .1 * (-1) ** k, 0)
            s.hai.append(h)
        # đồng hồ treo tường sau, kim quay quanh trục y
        s.dh = rong("dh", None, (-.27, 4.06, 1.80))
        tien("dh_v", [(.002, 0), (.25, 0), (.265, .03), (.25, .06), (.215, .06), (.21, .035), (.002, .034)], go, s.dh, a=56, day=True).rotation_euler = (pi / 2, 0, 0)
        mat_ = vl("dh_mat", "#F4E8CC", .6, sang=.25)
        cau("dh_m", .212, mat_, s.dh, (0, -.036, 0), (1, .02, 1))
        den_ = vl("dh_den", "#2A1A14", .6)
        for k in range(12):
            g = k * pi / 6
            hop(f"dh_{k}", (.014 if k % 3 else .024, .01, .03 if k % 3 else .05), den_ if k else vl("dh_do", "#C8261B", .6), s.dh, (.172 * sin(g), -.046, .172 * cos(g)), .002, (0, g, 0))
        s.kim = []
        for ten, dai_, r_ in (("gio", .11, .017), ("phut", .165, .011)):
            k = rong("kim_" + ten, s.dh, (0, -.055, 0))
            hop("kimv_" + ten, (r_ * 1.5, .01, dai_), den_, k, (0, 0, dai_ / 2 - .015), .003)
            s.kim.append(k)
        # trăng
        s.trang = cau("trang_tron", 2.3, vl("trang", "#FFF1CC", .9, sang=1.5, mau2="#E3CFA0", san=1.2, nhan=0), None, (.15, -13, 4.1), (1, .2, 1), a=64, b=40)
        # đèn treo
        s.den = rong("den", None, (-.55, 2.0, 2.75))
        ong("den_d", [(0, 0, 0, .006), (0, 0, -.72, .006)], VL["ho"], s.den, a=8)
        tien("den_c", [(.19, -.86), (.17, -.82), (.08, -.74), (.03, -.70), (.002, -.69)], vl("chup", "#B5452F", .4), s.den, a=40)
        cau("den_b", .05, vl("bong_den", "#FFD79A", sang=14), s.den, (0, 0, -.85))
        # ngoài sân
        dat_ = vl("dat", "#3C4658", .95, mau2="#2A3242", san=6, nhan=.6)
        hop("san_ngoai", (16, 9, .1), dat_, None, (0, -4.6, -.12), .01)
        for k in range(9):
            cau(f"da{k}", .24, VL["da_bac"], None, ((-1) ** k * .1 + r.uniform(-.05, .05), -.75 - k * .42, -.075), (1.25, .75, .18), a=20, b=12)
        la = vl("la", "#2F5E46", .7, mau2="#1F4434", san=8, nhan=.3)
        for i, x, y, k in ((0, -1.05, -.45, 1), (1, 1.05, -.5, 1.2), (2, 1.5, -.75, .8), (3, -1.6, -.7, .9)):
            tien(f"chau{i}", [(.11, 0), (.15, .2), (.165, .22), (.14, .21), (.002, .2)], VL["gach"], None, (x, y, -.07), a=28, day=True).scale = (k,) * 3
            for j in range(9):
                g = j * 2.4 + i
                ong(f"la{i}{j}", cung(lambda u, g=g, j=j: (x + k * .30 * u * cos(g), y + k * .30 * u * sin(g), .12 * k + k * (.45 + .1 * (j % 3)) * u - k * .30 * u * u), 8, lambda u: .003 + .026 * sin(min(1, u * 1.02) * pi)), la, a=6)
        for i in range(7):
            cau(f"bui{i}", .7, la, None, (-4.5 + i * 1.5, -8 + (i % 2), .1), (1.2, 1, .9 + .3 * (i % 3)), a=24, b=14, bien=lambda p: p * (1 + .10 * sin(p.x * 13) * sin(p.y * 11) * sin(p.z * 12)))
        # giấy
        s.giay = luoi("giay", [(-.115, 0, -.155), (.115, 0, -.155), (.115, 0, .155), (-.115, 0, .155)], [(0, 1, 2, 3)], vl_anh("giay", anh_giay), muot=False)
        uv = s.giay.data.uv_layers.new()
        for q, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            q.uv = c
        s.chao = to("chao")
        s.thia = rong("thia")
        ong("thia_c", [(0, 0, 0, .006), (0, 0, .13, .007)], VL["su"], s.thia, a=10)
        cau("thia_m", .024, VL["su"], s.thia, (0, 0, -.012), (1, .5, 1.2), a=20, b=12)
        cau("thia_ch", .018, VL["chao"], s.thia, (0, -.006, -.010), (1, .6, 1), a=16, b=10)
        k1, k2 = vl_khoi("khoi", "#FFF3DE", .34), vl_khoi("suong", "#8FA8D8", .35)
        f = [(0, 1, 2, 3)]
        o4 = lambda c: [(-c, 0, -c), (c, 0, -c), (c, 0, c), (-c, 0, c)]
        s.khoi = [luoi(f"khoi{i}", o4(1), f, k1, muot=False) for i in range(7)]
        s.suong = [luoi(f"suong{i}", o4(1), f, k2, muot=False) for i in range(6)]
