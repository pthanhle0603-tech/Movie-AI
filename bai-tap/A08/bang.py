"""Gom vết thật thành KET-QUA.md.  python bang.py"""
import json, sys
from collections import Counter, defaultdict
from ca import CA, THAT, gap_that
from phan_loai import LOAI, phan_loai
from vet import O, doc
def pv(ds, p): ds = sorted(ds); return ds[min(len(ds) - 1, int(p * len(ds)))]
def so(n): return f"{n:,}".replace(",", ".")
vets = [doc(p) for p in sorted(THAT.glob("*.jsonl"))]; vets.sort(key=lambda d: (d[0]["kich_ban"].startswith("ep"), d[0]["kich_ban"], d[0]["luc"])); g = gap_that(); mh = [x for d in vets for x in d if x["loai"] == "mo_hinh"]; tl = defaultdict(list); [tl[x["ten"]].append(x["ms"]) for d in vets for x in d if x["loai"] == "tool"]
ra = [f"# Vết và lỗi của {len(vets)} lần chạy thật\n\nHaiku 5.5 qua Claude Code. Sinh bằng `python bang.py` từ `vet-that/`, không sửa tay. Kịch bản có chữ `ep` cố ý siết giới hạn.\n", "## Từng lần chạy\n", "| Trace | Kịch bản | Lượt | Gọi tool | Token | Giây | Lý do dừng | Lỗi đã gặp |", "|---|---|---|---|---|---|---|---|"]
for d in vets:
    c = d[-1]; e = Counter(a for a, _ in phan_loai(d)); ra.append(f"| [`{d[0]['trace'][:8]}`](vet-that/{d[0]['trace']}.jsonl) | {d[0]['kich_ban']} | {c['luot']} | {sum(x['loai'] == 'tool' for x in d)} | {so(c['token'])} | {c['ms'] / 1000:.0f} | {c['ket']}/{c['ly_do']} | {', '.join(f'{a} ×{n}' if n > 1 else a for a, n in e.items()) or 'không'} |")
ok = [x["ms"] for x in mh if not x.get("loi")]; ra += ["\n## Độ trễ\n", "| Việc | Số lần | Giữa (p50) | Chậm nhất trong 95% (p95) |", "|---|---|---|---|", f"| Gọi mô hình | {len(ok)} | {pv(ok, .5) / 1000:.1f} giây | {pv(ok, .95) / 1000:.1f} giây |", *(f"| Tool {t} | {len(v)} | {pv(v, .5)} ms | {pv(v, .95)} ms |" for t, v in sorted(tl.items()))]
ra += ["\n## Bảng phân loại lỗi\n", "| Mã | Lỗi | Thuộc về | Số lần gặp thật (khi để nguyên / khi ép) | Số lần chạy có lỗi này | Xử lý | Ca đánh giá |", "|---|---|---|---|---|---|---|"]
for a, (ten, ai, xl) in sorted(LOAI.items(), key=lambda x: -len(g.get(x[0], []))): ds = g.get(a, []); ep = sum(x[3].startswith("ep") for x in ds); ca = json.loads((CA / f"{a}.json").read_text(encoding="utf-8")) if (CA / f"{a}.json").exists() else None; ra.append(f"| `{a}` | {ten} | {ai} | {f'{len(ds) - ep} / {ep}' if ds else 'chưa gặp'} | {len({x[1] for x in ds})}/{len(vets)} | {xl} | " + (f"[{'từ vết ' + ca['trace'][:8] if ca['nguon'] == 'that' else 'dựng sẵn'}](ca-danh-gia/{a}.json)" if ca else "không có") + " |")
(O / "KET-QUA.md").write_text("\n".join(ra) + "\n", encoding="utf-8", newline="\n"); sys.stdout.reconfigure(encoding="utf-8"); print("\n".join(ra))
