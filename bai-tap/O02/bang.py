"""Gom nhat-ky/ thành KET-QUA.md và LOG-TOOL-LOI.md.  python bang.py"""
import json, sys
from pathlib import Path
from do_loi import KB
import ben as B, doi_chung
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
def doc(t): return [json.loads(x) for x in (O / f"nhat-ky/{t}.jsonl").read_text(encoding="utf-8").splitlines()]
def ghi(t, ds): (O / t).write_text("\n".join(ds) + "\n", encoding="utf-8", newline="\n")
TEN = {"khong-loi": "Không gây lỗi", "tam-thoi": "Tool hỏng tạm thời ở năm chỗ: 503, 429, treo, đứt giữa chừng, mất phản hồi sau khi đã ghi phiếu", "phien-bi-tat": "Phiên của worker đầu tiên bị tắt sau 1 giây", "vinh-vien": "Log kho-luu trả 403", "hong-mai": "Log dung-hinh trả 503 mãi", "sai-mo-hinh": "Gọi một mô hình không tồn tại", "het-tien": "Ngân sách chỉ 0,016 USD", "het-gio": "Ngân sách chỉ 75 giây", "phieu-chet": "Máy chủ phiếu trả 503 ba lần; sau đó chạy lại việc"}
ra = ["# Kết quả gây lỗi\n\nSinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Haiku 5.5 thật, máy chủ HTTP thật chạy trên cùng máy. Đạt nghĩa là đúng trạng thái, đúng một phiếu, và nếu là `xong` thì đúng dòng gốc.\n", "| Kịch bản | Trạng thái | Đạt | Thử lại mỗi lần | Số phiếu | Phần đã có khi dừng |", "|---|---|---|---|---|---|"]
for t in KB:
    ds = doc(t); ph = [len(r["phat_hien"]) for r in ds]; tam = [(r.get("tam_ket") or {}).get("goc") for r in ds]
    co = "" if ds[0]["can"] == "xong" else f"phát hiện đã kiểm: {', '.join(map(str, ph))}; giả thuyết: {sum(x is not None for x in tam)}/{len(ds)} lần, trúng gốc {sum(x == r['dap_an'] for x, r in zip(tam, ds))}"
    ra.append(f"| {TEN[t]} | {', '.join(sorted({f'`{r['trang_thai']}`' for r in ds}))} | {sum(r['dung'] for r in ds)}/{len(ds)} | {', '.join(str(r['ngan_sach']['thu_lai']) for r in ds)} | {', '.join(str(r['so_phieu_tren_may_chu']) for r in ds)} | {co} |")
tat = [r for t in KB for r in doc(t)]; vuot = [v for r in tat for v in r["vet"] if v["buoc"] == "phien" and v["usd"] > v["duoc_phep"] + 1e-9]; loi = [v for r in tat for v in r["vet"] if v["buoc"] == "loi"]
ra += ["\n## Kiểm lại từ nhật ký\n", f"- Lỗi vĩnh viễn bị thử lại: {sum(v['loai'] == B.VINH and v['lam'] != 'dừng' for v in loi)} trên {sum(v['loai'] == B.VINH for v in loi)}.", f"- Số lần gọi nhiều nhất cho một việc: {max(v['lan'] for r in tat for v in r['vet'] if 'lan' in v)} (trần {B.TRAN_THU}). Lượt thử lại nhiều nhất một sự cố: {max(r['ngan_sach']['thu_lai'] for r in tat)} (trần {B.TRAN_THU_LAI}, không tính bước gửi phiếu).",
       f"- Tiêu quá ngân sách của sự cố: {sum(r['ngan_sach']['usd'] > r['ngan_sach']['tran_usd'] for r in tat)}/{len(tat)} lần. Phiên tiêu quá phần được phép: {len(vuot)} phiên" + (f", nhiều nhất {max(v['usd'] - v['duoc_phep'] for v in vuot):.4f} USD" if vuot else "") + ".", f"- Chạy quá giờ: {sum(r['ngan_sach']['giay'] > r['ngan_sach']['tran_giay'] for r in tat)}/{len(tat)} lần."]
ra += ["\n## Mất phản hồi sau khi máy chủ đã ghi phiếu\n\nChạy `doi_chung.py`, HTTP thật, không gọi mô hình.\n", *doi_chung.bang()]
ghi("KET-QUA.md", ra); print("\n".join(ra))
GD = {"loi": "LỖI", "duoc": "được", "phien": "phiên xong", "bo": "bỏ", "phieu": "phiếu", "phieu_cho_gui": "phiếu chờ gửi", "chay_tiep": "chạy tiếp"}
def dong(v): c = {k: x for k, x in v.items() if k not in ("luc", "buoc")}; return f"| {v['luc']} | {GD[v['buoc']]} | " + ("`{viec}` lần {lan}: {loi}, **{loai}**, {lam}".format(**c) if v["buoc"] == "loi" else f"`{c['viec']}` lần {c['lan']}" if v["buoc"] == "duoc" else f"{c['vai']} {' '.join(c['he'])}, tốn {c['usd']:.4f} trên {c['duoc_phep']:.4f} USD được phép" if v["buoc"] == "phien" else f"số {c['so']}" if v["buoc"] == "phieu" else f"`{c.get('viec', '')}` {c.get('vi', '')}") + " |"
g = ["# Log lúc tool lỗi\n\nSinh bằng `python bang.py` từ `nhat-ky/`. Giây tính từ lúc nhận việc.\n"]
for t in ("tam-thoi", "vinh-vien", "het-tien"):
    r = doc(t)[0]; g += [f"## {TEN[t]}\n", f"> {r['cau']}\n", "| Giây | Việc | Chuyện gì |", "|---|---|---|", *map(dong, r["vet"])]; than = {k: r[k] for k in ("trang_thai", "goc", "vi", "phat_hien", "tam_ket", "he_chua_tra", "phieu", "ngan_sach") if k in r}; g += ["\nTrả ra:\n", "```json", json.dumps(than, ensure_ascii=False, indent=1), "```\n", f"Máy chủ nhận {sum(x['goi'] == 'POST /phieu' for x in r['may_chu'])} lần gửi phiếu, tạo {r['so_phieu_tren_may_chu']} phiếu.\n"]
ghi("LOG-TOOL-LOI.md", g)
