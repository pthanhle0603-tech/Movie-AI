"""So cùng một đợt: ba phiên cùng lúc với MỘT phiên làm cả ba việc. Xen kẽ từng lần để hai cách chịu cùng tình trạng máy.
Mỗi lần chạy trên một bản clone riêng của kho, không để lại branch nào trong kho thật.
  python do.py <số lần> <commit gốc>      ghi thêm vào nhat-ky/do.jsonl
  python do.py --bang                     in lại KET-QUA.md từ nhật ký"""
import json, statistics, sys, tempfile, threading, time
from pathlib import Path
import cham, song_song as S
O = Path(__file__).resolve().parent; NK = O / "nhat-ky/do.jsonl"


def mot_minh(kho, noi, goc, pc, chay=S.phien):
    """Cùng việc, cùng mô hình, cùng tool, cùng bài kiểm; chỉ khác là một phiên, một ngữ cảnh. Giới hạn nới gấp ba cho công bằng."""
    p = pc["phien"]; pc = {**pc, "gioi_han": {k: v * len(p) for k, v in pc["gioi_han"].items()}}; cho = Path(noi, "mot-minh"); S.tao_worktree(kho, cho, "m01/mot-minh", goc, pc["du_an"])
    viec = "Bạn làm một mình cả ba việc, mỗi việc ghi vào một tệp riêng:\n" + "\n".join(f"{i}. {x['tep']}: {x['viec']}" for i, x in enumerate(p.values(), 1)); dau = time.monotonic()
    r = S.mot_phien(kho, cho, goc, {v: x["tep"] for v, x in p.items()}, "m01/mot-minh", viec, pc, chay, threading.Barrier(1)); r.pop("t0"); r.pop("t1")
    return {"cach": "mot-minh", "goc": goc, "giay": round(time.monotonic() - dau, 1), "phien": {"ca-ba": r}, "du_an": str(cho / pc["du_an"])}


def mot_lan(cach, goc, lan):
    with tempfile.TemporaryDirectory(prefix="m01-", ignore_cleanup_errors=True) as d:
        kho = Path(d).resolve() / "kho"; S.git(O, "clone", "-q", "--no-checkout", str(S.KHO), str(kho)); S.git(kho, "config", "user.name", "do"); S.git(kho, "config", "user.email", "do@localhost")
        if cach == "mot-minh": nk = mot_minh(kho, Path(d).resolve(), goc, S.PC)
        else:
            nk = S.chay_song_song(kho, Path(d).resolve(), goc); dau = time.monotonic()
            try: kq = S.gop(kho, Path(d).resolve(), goc); nk["du_an"] = kq["du_an"]
            except S.TuChoi as e: nk["gop_hong"] = str(e)[:1500]
            nk["giay_gop"] = round(time.monotonic() - dau, 1)
        da = nk.pop("du_an", None); nk.update(lan=lan, dat=not any("hong" in r for r in nk["phien"].values()) and "gop_hong" not in nk, diem=cham.cham(da) if da and "gop_hong" not in nk and not any("hong" in r for r in nk["phien"].values()) else None)
        return nk


def bang():
    ds = [json.loads(x) for x in NK.read_text(encoding="utf-8").splitlines()]; g = statistics.median; so = lambda n: f"{round(n):,}".replace(",", "."); ph = lambda v: str(round(v, 1)).replace(".", ",")
    cong = lambda r, k: sum(x.get(k, 0) for x in r["phien"].values()); d = lambda r, k: sum(r["diem"][k].values()) if r["diem"] else 0
    ra = ["# So ba phiên cùng lúc với một phiên\n", "Sinh bằng `python do.py --bang` từ [nhat-ky/do.jsonl](nhat-ky/do.jsonl), không sửa tay. Số ở bảng đầu là trung vị. Token gồm cả token đọc lại từ bộ nhớ đệm.\n",
          "| Cách | Lần đạt | Giây | Token | Ngữ cảnh lớn nhất | Giá quy đổi (USD) | Lỗi cấy vào mà bài thử bắt được | Lỗi có sẵn mà review chỉ ra |", "|---|---|---|---|---|---|---|---|"]
    for ten, c in (("Ba phiên cùng lúc, rồi gộp", "song-song"), ("Một phiên làm cả ba", "mot-minh")):
        v = [r for r in ds if r["cach"] == c]
        if v: ra.append(f"| {ten} | {sum(r['dat'] for r in v)}/{len(v)} | {so(g([r['giay'] + r.get('giay_gop', 0) for r in v]))} | {so(g([cong(r, 'token') for r in v]))} | {so(g([max(x['token_vao_lon_nhat'] for x in r['phien'].values()) for r in v]))} | {g([cong(r, 'usd') for r in v]):.2f} | {ph(g([d(r, 'bat_hong') for r in v]))}/{len(cham.HONG)} | {ph(g([d(r, 'thay_loi') for r in v]))}/{len(cham.CO_SAN)} |".replace(f"{g([cong(r, 'usd') for r in v]):.2f}", f"{g([cong(r, 'usd') for r in v]):.2f}".replace(".", ",")))
    ra += ["\n## Từng lần\n", "| Cách | Lần | Đạt | Giây cả lần | Từng phiên (giây) | Giây mọi phiên cùng chạy | Token | Ngữ cảnh lớn nhất | Bài thử bắt | Review chỉ ra |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in ds: ra.append(f"| {r['cach']} | {r['lan']} | {'đạt' if r['dat'] else 'không'} | {so(r['giay'] + r.get('giay_gop', 0))} | {', '.join(f'{v} {so(x['giay'])}' for v, x in r['phien'].items())} | {so(r['giay_cung_chay']) if 'giay_cung_chay' in r else ''} | {so(cong(r, 'token'))} | {so(max(x['token_vao_lon_nhat'] for x in r['phien'].values()))} | {d(r, 'bat_hong')} | {d(r, 'thay_loi')} |")
    if hong := [(r, v, x["hong"]) for r in ds for v, x in r["phien"].items() if "hong" in x] + [(r, "gộp", r["gop_hong"]) for r in ds if "gop_hong" in r]: ra += ["\n## Lần không đạt\n", *(f"- {r['cach']} lần {r['lan']}, {v}: {' '.join(h.split())[:300]}" for r, v, h in hong)]
    (O / "KET-QUA.md").write_text("\n".join(ra) + "\n", encoding="utf-8", newline="\n"); print("\n".join(ra))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); NK.parent.mkdir(exist_ok=True)
    if sys.argv[1:] == ["--bang"]: bang(); sys.exit()
    n, goc = int(sys.argv[1]), S.git(S.KHO, "rev-parse", sys.argv[2])
    for lan in range(1, n + 1):
        for cach in ("song-song", "mot-minh")[:: 1 if lan % 2 else -1]:
            nk = mot_lan(cach, goc, lan)
            with NK.open("a", encoding="utf-8", newline="\n") as f: f.write(json.dumps(nk, ensure_ascii=False) + "\n")
            print(cach, lan, "đạt" if nk["dat"] else "KHÔNG", nk["giay"], "giây", flush=True)
    bang()
