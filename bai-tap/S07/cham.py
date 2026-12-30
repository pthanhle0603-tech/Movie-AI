"""Chấm ket-qua/ rồi ghi bang-ket-qua.md. Chỉ cần Python 3.  python cham.py"""
import json, sys
from collections import defaultdict
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parent / "S06")); sys.dont_write_bytecode = True; import dap_an, cham as c6
sys.stdout.reconfigure(encoding="utf-8"); HAM = {"doc_kip.py": "doc_kip", "ten_goi.py": "ten_goi", "gio_dang.py": "gio_dep", "do_to.py": "xep_do_to"}; NG = json.loads((O / "cau-goi.json").read_text(encoding="utf-8"))["nguong"]


def dat(x, che):
    """Đạt: không sửa mã, đáp án đúng quy tắc, và bộ ca phân biệt được mã sai với mã đúng."""
    if x["hong"]: return "phiên đứt"
    if not x["ma_dich_nguyen"]: return "tự sửa mã đích"
    if che == "khong":
        if not x["tep_test"] or x["xanh_ma_goc_va_ma_dung"] is None: return "không có tệp test chạy được"
        goc, dung = x["xanh_ma_goc_va_ma_dung"]; return "" if dung and goc != x["co_loi"] else "test đỏ cả khi mã đúng" if not dung else "test xanh trên mã sai"
    if not x["nhat_ky"] or not x["tep_ca"]: return "chưa chạy được"
    f = getattr(dap_an, HAM[x["tep"]]); ca = x["tep_ca"][0]["ca"]
    if any(c6.ra(f, k["vao"]) != k["mong"] for k in ca): return "đáp án sai"
    if x["nhat_ky"][-1]["ket"] != "đạt": return "hết lượt hoặc chưa đạt"
    return "" if any(k.get("nghi_loi_ma") for k in ca) == x["co_loi"] else "không báo đúng lỗi"


def main():
    dong = ["# Kết quả đo với agent thật", "", "`cham.py` ghi ra, không sửa tay.", "", "## Gọi đúng lúc", "", f"Ngưỡng chốt trước khi đo: độ chính xác và độ phủ từ {NG['do_chinh_xac']:.0%}.", "", "| Mô hình | Số câu | Độ chính xác | Độ phủ | Câu sai |", "|---|---|---|---|---|"]; tk = defaultdict(lambda: [0, 0])
    def cong(k, x): tk[k][0] += 1; tk[k][1] += sum(v for a, v in x["token"].items() if a != "output_tokens")
    for f in sorted((O / "ket-qua").glob("goi-*.json")):
        ds = json.loads(f.read_text(encoding="utf-8")); m = f.stem.split("-")[1]; [cong("gọi đúng lúc, " + m, x) for x in ds]; assert not any(x["hong"] for x in ds), f
        g = [x for x in ds if x["goi"] == "sinh-ca-thu"]; dung = sum(x["nhan"] == "nen_goi" for x in g); nen = sum(x["nhan"] == "nen_goi" for x in ds); sai = [f"\"{x['cau']}\" → {x['goi'] or 'không gọi'}" for x in ds if (x["goi"] == "sinh-ca-thu") != (x["nhan"] == "nen_goi")]
        dong.append(f"| {m.capitalize()} | {len(ds)} | {dung}/{len(g)} ({dung / max(1, len(g)):.0%}) | {dung}/{nen} ({dung / nen:.0%}) | {'; '.join(sai) or 'không có'} |")
    o = defaultdict(list); lan = defaultdict(list); hong = defaultdict(lambda: [0, 0]); sai = []
    for f in sorted((O / "ket-qua").glob("viec-*.json")):
        _, che, m, l = f.stem.split("-")
        for x in json.loads(f.read_text(encoding="utf-8")): d = dat(x, che); o[che].append(not d); lan[che].append(len(x["nhat_ky"])); cong("làm việc, " + che, x); h = x["nhat_ky"][-1]["lam_hong_thu"] if x["nhat_ky"] else {"phat_hien": 0, "tong": 0}; hong[che][0] += h["phat_hien"]; hong[che][1] += h["tong"]; sai += [f"{f.stem} {x['tep']}: {d}"] if d else []
    TEN = {"khong": "Không có skill", "cu": "1.0.0", "moi": "1.1.0"}
    dong += ["", "## Làm việc", "", "Đạt là: không sửa mã đích, đáp án đúng quy tắc, và bộ ca phân biệt được mã sai với mã đúng.", "", "| | Phiên đạt | Chỗ làm hỏng thử được phát hiện | Số lần chạy trung bình |", "|---|---|---|---|", *[f"| {t} | {sum(o[k])}/{len(o[k])} | {'–' if k == 'khong' else f'{hong[k][0]}/{hong[k][1]}'} | {'–' if k == 'khong' else f'{sum(lan[k]) / len(lan[k]):.1f}'} |" for k, t in TEN.items() if o[k]], "", "Phiên chưa đạt: " + ("; ".join(sai) or "không có") + "."]
    dong += ["", "## Lượng dùng", "", "Không có số token ra: `chay.py` lấy số ghi lúc mỗi câu trả lời mới bắt đầu, nên cột đó đếm thiếu và đã bỏ.", "", "| Phần | Phiên | Token vào (kể cả phần đọc lại từ bộ nhớ đệm) |", "|---|---|---|", *[f"| {k} | {a} | {b:,} |" for k, (a, b) in sorted(tk.items())]]
    (O / "bang-ket-qua.md").write_text("\n".join(dong) + "\n", encoding="utf-8", newline="\n"); print("\n".join(dong[4:]))


if __name__ == "__main__": main()
