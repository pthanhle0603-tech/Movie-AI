"""Gom nhật ký thành KET-QUA.md.  python bang.py"""
import json, sys
from do import CACH, O
from viec import DE
sys.stdout.reconfigure(encoding="utf-8"); so = lambda n: f"{round(n):,}".replace(",", "."); doc = lambda t: [json.loads(x) for x in (O / f"nhat-ky/{t}.jsonl").read_text(encoding="utf-8").splitlines()]
cap, ds = doc("cap"), doc("do"); giua = lambda v: sorted(v)[len(v) // 2]; ra = ["# Token trước và sau khi dọn\n\nSinh bằng `python bang.py` từ `nhat-ky/`, không sửa tay. Token do Claude Code báo, gồm khoảng 1.700 token khung của nó ở mỗi lượt. Số theo lượt là token vào. \"Token cả việc\" là vào cộng ra, tính cả những lần Claude Code tự gọi thêm.\n", "## Đo theo cặp: cùng một lượt, bản chưa dọn và bản đã dọn\n", "| Lần chạy | Kết quả | Số lượt | Cộng cả lần chạy, trước | Sau | Giảm | Lượt cuối, trước | Sau |", "|---|---|---|---|---|---|---|---|"]
for r in cap: y = [x for x in r["tung_luot"] if x["truoc"] and x["sau"]]; a, b = sum(x["truoc"] for x in y), sum(x["sau"] for x in y); ra.append(f"| {r['lan']} | {r['ket']} | {len(y)} | {so(a)} | {so(b)} | {1 - b / a:.0%} | {so(y[-1]['truoc'])} | {so(y[-1]['sau'])} |")
ra += ["\nVài lượt của lần 1, đủ cả ở [cap.md](nhat-ky/cap.md):\n", "| Lượt | Trước | Sau |", "|---|---|---|", *(f"| {x['luot']} | {so(x['truoc'])} | {so(x['sau'])} |" for x in cap[0]["tung_luot"] if x["luot"] in (1, 5, 10, 15, 20, 25, 30, len(cap[0]["tung_luot"])) and x["truoc"])]
ra += ["\n## Cho làm trọn việc, mỗi cách năm lần\n", "| Cách | Đạt hết bài thử ẩn | Số lượt (giữa) | Token mỗi lượt (giữa) | Lượt nặng nhất | Token cả việc (giữa) | Thấp nhất đến cao nhất | Giây (giữa) |", "|---|---|---|---|---|---|---|---|"]
for c in CACH: v = [r for r in ds if r["cach"] == c]; t = [r["token"] for r in v]; ra.append(f"| {c} | {sum(r['dat'] for r in v)}/{len(v)} | {giua([r['luot'] for r in v])} | {so(giua([y['vao_that'] for r in v for y in r['tung_luot']]))} | {so(max(r['vao_lon_nhat'] for r in v))} | {so(giua(t))} | {so(min(t))} đến {so(max(t))} | {giua([r['giay'] for r in v])} |")
(O / "KET-QUA.md").write_text("\n".join(ra) + "\n", encoding="utf-8", newline="\n"); print("\n".join(ra))
