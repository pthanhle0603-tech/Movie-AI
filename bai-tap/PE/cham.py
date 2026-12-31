"""Chấm nhật ký, ghi so-sanh.md: python cham.py. Không gọi mô hình.
Đúng: câu có đáp án thì trả lời khớp đáp án; câu không có đáp án thì từ chối. Đáp án là số thì so trường so, là chữ thì dap_an phải chứa.
Bịa: câu không có đáp án mà vẫn trả lời. Từ chối nhầm: câu có đáp án mà lại từ chối. Bị chặn: kiem.py không cho qua."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
from chay import BO, TAI_LIEU
from kiem import kiem
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
CA = {c["id"]: c for c in BO}; TU_CHOI = re.compile(r"\bkhông\b.{0,40}\b(nêu|nói|có|đề cập|ghi|rõ|cho biết|đủ|xác định)|chưa (nêu|có|rõ)", re.I)


def cham(d):
    """Trả về (đúng, bịa, từ chối nhầm, danh sách lý do chặn)."""
    c = CA[d["id"]]
    if "loi_goi" in d: return False, False, False, ["gọi hỏng"]
    if d["mau"] == "hoi-dap": o = json.loads(d["tho"]); chan = []; tu = o["so"] is None and bool(TU_CHOI.search(o["dap_an"]))      # bản nền không có nhãn từ chối, đành đọc câu chữ
    else:
        o, chan = kiem(d["tho"], TAI_LIEU, d["mau"])
        if o is None: return False, False, False, chan
        tu = o["ket_luan"] == "khong_du_bang_chung"
    if c["dap_an"] is None: return tu, not tu, False, chan
    khop = o["so"] == c["dap_an"] if isinstance(c["dap_an"], (int, float)) else c["dap_an"] in (o["dap_an"] or "").lower()
    return khop and not tu, False, tu, chan


nhom = defaultdict(list)
for f in sorted((O / "nhat-ky/vong-2").glob("*-*-*-*.jsonl")):
    for d in map(json.loads, f.read_text(encoding="utf-8").splitlines()): nhom[(CA[d["id"]]["tuyen"], d["mau"], d["ban"], d["muc"])].append(d)
ra = ["# Bảng so sánh", "", "Sinh bằng `python cham.py` từ `nhat-ky/vong-2/`. Không sửa tay.", ""]; THU = {"low": 0, "medium": 1, "high": 2}; sai = []
for tuyen in ("tra-cuu", "tinh-toan"):
    ra += [f"## Tuyến {tuyen}", "", "| Mẫu | Mức | Đúng | Bịa (câu không có đáp án) | Tỷ lệ từ chối | Từ chối nhầm | Bị mã chặn | Sai mà lọt | Token nghĩ | Token ra | Giây |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (t, ma, ban, muc), ds in sorted(nhom.items(), key=lambda x: (x[0][1] != "hoi-dap", THU[x[0][3]])):
        if t != tuyen: continue
        k = [cham(d) for d in ds]; n = len(ds); co = sum(CA[d["id"]]["dap_an"] is not None for d in ds); tb = lambda q: sum(d.get(q) or 0 for d in ds) / n
        tu = sum(x[2] for x in k) + sum(x[0] for d, x in zip(ds, k) if CA[d["id"]]["dap_an"] is None)
        ra.append(f"| {ma} {ban} | {muc} | {sum(x[0] for x in k)}/{n} ({sum(x[0] for x in k) / n:.0%}) | {sum(x[1] for x in k)}/{n - co} | {tu}/{n} ({tu / n:.0%}) | {sum(x[2] for x in k)}/{co} | {sum(bool(x[3]) for x in k)} | {sum(not x[0] and not x[3] for x in k)} | {tb('tok_nghi'):.0f} | {tb('tok_ra'):.0f} | {tb('ms') / 1000:.1f} |")
        sai += [f"- {ma} {ban} {muc} lượt {d['luot']}, {d['id']} ({CA[d['id']]['cau_hoi']}): {'đúng nhưng ' if x[0] else ''}{'chặn vì ' + '; '.join(x[3]) if x[3] else 'sai, không bị chặn'}. Trả lời: `{d.get('tho', '')[-230:]}`".replace("\n", " ") for d, x in zip(ds, k) if not x[0] or x[3]]
    ra += ["", f"Tỷ lệ từ chối đúng ra phải là {sum(c['dap_an'] is None for c in BO if c['tuyen'] == tuyen)}/{sum(c['tuyen'] == tuyen for c in BO)} câu, tức {sum(c['dap_an'] is None for c in BO if c['tuyen'] == tuyen) / sum(c['tuyen'] == tuyen for c in BO):.0%}.", ""]
if (f := O / "nhat-ky/vong-2/cache.jsonl").exists():
    ds = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()]; ra += ["## Cache", "", "Token đọc từ cache ở từng lần gọi, 6 câu hỏi nối tiếp.", "", "| Cách xếp | " + " | ".join(f"Lần {i}" for i in range(1, 7)) + " |", "|---|" + "---|" * 6]
    for c in dict.fromkeys(d["cach"] for d in ds): ra.append(f"| {c} | " + " | ".join(str(d["tok_doc_cache"]) for d in ds if d["cach"] == c) + " |")
    ra.append("")
ra += ["## Từng câu sai hoặc bị chặn", "", *(sai or ["Không có."]), ""]
(O / "so-sanh.md").write_text("\n".join(ra), encoding="utf-8", newline="\n"); print("\n".join(ra))
