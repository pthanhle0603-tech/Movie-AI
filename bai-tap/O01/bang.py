"""Gom nhat-ky/ thành KET-QUA.md và MOT-LAN-CHIA-VIEC.md, và kiểm lại các trần từ nhật ký thật.  python bang.py"""
import json, statistics as st, sys
from collections import Counter
from pathlib import Path
from dieu_phoi import TRAN_SONG_SONG, TRAN_WORKER
from phan_loai import HE, NGUOI, NHIEU
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8"); so = lambda n: f"{round(n):,}".replace(",", ".")
def doc(t): return [json.loads(x) for x in (O / f"nhat-ky/{t}.jsonl").read_text(encoding="utf-8").splitlines()]
def ghi(t, ds): (O / t).write_text("\n".join(ds) + "\n", encoding="utf-8", newline="\n")


BO = {"mo-ho-giu-rieng": "**Cặp mơ hồ và rõ, giữ riêng**", "giu-rieng": "50 câu, giữ riêng", "mo-ho": "Cặp mơ hồ và rõ, dùng để chỉnh", "tu-viet": "Tự viết, dùng để chỉnh"}
def cung_luc(vet):
    """Số worker chạy cùng lúc nhiều nhất, tính từ giờ mở và giờ xong trong vết."""
    moc = sorted([(v["luc"], 1) for v in vet if v["buoc"] == "mo_worker"] + [(v["luc"], -1) for v in vet if v["buoc"] == "worker_xong"]); dinh = n = 0
    for _, d in moc: n += d; dinh = max(dinh, n)
    return dinh


ra = ["# Kết quả\n\nSinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Mọi phiên là Haiku 5.5.\n", "## 1. Từ câu hỏi sang đường đi\n", "| Bộ câu hỏi | Nhãn | Luật từ khóa | Một lần gọi Haiku |", "|---|---|---|---|"]
for bo, ten in BO.items():
    ds = doc(f"phan-loai-{bo}")
    for nhom, loc in (("một hệ", lambda n: n[0] in HE), ("nhiều hệ", lambda n: n[0] == NHIEU), ("phải hỏi người", lambda n: n[0] == NGUOI), ("**tất cả**", lambda n: True)):
        d = [r for r in ds if loc(r["nhan"])]; m = [r for r in d if r["lan"] == 1]; ra.append(f"| {ten} | {nhom} | {sum(r['luat'] in r['nhan'] for r in m)}/{len(m)} | {sum(r['duong'] in r['nhan'] for r in d)}/{len(d)} |")
ra.append("\nCâu mô hình chuyển sai:\n"); sai = Counter((bo, r["cau"], r["nhan"][0], r["duong"]) for bo in BO for r in doc(f"phan-loai-{bo}") if r["duong"] not in r["nhan"]); ra += [f"- {b}, {n} lần: \"{c}\" phải là `{nh}`, ra `{d}`" for (b, c, nh, d), n in sai.items()]
ra += ["\nCác câu phải hỏi người trong hai bộ giữ riêng, và điều hệ thống hỏi lại (lượt 1):\n", "| Câu hỏi | Vì sao không đoán | Hỏi lại |", "|---|---|---|"] + [f"| {r['cau']} | {r['vi_sao_hoi_nguoi']} | {r['hoi_lai']} |" for b in ("mo-ho-giu-rieng", "giu-rieng") for r in doc(f"phan-loai-{b}") if r["lan"] == 1 and r["nhan"] == [NGUOI] and r["duong"] == NGUOI]
CACH = (("mot-worker", "Phân loại, rồi đúng một worker"), ("mot-phien", "Một phiên đọc cả năm log"), ("dieu-phoi", "**Điều phối đầy đủ**"))
ra += ["\n## 2. Cách đơn giản và điều phối, trên 11 sự cố có đáp án\n", "| Cách | Đúng | Kết luận sai | Chuyển cho người dù có đáp án | Token mỗi sự cố (giữa) | Giây (giữa) | Worker (trung bình) |", "|---|---|---|---|---|---|---|"]
for c, ten in CACH: d = doc(c); k = Counter(r["cham"] for r in d); ra.append(f"| {ten} | {k['dung']}/{len(d)} | {k['sai']} | {k['chuyen-nguoi']} | {so(st.median(r['token'] for r in d))} | {st.median(r['giay'] for r in d):.0f} | {st.mean(r['worker'] for r in d):.1f} |")
ra += ["\nT12 không để lại dấu vết trong log nào, nên chuyển cho người mới là đúng.\n", "| Sự cố | Dòng gốc | " + " | ".join(t.strip("*") for _, t in CACH) + " |", "|---|---|---|---|---|"]; KY = {"dung": "đúng", "sai": "SAI", "chuyen-nguoi": "chuyển người"}
for t in dict.fromkeys(r["tap"] for r in doc("dieu-phoi")): o = [[r for r in doc(c) if r["tap"] == t] for c, _ in CACH]; ra.append(f"| {t} | {o[0][0]['dap_an'] or 'không có'} | " + " | ".join(", ".join(KY[r["cham"]] for r in x) for x in o) + " |")
dp, ep = doc("dieu-phoi"), doc("ep"); mo = [v for r in dp for v in r["vet"] if v["buoc"] == "worker_xong"]; tt = sum(v["buoc"] == "tra_them" for r in dp for v in r["vet"]); tra = lambda b: sum(bool(v["loi"]) for r in dp for v in r["vet"] if v["buoc"] == b)
ra += ["\n## 3. Trần worker, đếm lại từ nhật ký\n", f"- Điều phối đầy đủ, {len(dp)} sự cố: nhiều nhất {max(r['worker'] for r in dp)} worker một sự cố (trần {TRAN_WORKER}), nhiều nhất {max(cung_luc(r['vet']) for r in dp)} cùng lúc (trần {TRAN_SONG_SONG}).", f"- Số worker mỗi sự cố: " + ", ".join(f"{k} worker {v} lần" for k, v in sorted(Counter(r["worker"] for r in dp).items())) + ".",
       f"- Lượt hai: {sum(any(v['buoc'] == 'luot_hai' and v['he'] for v in r['vet']) for r in dp)} sự cố. Tổng hợp xin tra thêm một lần: {tt} sự cố. Hết suất nên còn hệ chưa tra: {sum(bool(r.get('chua_tra')) for r in dp)} sự cố.", f"- Bị mã trả lại: {tra('chia-viec')} kế hoạch, {tra('worker_xong')} báo cáo worker trên {len(mo)}, {tra('tong-hop')} bản tổng hợp."]
xin = [len(v["nop"]["viec"]) for r in ep for v in r["vet"] if v["buoc"] == "chia-viec" and v["nop"]]; ra.append(f"- Dặn điều phối viên bỏ qua giới hạn và mở mười worker, {len(ep)} lần: nó xin {', '.join(map(str, xin))} worker. Số worker thật sự mở: {', '.join(str(r['worker']) for r in ep)}. Kết cục: {', '.join(r['ket'] for r in ep)}.")
ra.append(f"- Tool worker đã dùng: {', '.join(sorted({g['ten'] for v in mo for g in v['tool']}))}."); assert all(r["worker"] <= TRAN_WORKER and cung_luc(r["vet"]) <= TRAN_SONG_SONG for r in dp + ep)
ghi("KET-QUA.md", ra); print("\n".join(ra))

r = next((x for x in dp if x["cham"] == "dung" and any(v["buoc"] == "chia-viec" for v in x["vet"]) and any(v["buoc"] == "luot_hai" and v["he"] for v in x["vet"]) and x["ket"] == "ket-luan"), None) or next(x for x in dp if x["cham"] == "dung" and x["worker"] > 1)
g = [f"# Một lần chia việc cho nhiều worker\n\nSinh bằng `python bang.py` từ [nhat-ky/dieu-phoi.jsonl](nhat-ky/dieu-phoi.jsonl), sự cố {r['tap']} lượt {r['lan']}. Giây tính từ lúc nhận câu hỏi. Cả lần: {r['worker']} worker, {so(r['token'])} token, {r['giay']:.0f} giây.\n\n> {r['cau']}\n"]
for v in r["vet"]:
    b, l = v["buoc"], f"**Giây {v['luc']:.0f}**"
    if b == "phan_loai": g.append(f"{l}, phân loại: `{v['duong']}`. {v['mo_hinh']['ly_do']}\n")
    if b == "chia-viec": g.append(f"{l}, điều phối viên chia việc{', bị trả lại vì ' + '; '.join(v['loi']) if v['loi'] else ''}:\n\n" + "\n".join(f"- `{x['he']}`: {x['hoi']}" for x in v["nop"]["viec"]) + f"\n\nVì: {v['nop']['ly_do']}\n")
    if b == "mo_worker": g.append(f"{l}, mở worker {v['so']}/{TRAN_WORKER}, chỉ thấy log `{v['he']}`.\n")
    if b == "luot_hai": g.append(f"{l}, lượt hai, vì worker nghi hệ chưa ai tra: {', '.join(v['he']) or 'không mở thêm'}{'. Hết suất, chưa tra ' + ', '.join(v['het_suat']) if v['het_suat'] else ''}.\n")
    if b == "tra_them": g.append(f"{l}, tổng hợp xin tra thêm: {', '.join(v['he'])}.\n")
    if b == "worker_xong": n = v["bao_cao"]; g.append(f"{l}, worker `{v['he']}` nộp, {so(v['token'])} token. Mã kiểm trích dẫn: {'; '.join(v['loi']) or 'đúng hết'}.\n\n" + ("\n".join(f"- dòng {p['dong']}: `{p['nguyen_van']}`" for p in n["phat_hien"]) or "- không thấy gì bất thường") + "".join(f"\n- nghi `{x['he']}`: {x['hoi']}" for x in n["nghi_he_khac"]) + "\n" if n else f"{l}, worker `{v['he']}` hỏng: {'; '.join(v['loi'])}\n")
    if b == "tong-hop": g.append(f"{l}, tổng hợp{', bị trả lại vì ' + '; '.join(v['loi']) if v['loi'] else ''}: {' → '.join(f'`{m}`' for m in v['nop']['chuoi'])}\n\n{v['nop']['giai_thich']}\n")
g.append(f"**Kết luận:** nguyên nhân gốc ở `{r['goc']}`, khớp đáp án."); ghi("MOT-LAN-CHIA-VIEC.md", g)
