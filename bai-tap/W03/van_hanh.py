"""Vận hành trợ lý. Mỗi lệnh ghi một dòng vào nhat-ky/van-hanh.jsonl.
  python van_hanh.py trang-thai
  python van_hanh.py tat "<lý do>"          kill switch: từ lần chạy sau không gọi mô hình nữa, ghi chú dùng nguyên lời commit
  python van_hanh.py bat "<lý do>"
  python van_hanh.py doi <phiên bản> "<lý do>"     chỉ nhận phiên bản đã qua bộ đánh giá
  python van_hanh.py lui "<lý do>"          quay về phiên bản dùng ngay trước đó, không cần đánh giá lại
  python van_hanh.py rut <bản> "<lý do>"    bản đã đăng bị sai: thay câu chữ của AI bằng nguyên lời commit
Lệnh nào cũng chỉ sửa tệp trong kho. Commit và đẩy lên thì có hiệu lực ở mọi nơi; git giữ lại bản cũ."""
import datetime, json, sys
from pathlib import Path
import ghi_chu as G
O = Path(__file__).resolve().parent


class Loi(Exception): pass


def so(goc): p = goc / "nhat-ky/van-hanh.jsonl"; return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def dat_chua(ban, goc):
    """Phiên bản được dùng khi có kết quả đánh giá đạt, và kết quả đó đo đúng những tệp đang có."""
    p = goc / "danh-gia" / f"{ban}.json"
    if not p.exists(): return f"phiên bản {ban} chưa được đánh giá"
    k = G.doc(p)
    if k["dat"] is not True: return f"phiên bản {ban} không đạt bộ đánh giá: {'; '.join(k['truot'])}"
    if k["bam"] != G.nap(ban, goc)["bam"] or k["model"] != G.nap(ban, goc)["model"]: return f"kết quả đánh giá của {ban} không khớp với tệp đang có"
    if k.get("bam_ma") != G.bam_ma(G.nap(ban, goc)): return f"cấu hình hay mã viết câu đã đổi từ lần đánh giá {ban}, phải đánh giá lại"
    return ""


def chay(lenh, *ts, goc=O):
    d = G.doc(goc / "dang-dung.json"); cu = d["phien_ban"]; can = {"tat": 1, "bat": 1, "doi": 2, "lui": 1, "rut": 2}
    if lenh not in can: raise Loi(f"lệnh lạ: {lenh}")
    if len(ts) != can[lenh] or not ts[-1].strip(): raise Loi("thiếu tham số hoặc thiếu lý do")
    ly = ts[-1].strip(); them = {}
    if lenh in ("tat", "bat"): d |= {"bat": lenh == "bat", "ly_do": "" if lenh == "bat" else ly}
    elif lenh == "doi":
        if v := dat_chua(ts[0], goc): raise Loi(v)
        if ts[0] == cu: raise Loi(f"đang dùng {cu} rồi")
        d["phien_ban"] = ts[0]
    elif lenh == "lui":
        doi = [x for x in so(goc) if x["lenh"] in ("doi", "lui") and x["sau"] == cu]
        if not doi: raise Loi("không có phiên bản nào trước đó")
        G.nap(doi[-1]["truoc"], goc); d["phien_ban"] = doi[-1]["truoc"]
    elif lenh == "rut":
        t = goc / "phat-hanh" / f"{ts[0]}.json"
        if not t.exists(): raise Loi(f"không có bản {ts[0]}")
        k = G.doc(t)
        if k.get("rut"): raise Loi(f"bản {ts[0]} đã rút rồi")
        k |= {"rut": ly, "ket": "tho", "ly_do": f"bản AI viết đã bị rút: {ly}", "muc": [], "bo_qua": [], "tho": [c["ma"] for c in k["commit"]]}
        G.ghi(t, json.dumps(k, ensure_ascii=False, indent=1) + "\n"); G.ghi(t.with_suffix(".md"), G.in_ra(k, ts[0])); G.ghi(t.parent / "README.md", G.muc_luc(t.parent)); them = {"ban": ts[0]}
    G.ghi(goc / "dang-dung.json", json.dumps(d, ensure_ascii=False, indent=1) + "\n"); dong = {"luc": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "lenh": lenh, "truoc": cu, "sau": d["phien_ban"], "bat": d["bat"], "ly_do": ly, **them}
    (goc / "nhat-ky").mkdir(exist_ok=True)
    with open(goc / "nhat-ky/van-hanh.jsonl", "a", encoding="utf-8", newline="\n") as f: f.write(json.dumps(dong, ensure_ascii=False) + "\n")
    return dong


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == "trang-thai": print(json.dumps(G.doc(O / "dang-dung.json"), ensure_ascii=False)); sys.exit()
    try: print(json.dumps(chay(*sys.argv[1:]), ensure_ascii=False))
    except (Loi, ValueError, FileNotFoundError) as e: sys.exit(f"KHÔNG LÀM: {e}")
