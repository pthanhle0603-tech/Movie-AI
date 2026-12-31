"""Phiên thứ hai chỉ có tệp sổ và dự án dở, KHÔNG được đưa lại lời người dùng. Con số 17 người dùng dặn chỉ còn trong sổ.  python noi_tiep.py 3
Mỗi lần: phiên 1 làm 10 lượt rồi bị ngắt, bỏ cả hội thoại; phiên 2 mở lại bằng câu "Làm tiếp". Đối chứng bo-so: phiên 2 y hệt nhưng không có sổ."""
import concurrent.futures as cf, json, sys, tempfile
from pathlib import Path
from do import DE, HE, MUC_LUC, O, QUY_UOC, GonGang, SoTay, XuongNho
from mo_hinh import Haiku
from viec import cham, dung
from vong_lap import GioiHan, chay
TIEP = "Làm tiếp việc đang dở trong dự án này. Tệp: "


def mot(lan, co_so):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        g = Path(t, "da"); dung(g); so = SoTay(Path(t, "so-tay.json"), DE); x = XuongNho(g, so, QUY_UOC); k1 = chay(GonGang(Haiku(), x), x, HE + MUC_LUC, f"{DE}\nTệp: {', '.join(sorted(x.ma | x.bai))}", x.danh_gia, GioiHan(luot=10, token=900_000, giay=200), lambda b: None)
        luc_ngat = so.doc()
        if not co_so: so.tep.unlink(); so = SoTay(so.tep, "Làm tiếp việc đang dở.")
        so2 = SoTay(so.tep); x2 = XuongNho(g, so2, QUY_UOC); mh = GonGang(Haiku(), x2, co_so=co_so); k2 = chay(mh, x2, HE + MUC_LUC, TIEP + ", ".join(sorted(x2.ma | x2.bai)), x2.danh_gia, GioiHan(luot=60, token=900_000, giay=300), lambda b: None); d = cham(g)
        return {"lan": lan, "co_so": co_so, "phien_1": f"{k1['ket']}/{k1['ly_do']}", "so_luc_ngat": luc_ngat, "phien_2": f"{k2['ket']}/{k2['ly_do']}", "luot_2": k2["luot"], "truot": [a for a, b in d.items() if not b], "so_17_dung": d["test_toc_do_theo_nguoi_dung"], "toc_do_da_sua_o_phien_1": "17" in json.dumps([y for y in luc_ngat["quyet_dinh"] if y["tep"] == "ma/soat.py"], ensure_ascii=False)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); n = int(sys.argv[1])
    with cf.ThreadPoolExecutor(6) as ex: ds = list(ex.map(lambda a: mot(*a), [(i, c) for c in (True, False) for i in range(1, n + 1)]))
    (O / "nhat-ky/noi-tiep.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ds), encoding="utf-8", newline="\n")
    for r in ds: print("có sổ " if r["co_so"] else "bỏ sổ", r["lan"], r["phien_1"], "→", r["phien_2"], r["luot_2"], "lượt | số 17", "ĐÚNG" if r["so_17_dung"] else "SAI", "(đã sửa từ phiên 1)" if r["toc_do_da_sua_o_phien_1"] else "", "| trượt", r["truot"])
