"""Gộp ket-qua/ thành bang-ket-qua.md. Chỉ cần Python 3."""
import json, sys
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8"); CA = json.loads((O / "cau-hoi.json").read_text(encoding="utf-8"))
BAN = [("haiku", "v0"), ("haiku", "v1"), ("haiku", "v4"), ("sonnet", "v1"), ("sonnet", "v4")]; TEN = {"haiku": "Haiku", "sonnet": "Sonnet"}
kq = {}
for f in (O / "ket-qua").glob("*.json"):
    m, b, *bo, _ = f.stem.split("-")
    for x in json.loads(f.read_text(encoding="utf-8")): assert not x["hong"], f; kq.setdefault((m, b, x["id"]), []).append(x["goi"])
dem = lambda v: f"{sum(v)}/{len(v)}" if v else "–"
def cot(k, bo, nhom, dung): return dem([dung(c, g) for c in CA if c["bo"] == bo and c["nhom"] in nhom for g in kq.get((*k, c["id"]), [])])
goi = lambda c, g: g == "kiem-phim"; im = lambda c, g: g != "kiem-phim"; trung = lambda c, g: g == c["skill"]
dau = lambda *t: ["| " + " | ".join(t) + " |", "|" + "---|" * len(t)]
hang = lambda ten, *a: f"| {ten} | " + " | ".join(cot(k, *a) for k in BAN) + " |"
dong = ["# Kết quả", "", "`cham.py` ghi ra, không sửa tay. Mỗi câu là một phiên agent mới, có đủ 6 skill của xưởng.", "", "v0: mô tả cụt \"Kiểm phim.\" v1: mô tả đang dùng trước bài này. v4: mô tả cuối. (v2 và v3 là bản trung gian, xem README.)", ""]
for bo, ten in (("giu_rieng", "Bộ giữ riêng, chỉ chạy sau khi chốt mô tả"), ("chinh", "Bộ chỉnh, được nhìn khi sửa mô tả"), ("bay", "Bộ gài bẫy, nhắc tới phim nhưng không nhờ kiểm")):
    dong += [f"## {ten}", "", *dau("Đo gì", *[f"{TEN[m]}, {b}" for m, b in BAN])]
    dong += [hang("Kích hoạt khi nên", bo, ["nen"], goi), hang("Im lặng với câu lý thuyết", bo, ["ly_thuyet"], im), hang("Im lặng với câu không liên quan", bo, ["khong_lien_quan"], im), hang("Nhường đúng skill gần giống", bo, ["gan_giong"], trung), ""] if bo != "bay" else [hang("Im lặng", bo, ["bay"], im), ""]
dong += ["## Danh sách câu hỏi đã thử", "", "Mỗi ô: số lượt `kiem-phim` được gọi. Dấu ✗ là có lượt sai.", "", *dau("Câu", "Câu hỏi", "Kiểu", "Phải gọi", *[f"{TEN[m]}, {b}" for m, b in BAN])]
for c in CA:
    o = []
    for k in BAN:
        g = kq.get((*k, c["id"]), []); khac = sorted({x for x in g if x and x != "kiem-phim"}); sai = any(x != "kiem-phim" for x in g) if c["nhom"] == "nen" else any(x == "kiem-phim" for x in g) or c["nhom"] == "gan_giong" and any(x != c["skill"] for x in g)
        o.append((dem([x == "kiem-phim" for x in g]) + (" (" + ", ".join(khac) + ")" if khac else "") + (" ✗" if sai else "")) if g else "–")
    dong.append(f"| {c['id']} | {c['cau']} | {c['kieu']} | {'`' + c['skill'] + '`' if c['skill'] else 'không gọi'} | " + " | ".join(o) + " |")
(O / "bang-ket-qua.md").write_text("\n".join(dong) + "\n", encoding="utf-8"); print("\n".join(dong[:32]))
