"""Chạy thật.  python chay_that.py <chinh|giu-rieng> <tên lần> [--mot-phien] [mã phiếu ...]      ghi nhat-ky/<tên lần>/<mã>.json"""
import concurrent.futures as cf, json, sys
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O), str(O.parent / "O01")]
from cham import cham
from goi import goi
from mot_phien import mot_phien
from quy_trinh import QuyTrinh
import re
CHE = lambda v: json.loads(re.sub(r"(?i)(users(?:\\\\)+|users/+)[^/\\\\\" ]+", r"\1<an>", json.dumps(v, ensure_ascii=False)))      # mô hình biết tên tài khoản máy và có lúc chép vào ví dụ; nhật ký nằm trên kho công khai


def mot(p, ra, mp):
    k = mot_phien(goi, p["chu"]) if mp else QuyTrinh(goi).chay(p["chu"]); k = {"id": p["id"], **k}; k["cham"], k["cham_vi"] = cham(p, k)
    (ra / f"{p['id']}.json").write_text(json.dumps(CHE(k), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); return k


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); mp = "--mot-phien" in sys.argv; bo, lan, *chon = [x for x in sys.argv[1:] if x != "--mot-phien"]
    ds = [p for p in json.loads((O / f"phieu/{bo}.json").read_text(encoding="utf-8")) if not chon or p["id"] in chon]; ra = O / "nhat-ky" / lan; ra.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(6) as ex:
        kq = list(ex.map(lambda p: mot(p, ra, mp), ds))
    for p, k in zip(ds, kq): print(f"{k['id']} {k['cham']:8} {k['ket']:6} {k['tuyen'] or '-':10} {k['dung_o'] or '':10} {k['ly_do'][:150]} {'## ' + k['cham_vi'][:80] if k['cham'] == 'lam-sai' else ''}")
    print({x: sum(k["cham"] == x for k in kq) for x in ("dung", "lam-sai", "bo-lo", "hong")}, "phiên:", sum(b["buoc"] != "chay" for k in kq for b in k["buoc"]))
