"""Chạy thật.  python chay_that.py <tên lần> <mã thay đổi ...> [--mot-phien] [--han bao-mat=5]      ghi nhat-ky/<tên lần>/<mã>.json"""
import concurrent.futures as cf, json, sys
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O))
import song_song as S
from cham_ket_qua import cham
from goi import goi
import re
TEN = Path.home().name
CHE = lambda v: json.loads(re.sub(r"(?i)(users(?:\\\\)+|users/+)[^/\\\\\" ]+", r"\1<an>", re.sub(rf"(?i)(?<!\w){re.escape(TEN)}(?!\w)", "<an>", json.dumps(v, ensure_ascii=False))))      # mô hình biết tên tài khoản máy và có lúc chép vào ví dụ; nhật ký nằm trên kho công khai
HE1 = "Bạn soát một thay đổi, cả phần test lẫn bảo mật, trong một lần. Phần test: tìm điều mô tả đòi mà mã làm sai nhưng test vẫn xanh. Phần bảo mật: giả sử mọi tham số do người lạ nhập, tìm đầu vào làm hàm cho ra kết quả nguy hiểm mà mô tả không cho phép. Chỉ nêu chỗ mã đang làm sai mô tả." + S.NOP


def mot(d, ra, mp, han):
    s = S.SongSong(goi, O / "thay-doi" / d, han)
    if mp:
        S.VAI["mot-phien"] = (HE1, S.KN); s.han["mot-phien"] = 200; import time; r = s.hoi("mot-phien", s.de, time.monotonic()); ph = [{"ma": f"MP{i}", "nhanh": "mot-phien", **p} for i, p in enumerate((r["nop"] or {}).get("phat_hien", []), 1)]
        for p in ph: p["xep"] = "loai" if s.soat_bang_chung(p) else "loi"
        k = {"thay_doi": d, "phat_hien": ph, "phien": [r], "giay": r["ket_thuc"]}; k["cham"] = cham(d, ph)
    else:
        k = s.chay(); k["cham"] = cham(d, [p for p in k["phat_hien"] if p["xep"] == "loi"]); k["cham_noi"] = cham(d, [p for p in k["phat_hien"]])
    (ra / f"{d}.json").write_text(json.dumps(CHE(k), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); return k


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); mp = "--mot-phien" in sys.argv; a = [x for x in sys.argv[1:] if not x.startswith("--")]; han = {x.split("=")[0]: float(x.split("=")[1]) for x in a if "=" in x}; lan, *ds = [x for x in a if "=" not in x]; ra = O / "nhat-ky" / lan; ra.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(5) as ex: kq = list(ex.map(lambda d: mot(d, ra, mp, han), ds))
    for k in kq:
        print(lan, k["thay_doi"], k.get("ket_luan", ""), "| lỗi", len(k["cham"]["tim_duoc"]), "/", k["cham"]["co"], "trùng", k["cham"]["trung"], "khác", k["cham"]["khac"], "sai", k["cham"]["sai"], "| nối thẳng", {x: k["cham_noi"][x] if x != "tim_duoc" else len(k["cham_noi"][x]) for x in ("tim_duoc", "trung", "khac", "sai")} if "cham_noi" in k else "", "|", [(p["ma"], p["ham"], p["xep"]) for p in k["phat_hien"]], "| rubric", (k.get("rubric") or {}).get("tong"), [(p["vai"], p["tinh_trang"], p["bat_dau"], p["ket_thuc"]) for p in k["phien"]])
