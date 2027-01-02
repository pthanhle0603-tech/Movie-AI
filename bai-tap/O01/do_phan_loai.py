"""Đo hai cách phân loại trên một bộ câu hỏi đã gắn nhãn.  python do_phan_loai.py <bộ> <số lượt>     ví dụ: python do_phan_loai.py tu-viet 3"""
import concurrent.futures as cf, json, sys
from pathlib import Path
from phan_loai import NGUOI, luat, mo_hinh
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
if __name__ == "__main__":
    bo, n = sys.argv[1], int(sys.argv[2]); ds = [json.loads(x) for x in (O / f"cau-hoi/{bo}.jsonl").read_text(encoding="utf-8").splitlines()]
    with cf.ThreadPoolExecutor(6) as ex: kq = list(ex.map(lambda v: {"id": v[1]["id"], "lan": v[0], "cau": v[1]["cau"], "nhan": v[1]["nhan"], "luat": luat(v[1]["cau"]), **mo_hinh(v[1]["cau"])}, [(i, x) for i in range(1, n + 1) for x in ds]))
    (O / "nhat-ky").mkdir(exist_ok=True); (O / f"nhat-ky/phan-loai-{bo}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kq), encoding="utf-8", newline="\n")
    print("luật", sum(r["luat"] in r["nhan"] for r in kq if r["lan"] == 1), "/", len(ds), "| mô hình", sum(r["duong"] in r["nhan"] for r in kq), "/", len(kq))
    for r in kq:
        if r["duong"] not in r["nhan"]: print(r["id"], r["lan"], r["cau"], "| nhãn", r["nhan"], "| ra", r["duong"], r["vi_sao_hoi_nguoi"])
