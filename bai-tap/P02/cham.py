"""Chấm mọi lượt trong ket-qua/ theo đáp án holdout, ghi so-sanh.md. Chỉ cần Python 3."""
import json, sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
doc = lambda f: [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()]
LOAI = {"hinh", "chuyen_dong", "noi_canh", "tieng", "chu", "gop_y", "chua_ro"}; MUC = {"nang", "vua", "nhe", "khong"}
ca = {c["id"]: c for c in doc(O / "holdout/holdout.jsonl")}
TEN = {"A": "A: không ví dụ", "B": "B: 3 ví dụ dễ", "C": "C: 5 ví dụ đa dạng",
       "D": "D: bỏ định nghĩa, không ví dụ", "E": "E: bỏ định nghĩa, 5 ví dụ của C"}


def doc_tra_loi(x, c):
    """(loai, muc) nếu trả lời dùng được ngay; None nếu sai định dạng hoặc bằng chứng không có trong báo lỗi."""
    try: d = json.loads(x["tra_loi"])
    except Exception: return None, "không phải JSON thuần"
    if not isinstance(d, dict) or set(d) != {"loai", "muc", "bang_chung"} or d["loai"] not in LOAI or d["muc"] not in MUC: return None, "sai trường hoặc nhãn"
    if not isinstance(d["bang_chung"], str) or not d["bang_chung"] or d["bang_chung"] not in c["bao_loi"]: return (d["loai"], d["muc"]), "bằng chứng không nguyên văn"
    return (d["loai"], d["muc"]), ""


dong, sai, hong = [], [], []
for b in TEN:
    luot = [{x["id"]: x for x in doc(f)} for f in sorted((O / "ket-qua").glob(f"{b}-*.jsonl"))]
    if not luot: continue
    n = len(ca) * len(luot); dem = Counter(); moi_luot = []
    kq = {i: [doc_tra_loi(l[i], c) for l in luot] for i, c in ca.items()}
    for i, c in ca.items():
        dung = (c["loai"], c["muc"])
        for nhan, loi in kq[i]:
            dem["dd"] += not loi; dem["loai"] += bool(nhan) and nhan[0] == dung[0]; dem["muc"] += bool(nhan) and nhan[1] == dung[1]; dem["ca"] += nhan == dung and not loi
            if loi: hong.append(f"{b} {i}: {loi}")
        nh = [k[0] for k in kq[i]]; dem["on"] += len(set(nh)) == 1 and nh[0] is not None; dem["vung"] += all(x == dung and not l for x, l in kq[i])
        if k := Counter(x for x in nh if x != dung): sai.append(f"| {b} | {i} | {'/'.join(dung)} | {', '.join(('/'.join(x) if x else 'không đọc được') + f' ({v} lần)' for x, v in k.items())} |")
    tung = [sum(kq[i][j][0] == (c["loai"], c["muc"]) and not kq[i][j][1] for i, c in ca.items()) for j in range(len(luot))]
    pt = lambda k: f"{dem[k]}/{n} ({100 * dem[k] / n:.0f}%)"
    dong.append(f"| {TEN[b]} | {pt('ca')} | {', '.join(map(str, tung))} | {pt('loai')} | {pt('muc')} | {pt('dd')} | {dem['on']}/{len(ca)} | {dem['vung']}/{len(ca)} |")
bao = "\n".join(["# So sánh các bản prompt", "", f"`cham.py` ghi ra, không sửa tay. {len(ca)} báo lỗi trong holdout, mỗi bản chạy nhiều lượt.", "",
 "| Bản | Đúng hoàn toàn | Từng lượt | Đúng loại | Đúng mức | Đúng định dạng | Ổn định | Đúng cả mọi lượt |", "|---|---|---|---|---|---|---|---|", *dong, "",
 "- **Đúng hoàn toàn:** đúng loại, đúng mức và bằng chứng chép nguyên văn.", "- **Ổn định:** số báo lỗi mà mọi lượt cho cùng loại và mức, kể cả khi cùng sai.", "",
 "## Câu phân loại sai", "", "| Bản | Câu | Đáp án | Mô hình trả lời |", "|---|---|---|---|", *sai, "", "## Trả lời hỏng định dạng", "", *([f"- {h}" for h in hong] or ["Không có."]), ""])
(O / "so-sanh.md").write_text(bao, encoding="utf-8"); print(bao)
