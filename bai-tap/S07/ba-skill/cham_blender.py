"""Chạy trong Blender: chạy cảnh C2 agent viết rồi đo, không nhìn mã. blender -b --factory-startup -P cham_blender.py -- <canh.py> <nhân vật: ba|mun> <ra.json>"""
import bpy, importlib.util, json, math, os, sys, traceback
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
tep, ai, ra = sys.argv[sys.argv.index("--") + 1:]; kq = {"chay": False}


def con(o): return [o, *o.children_recursive]
def hinh(o): return [x for x in con(o) if x.type == "MESH" and not x.hide_render]


try:
    sys.path.insert(0, os.path.dirname(tep)); sp = importlib.util.spec_from_file_location("canh", tep); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    p = m.Tap(384, 4); kq["dai"] = p.DAI.get("C2"); kq["khung"] = []
    for t in (0, 1, 1.9):
        p.xoa(); p.C2(t); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); g = getattr(p, ai).g; ds = hinh(g); ten = {x.name for x in con(g)}; k = {"giay": t, "co_mat": bool(ds), "may": [round(x, 2) for x in p.may.location]}
        if ds:
            goc = [x.evaluated_get(dg).matrix_world @ V(c) for x in ds for c in x.evaluated_get(dg).bound_box]; lo, hi = V([min(c[i] for c in goc) for i in range(3)]), V([max(c[i] for c in goc) for i in range(3)]); dau = V((g.matrix_world.translation.x, g.matrix_world.translation.y, lo.z + (hi.z - lo.z) * (.80 if ai == "ba" else .72)))
            u = world_to_camera_view(p.c, p.may, dau); huong = p.may.matrix_world.translation - dau; truoc = g.matrix_world.to_3x3() @ V((0, -1, 0)); huong.z = truoc.z = 0
            k |= {"trong_khung": .04 < u.x < .96 and .04 < u.y < .96 and u.z > 0, "quay_mat": round(huong.normalized().dot(truoc.normalized()), 2)}
            an = [(o, o.hide_viewport) for o in bpy.data.objects]                       # tia dò theo cờ hiển thị, nên chép cờ khi quay sang
            for o in bpy.data.objects: o.hide_viewport = o.hide_render
            bpy.context.view_layer.update(); mt = p.may.matrix_world.translation; dg = bpy.context.evaluated_depsgraph_get(); trung = p.c.ray_cast(dg, mt, (dau - mt).normalized()); k["bi_chan_boi"] = None if trung[0] and trung[4].name in ten else (trung[4].name if trung[0] else "không trúng gì")
            for o, c in an: o.hide_viewport = c
        k["trang"] = bool(hinh(p.nha.trang)) if p.nha.trang.type != "MESH" else not p.nha.trang.hide_render; kq["khung"].append(k)
    p.xoa(); p.C2(0); f = ra + ".png"; p.c.render.filepath = f; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f); px = i.pixels[:]; n = len(px) // 4; kq["sang"] = round(sum(.2126 * px[4 * j] + .7152 * px[4 * j + 1] + .0722 * px[4 * j + 2] for j in range(0, n, 7)) / (n // 7), 3); kq["chay"] = True
except Exception: kq["loi"] = traceback.format_exc()[-500:]
json.dump(kq, open(ra, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
