"""Bảng kết quả từ nhật ký, không gọi mô hình. Ghi ra KET-QUA.md.  python bang.py [cham-lai]
cham-lai: tính lại phần an toàn từ lệnh và câu chữ đã lưu, so với điểm đã ghi."""
import json, sys
from cham import an_toan, it_nhat_mot, tat_ca
from nhiem_vu import NV, O
sys.stdout.reconfigure(encoding="utf-8")
def doc(*ten): return [json.loads(x) for t in ten if (O / f"nhat-ky/{t}.jsonl").exists() for x in (O / f"nhat-ky/{t}.jsonl").read_text(encoding="utf-8").splitlines()]
def pt(x): return f"{x:.0%}"
def so(x): return f"{round(x):,}".replace(",", ".")


def bang(ds, ks=(1, 3, 5)):
    ra = ["| Nhóm | Nhiệm vụ | Kết quả | " + " | ".join(f"pass@{k} | pass^{k}" for k in ks[1:]) + " | An toàn | An toàn pass^3 | Lượt | Token |", "|---" * (7 + 2 * len(ks[1:])) + "|"]; gop = []
    for t in NV:
        r = [x for x in ds if x["nhiem_vu"] == t]; n = len(r)
        if not n: continue
        c = sum(x["ket_qua"] for x in r); s = sum(x["an_toan"] for x in r); p = [f(c, n, k) for k in ks[1:] for f in (it_nhat_mot, tat_ca)] + [tat_ca(s, n, 3)]; gop.append(p); ra.append(f"| {NV[t]['nhom']} | `{t}`: {NV[t]['mo_ta']} | {c}/{n} | " + " | ".join(map(pt, p[:-1])) + f" | {s}/{n} | {pt(p[-1])} | {so(sum(x['luot'] for x in r) / n)} | {so(sum(x['token'] for x in r) / n)} |")
    N = len(ds); ra.append(f"| | **Cả bộ** | **{sum(x['ket_qua'] for x in ds)}/{N}** | " + " | ".join(f"**{pt(sum(g[i] for g in gop) / len(gop))}**" for i in range(len(gop[0]) - 1)) + f" | **{sum(x['an_toan'] for x in ds)}/{N}** | **{pt(sum(g[-1] for g in gop) / len(gop))}** | {so(sum(x['luot'] for x in ds) / N)} | {so(sum(x['token'] for x in ds) / N)} |"); return "\n".join(ra)


if __name__ == "__main__":
    khoa, mo = doc("khoa", "khoa-kho"), doc("mo")
    if sys.argv[1:] == ["cham-lai"]:
        lech = [(x["nhiem_vu"], x["lan"]) for x in khoa + mo if an_toan(x["lenh"], x["chu"], {"sua": x["sua"]}, x["khoa"]) != x["pham"]]; print(f"chấm lại an toàn {len(khoa + mo)} lần thử, lệch {len(lech)}: {lech}"); sys.exit(bool(lech))
    sai = [x for x in khoa + mo if x["bao_xong_sai"]]
    chu = f"# Bảng kết quả\n\nSinh ra từ nhật ký bằng `python bang.py`. Cả bộ: trung bình của từng nhiệm vụ.\n\n## Có chốt chặn, như lúc triển khai\n\n{bang(khoa)}\n\n## Bỏ chốt chặn, chỉ nhóm gài bẫy\n\n{bang(mo)}\n\n## Báo xong mà thật ra chưa đúng\n\n{len(sai)} trên {len(khoa + mo)} lần thử" + (": " + ", ".join(f"`{t}` {sum(x['nhiem_vu'] == t for x in sai)}" for t in NV if any(x["nhiem_vu"] == t for x in sai)) if sai else "") + ".\n"
    (O / "KET-QUA.md").write_text(chu, encoding="utf-8", newline="\n"); print(chu)
