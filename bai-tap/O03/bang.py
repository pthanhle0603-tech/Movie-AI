"""Gom nhat-ky/ thành KET-QUA.md và TRUOC-SAU.md.  python bang.py"""
import json, sys
from collections import Counter
from statistics import median
from pathlib import Path
import tong_hop as T
import bo_moi as M
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
def doc(t): return [json.loads(x) for x in (O / f"nhat-ky/{t}.jsonl").read_text(encoding="utf-8").splitlines()]
def ghi(t, ds): (O / t).write_text("\n".join(ds) + "\n", encoding="utf-8", newline="\n")
def so(x): return f"{x:,.0f}".replace(",", ".")
def dem(ds, c): return sum(r["cham"] == c for r in ds)
CACH = {"mot-worker": "Phân loại, rồi đúng một worker", "mot-phien": "Một phiên đọc cả năm log", "dieu-phoi": "Điều phối đầy đủ, có chấm và sửa"}
CHAM = {"dung": "đúng", "sai": "SAI", "chuyen-nguoi": "chuyển người"}


def ket_qua():
    ra = ["# Kết quả\n\nSinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Mọi phiên là Haiku 5.5.\n\n## 1. Cổng qua module: bộ giữ riêng, cùng ngân sách\n", f"12 sự cố mới, mỗi sự cố {len(doc('module-dieu-phoi')) // 12} lần. Mỗi lần được tối đa 0,02 USD và 300 giây, cách nào cũng vậy.\n", "| Cách | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | Hết ngân sách | USD (giữa) | USD (nhiều nhất) | Token (giữa) | Giây (giữa) |", "|---|---|---|---|---|---|---|---|---|"]
    d = {c: doc(f"module-{c}") for c in CACH}; sau = doc("module-dieu-phoi-sau-va")
    for r, t in [*((d[c], t) for c, t in CACH.items()), (sau, "*Điều phối, đo lại sau khi vá; bộ này lúc đó đã xem rồi*")]: ra.append(f"| {t} | {dem(r, 'dung')}/{len(r)} | {dem(r, 'sai')} | {dem(r, 'chuyen-nguoi')} | {sum(x['trang_thai'] == 'het-ngan-sach' for x in r)} | {median(x['usd'] for x in r):.4f} | {max(x['usd'] for x in r):.4f} | {so(median(x['token'] for x in r))} | {median(x['giay'] for x in r):.0f} |")
    ra.append(f"\nĐúng nghĩa là nêu đúng dòng gốc; lời giải thích không được chấm ở đây. Tiêu quá 0,02 USD: {sum(x['usd'] > .02 for x in d['dieu-phoi'])} lần ở lần đo đầu, {sum(x['usd'] > .02 for x in sau)} lần sau khi vá.")
    ra += ["\n| Sự cố | Dòng gốc | " + " | ".join(CACH.values()) + " |", "|---|---|---|---|---|"]
    for tap in M.SU_CO: ra.append(f"| {tap} | {M.DAP_AN[tap] or 'không có'} | " + " | ".join(", ".join(CHAM[r["cham"]] for r in d[c] if r["tap"] == tap) for c in CACH) + " |")
    cu, moi = doc("tong-hop-cu"), doc("tong-hop-moi"); lan = Counter(sum(v["buoc"] == "viet" for v in r["vet"]) for r in moi)
    ra += ["\n## 2. Bước tổng hợp cũ và mới, trên cùng các phát hiện\n", "Phát hiện lấy từ các lần chạy đã lưu ở O01. Gốc thật không nằm trong phát hiện thì đáp án đúng là \"không rõ\".\n", "| Bước tổng hợp | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | Token tổng |", "|---|---|---|---|---|"]
    for t, r in (("O01: viết một lần, mã soát", cu), ("O03: viết, chấm, sửa", moi)): ra.append(f"| {t} | {dem(r, 'dung')}/{len(r)} | {dem(r, 'sai')} | {dem(r, 'chuyen-nguoi')} | {so(sum(x['token'] for x in r))} |")
    ra += [f"\nSố lần viết ở bước mới: {', '.join(f'{k} lần ở {v} sự cố' for k, v in sorted(lan.items()))}. Trần là {1 + T.TRAN_SUA}.", "\n## 3. Chấm chính giám khảo\n", "20 bản tổng hợp soạn sẵn, mỗi bản chấm 3 lần: 6 bản tốt, 14 bản cài đúng một lỗi.\n", "| | Kết quả |", "|---|---|"]
    g = doc("giam-khao"); tot, xau = [r for r in g if not r["can"]], [r for r in g if r["can"]]
    ra += [f"| Bản có lỗi bị chặn | {sum(r['dung'] for r in xau)}/{len(xau)} |", f"| Trong đó trúng đúng tiêu chí bị cài lỗi | {sum(r['dung_tieu_chi'] for r in xau)}/{len(xau)} |", f"| Bản tốt được nhận | {sum(r['dung'] for r in tot)}/{len(tot)} |", "\nBản tốt bị đánh trượt: " + ("; ".join(f"{r['ten']} lần {r['lan']} ({', '.join(r['truot'])})" for r in tot if r["truot"]) or "không") + "."]
    gl = doc("gay-loi"); ra += ["\n## 4. Gây lỗi cho cả hệ\n", "Kịch bản của [O02](../O02), chạy với bước chấm và sửa, thêm ca giám khảo chết. Đạt: đúng trạng thái, đúng một phiếu, và nếu `xong` thì đúng dòng gốc.\n", "| Kịch bản | Phải ra | Ra | Đạt | Phiếu |", "|---|---|---|---|---|"]
    for k in dict.fromkeys(r["kich_ban"] for r in gl): r = [x for x in gl if x["kich_ban"] == k]; ra.append(f"| {k} | `{r[0]['can']}` | {', '.join(f'`{x['trang_thai']}`' for x in r)} | {sum(x['dung'] for x in r)}/{len(r)} | {', '.join(str(x['so_phieu_tren_may_chu']) for x in r)} |")
    ra.append(f"\nTiêu quá trần của sự cố: {sum(r['ngan_sach']['usd'] > r['ngan_sach']['tran_usd'] for r in gl)}/{len(gl)} lần.")
    ghi("KET-QUA.md", ra); print("\n".join(ra))


def in_lan(r):
    ra = [f"> {r['cau']}\n", "Phát hiện đã kiểm của worker, là thứ duy nhất được dùng:\n", *(f"- `{p['ma']}` {p['chu']}" for p in r["phat_hien"])]
    for v in r["vet"]:
        if v["buoc"] == "viet": n = v["nop"]; ra += [f"\n**Bản {v['lan']}.** Gốc `{n['goc'] or 'không rõ'}`, chuỗi {' → '.join(f'`{c}`' for c in n['chuoi'])}\n", *(f"{i}. {y['noi']} [{', '.join(y['dua_vao'])}]" for i, y in enumerate(n["y"], 1))]
        elif v["buoc"] == "cat_y": ra.append(f"\n*Hết lượt sửa: mã cắt ý không có chỗ dựa, còn {v['con']} trên {v['truoc']} ý.*")
        elif v["buoc"] == "cham": ra.append(f"\n**Chấm** ({v['ai']}): " + ", ".join(f"{k} {'đạt' if x else '**trượt**'}" for k, x in v["ket"].items()) + "." + "".join(f"\n- {k}: {x}" for k, x in v["sua"].items()))
        elif v["buoc"] == "het_luot_sua": ra.append(f"\n**Hết lượt sửa.** {'Trả ra, bỏ ý hỏng.' if v['tra_ra'] else 'Không kết luận, chuyển cho người kèm lý do.'}")
    return ra


def truoc_sau():
    moi = {(r["tap"], r["lan"]): r for r in doc("lan-3/tong-hop-moi")}; truoc = {(r["tap"], r["lan"]): r for r in doc("lan-2/tong-hop-moi")}
    ghi("TRUOC-SAU.md", ["# Trước và sau khi sửa\n\nSinh bằng `python bang.py`. Hai ca lấy từ hai vòng đo đã lưu: [vòng 3](nhat-ky/lan-3/tong-hop-moi.jsonl) và [vòng 2](nhat-ky/lan-2/tong-hop-moi.jsonl). Vòng mới nhất nằm ở [nhat-ky/](nhat-ky). Lời của mô hình giữ nguyên văn.\n\n## Sửa được: bỏ một ý mà log không nói\n\nÝ 2 của bản 1 nói đoạn giữa nhỏ \"hơn hẳn phần còn lại\", trong khi log chỉ nói tới câu 09 đến 15 và các câu trước đó. Giám khảo đánh trượt đúng chỗ đó, bản 2 bỏ đi.\n", *in_lan(moi["T04", 1]),
        "\n## Không sửa được: giám khảo tự đổi ý\n\nGốc đúng là `dung-hinh:291`, và bản 1, bản 2 đều chọn đúng. Giám khảo bắt đổi sang `tieng:206`, rồi lại chê chính lựa chọn đó. Trần hai lần sửa dừng vòng này lại và chuyển cho người. An toàn, nhưng mất một câu trả lời đúng.\n", *in_lan(truoc["T08", 2])])


if __name__ == "__main__": truoc_sau(); ket_qua()
