"""Mỗi loại lỗi là một ca đánh giá chạy lại được, không cần mô hình.
  python ca.py tao     loại nào gặp trong vet-that/ mà chưa có ca thì lấy vết ngắn nhất có lỗi đó làm ca
  python ca.py         chiếu lại mọi ca trên mã hiện tại; đỏ nếu một ca đổi kết quả, một loại đã gặp thật mà ca vẫn là ca viết tay, hoặc có lỗi chưa đặt tên
Tên tệp <loại>--<chữ>.json là ca thêm cho cùng loại: vết thật ngắn nhất có khi không đi qua nhánh xử lý, nên giữ thêm ca viết tay
Ca "that" chiếu lại đúng từng phản hồi mô hình đã ghi trong vết, tool và host thì chạy thật. Ca "dung_san" là lỗi chưa gặp thật, phản hồi do người viết."""
import json, shutil, sys, tempfile
from collections import defaultdict
from pathlib import Path
import chay_that as chay
from phan_loai import LOAI, phan_loai
from vet import O, doc
from vong_lap import LoiGoi
CA, THAT = O / "ca-danh-gia", O / "vet-that"


class Chieu:
    """Trả lại lần lượt các phản hồi đã ghi, và vặn đồng hồ tới đúng lúc lần gọi đó kết thúc."""
    def __init__(s, ten, phan): s.ten, s.nen, s.phan, s.i, s.t, s.xin = ten, 2_500, phan, 0, 0.0, []
    def goi(s, he, tin, khai, ra, giay):
        if s.i >= len(s.phan): raise LoiGoi("vòng lặp gọi mô hình nhiều hơn lúc ghi vết", tam_thoi=False)
        s.xin.append(ra); x = s.phan[s.i]; s.i += 1; s.t = max(s.t, x.get("het", s.t + 1)); p = json.loads(json.dumps(x))
        if "loi" in p: raise LoiGoi(p["loi"].removeprefix("LoiGoi: "), p.get("tam_thoi", True), p.get("token"))
        return {"stop_reason": p["stop_reason"], "content": p["content"], "vao": p.get("vao", 1000), "ra": p.get("ra", 50), "vao_mot": max(1, p.get("vao", 1000) // (p.get("goi_ngam", 0) + 1))}


def phan_tu(ds): return [{**{k: x[k] for k in ("stop_reason", "vao", "ra", "goi_ngam", "loi", "tam_thoi", "token") if k in x}, "content": x.get("noi_dung"), "het": (x["tu_ms"] + x["ms"]) / 1000} for x in ds if x["loai"] == "mo_hinh"]


def chieu(ca):
    """Trả {ket, ly_do, loai} khi chiếu lại ca này trên mã hiện tại."""
    if ca["nguon"] == "that": ds = doc(THAT / f"{ca['trace']}.jsonl"); kb, phan = ds[0]["kich_ban"], phan_tu(ds)
    else: kb, phan = ca["kich_ban"], ca["phan_hoi"]
    assert "<đã che" not in json.dumps([x["content"] for x in phan], ensure_ascii=False), "vết đã bị che, không chiếu lại được"
    m = Chieu("chiếu lại", phan)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        goc = chay.XuongCI.goi
        if ca.get("tool_nem"): chay.XuongCI.goi = lambda *a: (_ for _ in ()).throw(OSError("ổ đĩa rút ra giữa chừng"))
        if ca.get("ci_tra"): chay.XuongCI.goi = lambda *a: (ca["ci_tra"], False)
        try: _, k, tep = chay.mot(kb, t, m, lambda: m.t)
        finally: chay.XuongCI.goi = goc
        ds = doc(tep)
        if ca.get("dut_sau"): ds = ds[:ca["dut_sau"]]
        thua = len(phan) - m.i; return {"ket": k["ket"], "ly_do": k["ly_do"], "cho_ra_tung_luot": m.xin if len(set(m.xin)) > 1 else f"{len(m.xin)} lần, mỗi lần {m.xin[0]}", "loai": sorted({a for a, _ in phan_loai(ds)}), **({"phan_hoi_thua": thua} if thua else {})}


def gap_that():
    """{loại: [(số span của vết, trace, span bằng chứng, kịch bản)]} trong mọi vết thật."""
    g = defaultdict(list)
    for p in sorted(THAT.glob("*.jsonl")): ds = doc(p); [g[a].append((len(ds), p.stem, s, ds[0]["kich_ban"])) for a, s in phan_loai(ds)]
    return g


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); g = gap_that()
    if sys.argv[1:] == ["tao"]:
        for a, ds in g.items():
            if a == "khong_ro": continue
            f = CA / f"{a}.json"
            if f.exists() and json.loads(f.read_text(encoding="utf-8"))["nguon"] == "that": continue
            _, tr, sp, kb = min(ds); ca = {"loai": a, "nguon": "that", "trace": tr, "span": sp, "kich_ban": kb, **({"dut_sau": min(ds)[0]} if a == "dut_giua_chung" else {})}; f.write_text(json.dumps({**ca, "mong": chieu(ca)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print("thêm ca", a)
    that = lambda a: (CA / f"{a}.json").exists() and json.loads((CA / f"{a}.json").read_text(encoding="utf-8"))["nguon"] == "that"
    hong = [f"[THIẾU CA] {a}: đã gặp thật {len(ds)} lần nhưng chưa có ca từ vết thật; chạy: python ca.py tao" for a, ds in g.items() if a != "khong_ro" and not that(a)] + [f"[LỖI CHƯA CÓ TÊN] vết {tr[:8]}, span {sp}: người phải đọc, đặt tên và thêm luật" for _, tr, sp, _ in g.get("khong_ro", [])] + [f"[THIẾU CA] {a}: chưa có ca nào" for a in LOAI if not (CA / f"{a}.json").exists() and a not in g]
    for f in sorted(CA.glob("*.json")):
        ca = json.loads(f.read_text(encoding="utf-8")); r = chieu(ca); ok = r == ca["mong"] and ca["loai"] in r["loai"] and ca["loai"] == f.stem.split("--")[0]; print(f"[{'ĐẠT' if ok else 'HỎNG'}] {ca['loai']:<16} {'gặp thật, vết ' + ca['trace'][:8] if ca['nguon'] == 'that' else 'dựng sẵn'}  {r['ket']}/{r['ly_do']}")
        if not ok: hong.append(f"{f.stem}: mong {ca['mong']}, được {r}")
    print("\n".join(hong) or "Mọi loại đã gặp đều có ca, mọi ca giữ nguyên kết quả"); sys.exit(bool(hong))
