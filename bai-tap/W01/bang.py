"""Dựng KET-QUA.md và MOT-LAN-DUNG.md từ nhật ký.  python bang.py"""
import json
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parent; N = O / "nhat-ky"
doc = lambda mau: [json.loads(t.read_text(encoding="utf-8")) for t in sorted(N.glob(f"{mau}/*.json"))]
GOI = lambda k: [b for b in k["buoc"] if b["buoc"] != "chay"]


def bang():
    ra = ["# Kết quả chạy thật", "", "Máy tạo từ `nhat-ky/` bằng `python bang.py`. Mỗi cách chạy 3 lần, mô hình Haiku 5.5."]; tat = []
    for ten, a, b in (("Bộ mới: 16 phiếu viết sau vòng soát, chưa dùng để chỉnh", "moi-[0-9]", "moi-mp-*"), ("Bộ cũ: 28 phiếu, đã thấy kết quả trước khi sửa", "giu-[0-9]", None), ("Bộ cũ ở lần đo đầu, lúc còn chưa ai thấy, mã trước vòng soát", "truoc-khi-soat/giu-[0-9]", "truoc-khi-soat/giu-mp-*")):
        ra += ["", f"## {ten}", "", "| Cách làm | Đúng | Đưa ra sản phẩm sai | Dừng ở phiếu đáng lẽ làm được | Phiên mỗi phiếu | Token mỗi phiếu |", "|---|---|---|---|---|---|"]
        for t, m in (("Quy trình từng bước", a), ("Một phiên làm hết", b)):
            if not m: continue
            ds = doc(m); c = Counter(k["cham"] for k in ds); assert not c["hong"], m; ra.append(f"| {t} | {c['dung']}/{len(ds)} | {c['lam-sai']} | {c['bo-lo']} | {sum(len(GOI(k)) for k in ds) / len(ds):.1f} | {sum(b['token'] for k in ds for b in k['buoc']) / len(ds):.0f} |")
    day = doc("moi-[0-9]") + doc("giu-[0-9]"); m = Counter((k["dung_o"] or "đi hết", k["ket"]) for k in day)
    ra += ["", f"## Quy trình dừng ở đâu, {len(day)} lượt của hai bộ trên mã hiện tại", "", "| Bước | Kết cục | Số lần |", "|---|---|---|"] + [f"| {a} | {KET[b]} | {n} |" for (a, b), n in sorted(m.items(), key=lambda x: -x[1])]
    ra += ["", "## Các lần không đúng, trên mã hiện tại", "", "| Cách làm | Phiếu | Chấm | Lý do |", "|---|---|---|---|"] + [f"| {t} | {k['id']} | {k['cham']} | {' '.join((k['cham_vi'] or '').split())[:200].replace('|', '/')} |" for t, ds in (("quy trình", day), ("một phiên", doc("moi-mp-*"))) for k in sorted(ds, key=lambda k: k["id"]) if k["cham"] != "dung"]
    return "\n".join(ra) + "\n"


KET = {"nguoi": "chuyển người", "dung": "dừng", "xong": "có sản phẩm"}
LOG = (("Lần 1: mô hình nộp sai, cửa chặn", "truoc-khi-soat/giu-2/G12.json", "Bước 2 ghi tên tham số kèm cả lời giải thích, nên tên đó không có trong phiếu. Kết quả này sai thật và đi tiếp thì test sẽ gọi một tham số không tồn tại. Phiếu này vốn làm được, nên bảng kết quả vẫn tính đây là một lần quy trình không hoàn thành."),
       ("Lần 2: hai lần tính không khớp", "giu-TINHLAI", "Bước 3 đưa ra một kết quả mong đợi, bước 4 tính lại mà không được thấy nó, hai bên ra khác nhau."),
       ("Lần 3: phiếu không phải là lỗi", "giu-1/G17.json", "Mô hình đối chiếu đúng: điều người gửi chê chính là điều tài liệu tả. Dừng, không sinh test."))


def mot_lan_dung():
    ra = ["# Ba lần dừng ở bước giữa", "", "Lần chạy thật, lấy từ `nhat-ky/`, máy dựng lại bằng `python bang.py`.", ""]
    for de, tep, y in LOG:
        if tep == "giu-TINHLAI": tep = next(t.relative_to(N).as_posix() for t in sorted(N.glob("giu-[0-9]/*.json")) if json.loads(t.read_text(encoding="utf-8"))["dung_o"] == "tinh-lai")
        k = json.loads((N / tep).read_text(encoding="utf-8")); ten = [b["buoc"] for b in k["buoc"]]; het = DUONG[k["tuyen"]]; assert ten == het[:len(ten)] and len(ten) < len(het)
        ra += [f"## {de}", "", f"`nhat-ky/{tep}`. {y}", "", "Phiếu: " + k["phieu"], ""]
        for i, b in enumerate(k["buoc"], 1): ra += [f"**Bước {i}, {b['buoc']}.** Mô hình nộp:", "", "```json", json.dumps(b["ra"], ensure_ascii=False, indent=1), "```", "", f"Cửa kiểm: **{b['cua']}**", ""]
        ra += [f"Dừng. Chưa gọi: {', '.join(het[len(ten):])}. Không có sản phẩm, phiếu được trả về cho người.", ""]
    return "\n".join(ra)


DUONG = {"loi": ["phan-loai", "doi-chieu", "sinh-ca", "tinh-lai", "chay"], "tinh_nang": ["phan-loai", "yeu-cau", "sinh-ca", "tinh-lai", "chay"]}
if __name__ == "__main__":
    for f, c in (("KET-QUA.md", bang()), ("MOT-LAN-DUNG.md", mot_lan_dung())): (O / f).write_text(c, encoding="utf-8", newline="\n")
