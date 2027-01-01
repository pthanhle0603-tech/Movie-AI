"""Token thật trước và sau khi dọn, đo theo CẶP: ở mỗi lượt của cùng một lần chạy, gửi cho Haiku cả bản đã dọn (dùng để chạy tiếp)
và bản chưa dọn (nạp hết quy ước, giữ nguyên hội thoại; câu trả lời bỏ đi, chỉ lấy số token). Hai số cùng lượt chỉ khác nhau ở việc dọn.
  python do_cap.py 2      (cần Claude Code; ghi nhat-ky/cap.jsonl và nhat-ky/cap.md)"""
import concurrent.futures as cf, json, sys
from do import HE, NAP_HET, O, mot
from mo_hinh import Haiku
from vong_lap import LoiGoi


def bo_trung(tin):
    """Bản chưa dọn đã nạp sẵn mọi quy ước ở lời hệ thống, nên kết quả doc_quy_uoc trong hội thoại chỉ còn một câu, không tính hai lần."""
    tin = json.loads(json.dumps(tin)); qu = {k["id"] for t in tin if isinstance(t["content"], list) for k in t["content"] if k["type"] == "tool_use" and k["name"] == "doc_quy_uoc"}
    for t in tin:
        for k in t["content"] if isinstance(t["content"], list) else []:
            if k["type"] == "tool_result" and k["tool_use_id"] in qu: k["content"] = "Đã có ở phần Quy ước."
    return tin


class Doi:
    """Bọc Haiku nhưng ghi kèm token của bản chưa dọn. Bên ngoài nó vẫn là một mô hình bình thường."""
    ten, nen = Haiku.ten, Haiku.nen
    def __init__(s): s.mh, s.doi, s.ex = Haiku(), Haiku(), cf.ThreadPoolExecutor(3); s.tho = []; s.goc = None
    def goi(s, he, tin, khai, ra, giay): f = s.ex.submit(s.mot_tho, bo_trung(s.goc()), khai); p = s.mh.goi(he, tin, khai, ra, giay); s.tho.append(f); return p      # chỉ ghép cặp khi lần gọi chính thành công
    def mot_tho(s, tin, khai):
        for _ in range(3):
            try: return s.doi.goi(HE + NAP_HET, tin, [k for k in khai if k["name"] != "doc_quy_uoc"], 2_000, 90)["vao_mot"]
            except LoiGoi: pass


def lan(i):
    m = Doi(); r = mot("don", i, m); return {**{k: r[k] for k in ("lan", "ket", "dat", "luot")}, "tung_luot": [{"luot": y["luot"], "truoc": v.result(), "sau": y["vao_that"]} for y, v in zip(r["tung_luot"], m.tho)]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with cf.ThreadPoolExecutor(4) as ex: ds = list(ex.map(lan, range(1, int(sys.argv[1]) + 1)))
    (O / "nhat-ky/cap.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ds), encoding="utf-8", newline="\n"); ra = []
    for r in ds:
        y = [x for x in r["tung_luot"] if x["truoc"] and x["sau"]]; a, b = sum(x["truoc"] for x in y), sum(x["sau"] for x in y)
        ra += [f"\nLần {r['lan']}: {r['luot']} lượt, {r['ket']}, đo được {len(y)} cặp. Cộng cả lần chạy: {a:,} → {b:,} token vào (giảm {1 - b / a:.0%}). Lượt cuối: {y[-1]['truoc']:,} → {y[-1]['sau']:,}.\n", "| Lượt | Trước khi dọn | Sau khi dọn |", "|---|---|---|", *(f"| {x['luot']} | {x['truoc']:,} | {x['sau']:,} |" for x in y)]
    (O / "nhat-ky/cap.md").write_text("Token vào thật của từng lượt, do Claude Code báo, đã gồm khoảng 1.700 token khung của nó.\n" + "\n".join(ra) + "\n", encoding="utf-8", newline="\n"); print("\n".join(x for x in ra if "Lần" in x))
