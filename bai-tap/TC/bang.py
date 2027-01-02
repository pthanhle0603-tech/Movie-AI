"""Gom nhật ký thật thành KET-QUA.md, chấm lại từ tin nhắn đã lưu những gì chấm lại được.   python bang.py"""
import json
from collections import Counter, defaultdict
from pathlib import Path
O = Path(__file__).resolve().parent
def doc(t): return [json.loads(x) for x in (O / "nhat-ky" / (t + ".jsonl")).read_text(encoding="utf-8").splitlines()]
def khoi(r): return [(m, [k for k in m["content"] if k["type"] in ("tool_use", "tool_result")]) for m in r["tin"] if isinstance(m["content"], list)]


def du_cap(r):
    """Tự đối chiếu, không dùng lại mã của host: mỗi tin có tool_use thì tin ngay sau có đúng các id đó, đúng thứ tự."""
    t = r["tin"]
    for i, m in enumerate(t):
        if m["role"] == "assistant" and isinstance(m["content"], list) and (a := [k["id"] for k in m["content"] if k["type"] == "tool_use"]):
            if i + 1 >= len(t) or [k.get("tool_use_id") for k in t[i + 1]["content"]][:len(a)] != a or any(k["type"] == "tool_result" for k in t[i + 1]["content"][len(a):]): return False
    return True


cuoi = doc("lan-4"); nhom = defaultdict(list); [nhom[r["ca"]].append(r) for r in cuoi]; dat = lambda ds: f"{sum(all(r['cham'].values()) for r in ds)}/{len(ds)}"
lenh = [k for r in cuoi for m, ks in khoi(r) for k in ks if k["type"] == "tool_use"]; kq = [k for r in cuoi for m, ks in khoi(r) for k in ks if k["type"] == "tool_result"]; luot = [len(ks) for r in cuoi for m, ks in khoi(r) if m["role"] == "assistant" and ks]
ra = ["# Kết quả với Haiku 5.5 thật", "", "Sinh bằng `python bang.py` từ [nhat-ky/](nhat-ky). Mỗi ca 5 lần. Mô hình tự chọn tool và tự quyết gọi mấy lệnh một lượt.", "", "| Ca | Người dùng nói | Phải đạt | Đạt |", "|---|---|---|---|"]
ra += [f"| `{c}` | {ds[0]['cau']} | {'; '.join(ds[0]['cham'])} | {dat(ds)} |" for c, ds in sorted(nhom.items())]
ra += ["", f"Tổng {dat(cuoi)}.", "", "## Ghép tool_use với tool_result", "", f"- {len(lenh)} lệnh, {len(kq)} kết quả, {sum(bool(k.get('is_error')) for k in kq)} kết quả là `is_error`.", f"- Số lệnh trong một lượt: {', '.join(f'{n} lệnh có {c} lượt' for n, c in sorted(Counter(luot).items()))}.",
       f"- Mọi lượt đều trả đủ id, đúng thứ tự, trong một tin: {sum(map(du_cap, cuoi))}/{len(cuoi)} lần chạy.", f"- Mô hình không gọi tool nào và host phải nhắc: {sum(any('Chưa có tool nào' in str(m['content']) for m in r['tin']) for r in cuoi)}/{len(cuoi)} lần chạy.", f"- Mất phản hồi sau khi đã ghi, host gửi lại: {sum('mat_phan_hoi' in v for r in cuoi for v in r['vet'])} lần. Ghi đúng một bản: {dat([r for r in cuoi if r['ca'] in ('ghi-song-song-bi-dut', 'tao-bi-dut')])} lần chạy.",
       "", "## Một lượt bốn lệnh, một lệnh hỏng", "", "Ca `doc-song-song`, lần 1, nguyên văn:", "", "```json", *[json.dumps(m, ensure_ascii=False, indent=1) for m in nhom["doc-song-song"][0]["tin"][1:3]], "```", "", "## Vòng đầu, trước khi sửa", ""]
l1 = doc("lan-1"); n1 = defaultdict(list); [n1[r["ca"]].append(r) for r in l1]; n1["doc-tiep"] += doc("lan-1-doc-tiep")
ra += [f"- `{c}`: {dat(ds)}" + "".join(f"\n  - lần {r['lan']} hỏng, mô hình trả lời: \"{r['tra_loi'][:170]}...\"".replace("\n\n", " ") for r in ds if not all(r["cham"].values())) for c, ds in sorted(n1.items())]
(O / "KET-QUA.md").write_text("\n".join(ra) + "\n", encoding="utf-8", newline="\n"); print(dat(cuoi), all(map(du_cap, cuoi + l1)))
