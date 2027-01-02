"""Gây lỗi thật cho CẢ hệ: mọi kịch bản của O02, nhưng bước tổng hợp là bước có chấm và sửa của O03, thêm một ca giám khảo chết.  python do_gay_loi.py <số lượt>"""
import concurrent.futures as cf, functools, json, sys
import tong_hop as T
D, O = T.D, T.O; sys.path.insert(0, str(O.parent / "O02")); sys.stdout.reconfigure(encoding="utf-8")
import do_loi as L, dieu_phoi_ben as X
X.chay = functools.partial(X.chay, them={"viet": T.tong_hop}); GOC = L.goi
L.KB["giam-khao-chet"] = ("T07", {}, {"model": "giam-khao-chet"}, "loi-tool")
def goi(vai, *a, **k):
    if k.get("model") == "giam-khao-chet": k["model"] = "claude-khong-co" if vai == "giam-khao" else None
    return GOC(vai, *a, **k)
L.goi = goi


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(5) as ex: kq = list(ex.map(lambda v: L.mot(*v), [(t, i) for i in range(1, int(sys.argv[1]) + 1) for t in L.KB]))
    (O / "nhat-ky/gay-loi.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kq), encoding="utf-8", newline="\n")
    for r in kq: print("đạt " if r["dung"] else "TRƯỢT", r["kich_ban"], r["lan"], r["trang_thai"], r.get("goc"), "phiếu", r["so_phieu_tren_may_chu"], r["ngan_sach"], str(r.get("vi") or "")[:150])
