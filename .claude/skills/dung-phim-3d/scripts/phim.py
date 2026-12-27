"""Bộ khung dựng phim 3D dùng chung cho mọi tập. Xem SKILL.md."""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from do_vat import *

FPS = 24


def ss(a, b, t):
    x = max(0, min(1, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def tron(a, b, x):
    return tuple(p + (q - p) * x for p, q in zip(a, b))


def nay(a, t, manh=.12, nhanh=14, tat=5):
    """Lắc tắt dần từ giây a."""
    return 0 if t < a else manh * math.exp(-tat * (t - a)) * sin(nhanh * (t - a))


def nhay(t, *luc):
    """Chớp mắt."""
    k = 1.0
    for x in luc:
        k = min(k, min(1, abs(t - x) / .09))
    return max(.06, k)


class Phim:
    """Lớp gốc của mọi tập: máy quay, đèn, nhân vật, trạng thái gốc. Tập kế thừa rồi viết C0, C1... mỗi hàm nhận giây trong cảnh."""
    GIAY = ""        # ảnh tờ giấy đón người của tập
    DAI = {}         # cảnh -> số giây

    def __init__(s, cao, mau):
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        s.c = c = bpy.context.scene
        c.render.engine = "BLENDER_EEVEE"
        c.render.resolution_x, c.render.resolution_y, c.render.resolution_percentage = round(cao * 9 / 32) * 2, cao, 100
        c.eevee.taa_render_samples = mau
        c.eevee.use_raytracing = True
        c.eevee.use_shadows = True
        c.eevee.shadow_pool_size = "1024"            # mặc định 512 bị tràn ở cảnh nhiều đèn, bóng có thể mất
        c.view_settings.view_transform = "AgX"
        c.view_settings.look = "AgX - Punchy"
        c.view_settings.exposure = .55
        c.render.image_settings.file_format = "PNG"
        c.render.image_settings.compression = 15
        w = bpy.data.worlds.new("w")
        c.world = w
        w.use_nodes = True
        s.troi = w.node_tree.nodes["Background"]
        s.mun, s.ba, s.tr = Mun(), Ba(), Truong()
        s.nha = Nha(s.GIAY)
        s.lh = luoi_hai("lh")
        s.them = []      # vật riêng của tập; xoa() tự giấu trước mỗi khung
        s.dung_them()
        k = bpy.data.cameras.new("may")
        s.may = bpy.data.objects.new("may", k)
        c.collection.objects.link(s.may)
        c.camera = s.may
        k.sensor_fit, k.sensor_height, k.sensor_width = "VERTICAL", 36, 36
        k.clip_start, k.dof.use_dof = .03, True
        s.sang = {}
        for ten, loai, mau_, co in (("trang", "AREA", "#8FB4FF", 3), ("den", "POINT", "#FFB368", .10), ("phu", "AREA", "#FFD2A0", 1.6), ("vien", "AREA", "#7FA8FF", 1.2),
                                    ("khe", "AREA", "#FFB060", .9), ("nguoc", "SPOT", "#A9C8FF", .12), ("mat", "AREA", "#FFE3C4", .8), ("tu", "AREA", "#CFE0FF", .7), ("do", "AREA", "#FF2A14", .25)):
            d = bpy.data.lights.new(ten, loai)
            d.color = rgb(mau_)[:3]
            if loai == "AREA":
                d.size = co
            else:
                d.shadow_soft_size = co
            o = bpy.data.objects.new(ten, d)
            c.collection.objects.link(o)
            s.sang[ten] = o

    def dung_them(s):
        """Tập ghi đè để tạo thêm vật; nhớ bỏ vào s.them."""

    def den(s, ten, vt=None, nham=None, suc=0):
        o = s.sang[ten]
        o.data.energy = suc
        o.hide_render = suc <= 0
        if vt:
            o.location = vt
        if nham:
            o.rotation_euler = (V(nham) - V(vt or o.location)).to_track_quat("-Z", "Y").to_euler()

    def quay(s, vt, nham, goc=34, net=None, mo=2.8, lac=0):
        o = s.may
        o.location = vt
        q = (V(nham) - V(vt)).to_track_quat("-Z", "Y").to_euler()
        q.z += lac * .3
        q.x += lac
        o.rotation_euler = q
        o.data.angle = math.radians(goc)
        o.data.dof.focus_distance = (V(net or nham) - V(vt)).length
        o.data.dof.aperture_fstop = mo

    def hai(s, chan, dinh, xoay=0, co=1):
        """Đặt lưỡi hái: chân cán ở `chan`, ngả về phía `dinh`; xoay quanh cán."""
        d = V(dinh) - V(chan)
        s.lh.location, s.lh.scale = chan, (co,) * 3
        s.lh.rotation_mode = "QUATERNION"
        s.lh.rotation_quaternion = d.to_track_quat("Z", "X") @ Quaternion((0, 0, 1), xoay)

    def xoa(s):
        """Trạng thái gốc: giấu hết, tắt hết."""
        n = s.nha
        for o in (s.mun.g, s.ba.g, s.tr.dung, s.tr.cui, s.lh, n.giay, n.chao, n.thia, *n.khoi, *n.suong, *s.them):
            hien(o, False)
        for k in s.sang:
            s.den(k)
        n.cua.rotation_euler = (0, 0, 0)
        n.canh[0].rotation_euler = n.canh[1].rotation_euler = (0, 0, 0)
        n.den.rotation_euler = (0, 0, 0)
        for h in n.hai:
            h.rotation_euler = (0, 0, 0)
        for o in (n.ban, n.ghe):
            hien(o)
        hien(n.trang, False)
        s.gio(0)
        s.giay_do(0)
        s.troi.inputs[0].default_value = (.012, .022, .055, 1)
        s.troi.inputs[1].default_value = 1

    def gio(s, phut):
        """Kim đồng hồ: phút trước (âm) hoặc sau nửa đêm."""
        s.nha.kim[0].rotation_euler, s.nha.kim[1].rotation_euler = (0, phut / 60 * pi / 6, 0), (0, phut * pi / 30, 0)

    def giay_do(s, k):
        n = s.nha.giay.data.materials[0].node_tree.nodes
        n["do"].inputs[0].default_value = k
        n["nen"].inputs["Emission Strength"].default_value = .25 + .45 * k

    def khoi(s, vt, t, co=.10):
        for i, o in enumerate(s.nha.khoi):
            u = (t * .38 + i / 7) % 1
            hien(o, True)
            o.location = (vt[0] + .05 * sin(i * 2 + t * 1.3) * (1 + u), vt[1] - .02 + .006 * i, vt[2] + .02 + .26 * u)
            k = co * (.45 + 1.1 * u) * (1 if u < .7 else max(.02, (1 - u) / .3))
            o.scale = (k, k, k * 2.1)
            o.rotation_euler = (0, .25 * sin(i + t), 0)

    def suong(s, t, y=-1.0):
        for i, o in enumerate(s.nha.suong):
            hien(o, True)
            o.location = (((i * .9 + t * .16) % 3.4) - 1.7, y + .12 * i - .3, .10 + .04 * (i % 2))
            o.scale = (.9, 1, .22)

    def ngoai(s, khe=20):
        s.den("trang", (-2.6, -4.2, 4.2), (0, -.3, .5), 330)
        s.den("vien", (1.9, -.9, 1.7), (0, -.7, .4), 70)
        s.den("khe", (0, .7, .5), (0, -1.5, .1), khe)

    def trong(s, lac=0):
        s.nha.den.rotation_euler = (lac * .4, lac, 0)
        s.den("den", (-.55 + 1.0 * sin(-lac), 1.95, 1.80), None, 62)
        s.den("phu", (.3, .5, 2.55), (-.2, 2.6, .8), 34)
        s.den("vien", (1.9, 1.2, 2.2), (-.3, 2.5, .8), 16)

    @staticmethod
    def ve(p, vt, huong):
        """Điểm trong nhà → tọa độ riêng của nhân vật đứng ở vt, quay huong."""
        return Matrix.Rotation(-huong, 3, "Z") @ (V(p) - V(vt))

    def _ban(s, t, chao=True):
        s.trong()
        if chao:
            hien(s.nha.chao)
            s.nha.chao.location = (-.60, 1.98, .726)
            s.khoi((-.66, 1.92, .78), t, .075)


def chay(Tap):
    """Đặt ở cuối canh.py. Lệnh: blender -b --factory-startup -P canh.py -- <thư mục ra> <cao> <mẫu> C1@1.5 | C1 ...
    C1@1.5 là một khung ở giây 1.5; C1 là cả cảnh, khung nào có rồi thì bỏ qua."""
    ra, cao, mau, *viec = sys.argv[sys.argv.index("--") + 1:]
    p = Tap(int(cao), int(mau))
    os.makedirs(ra, exist_ok=True)
    for v in viec:
        ma, _, giay = v.partition("@")
        a = time.time()
        khung = [round(float(giay) * FPS)] if giay else range(round(p.DAI[ma] * FPS))
        for i in khung:
            dich = os.path.join(ra, f"{ma}-{i:04d}.png")
            if not giay and os.path.exists(dich):
                continue
            p.xoa()
            getattr(p, ma)(i / FPS)
            p.c.render.filepath = dich
            bpy.ops.render.render(write_still=True)
        print(f"XONG {v} {len(khung)} khung {time.time() - a:.1f} giây", flush=True)
