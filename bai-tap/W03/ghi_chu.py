"""Trợ lý viết ghi chú phát hành cho kho này.
  python ghi_chu.py                     từ bản đã đăng gần nhất tới origin/main
  python ghi_chu.py <tên> <tu> <den>    một khoảng tự chọn; tu là "-" nếu lấy từ commit đầu tiên
Ghi phat-hanh/<tên>.json, <tên>.md, mục lục phat-hanh/README.md và một dòng nhat-ky/chay.jsonl. Người phụ trách đọc lại rồi mới commit và đẩy lên.

git -> che bí mật -> mô hình viết -> cửa kiểm bằng mã -> phiên khác đối chiếu -> in ra
Câu nào không qua thì thay bằng nguyên lời commit. Mô hình tắt, hỏng hay quá hạn thì cả bản dùng nguyên lời commit: lúc nào cũng có ghi chú."""
import datetime, hashlib, json, re, sys, time
from pathlib import Path
import cua as C, thu_thap as T
from mo_hinh import ban_cli, goi as goi_that
O = Path(__file__).resolve().parent; PH = O / "phat-hanh"; KHO = "https://github.com/pthanhle0603-tech/Movie-AI"
CHU = {"type": "string"}; DS = lambda x: {"type": "array", "items": x}
def K(**p): return {"type": "object", "additionalProperties": False, "required": list(p), "properties": p}
LOAI = {"moi": "Mới", "sua_loi": "Sửa lỗi", "doi": "Thay đổi", "so_do": "Kết quả đo", "tai_lieu": "Tài liệu"}
KHUON_VIET = K(muc=DS(K(khu=DS(CHU), loai={"enum": list(LOAI)}, cau=CHU, commit=DS(CHU))), bo_qua=DS(K(commit=CHU, ly_do=CHU)))
KHUON_SO = K(ket_qua=DS(K(ma=CHU, ket={"enum": ["dung", "qua_loi", "khong_co"]}, ly_do=CHU)))
doc = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
def ghi(p, c): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(c, encoding="utf-8", newline="\n")
bam = lambda p: hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def nap(ban, goc=O):
    """Nạp một phiên bản. Tệp bị sửa sau khi khóa thì không chạy: muốn đổi lời dặn phải ra phiên bản mới."""
    if not re.fullmatch(r"\d+\.\d+\.\d+", ban): raise ValueError(f"tên phiên bản lạ: {ban!r}")
    d = goc / "phien-ban" / ban; ch = doc(d / "cau-hinh.json")
    for t, h in ch["bam"].items():
        if bam(d / t) != h: raise ValueError(f"{ban}/{t} đã bị sửa sau khi khóa")
    return ch | {"viet": (d / "viet.md").read_text(encoding="utf-8"), "doi_chieu": (d / "doi-chieu.md").read_text(encoding="utf-8")}


def cong_tac(goc=O):
    """Công tắc nằm trong kho. Tắt ở máy này hoặc tắt trên GitHub đều có tác dụng, nên tắt được bằng điện thoại."""
    o = [("máy này", doc(goc / "dang-dung.json"))]
    try: T.git("fetch", "-q", "origin", "main"); o.append(("GitHub", json.loads(T.git("show", "origin/main:bai-tap/W03/dang-dung.json"))))
    except (RuntimeError, ValueError, OSError, T.subprocess.SubprocessError): pass      # mất mạng, hoặc bản trên GitHub chưa có tệp này: dùng bản ở máy
    tat = [f"công tắc đang tắt ({n}): {x.get('ly_do') or 'không ghi lý do'}" for n, x in o if x.get("bat") is not True]
    return o[0][1]["phien_ban"], tat[0] if tat else ""


def lam(du, ch, goi=goi_that, tat=""):
    """Từ dữ liệu commit ra bản ghi chú (dict). Không đọc ghi tệp nào."""
    theo = {c["ma"]: c for c in du["commit"]}; dau = time.monotonic(); phien = []; chan = []; muc = []; qua = {}; ly = tat or ("" if theo else "không có commit nào")
    def hoi(he, tin, khuon, muc_nghi):
        con = ch["giay_toi_da"] - (time.monotonic() - dau)
        r = goi(he, tin, khuon, ch["model"], muc_nghi, min(ch["giay_moi_phien"], con), ch["usd_moi_phien"]) if con > 5 else {"nop": None, "loi": "hết giờ cho cả bản"}
        phien.append({x: r.get(x) for x in ("loi", "model", "token", "usd", "giay")}); return r["nop"]
    if not ly and len(theo) > ch["commit_toi_da"]: ly = f"{len(theo)} commit, quá trần {ch['commit_toi_da']} của một bản"
    if not ly:
        n = hoi(ch["viet"], "<commit>\n" + C.rao( "\n".join(f"{c['ma']} | phần: {', '.join(c['khu'])}" + (f" | {c['so_tep']} tệp, ví dụ: {', '.join(c['tep'][:4])}" if ch["xem_ten_tep"] else "") + f"\n  {c['tieu_de']}" + "".join(f"\n  {d}" for d in c["than"].splitlines()) for c in theo.values())) + "\n</commit>", KHUON_VIET, ch["muc"])
        if n is None: ly = phien[-1]["loi"]
        else:
            xet = []
            for m in n["muc"]:
                m["commit"] = list(dict.fromkeys(x[:7] for x in m["commit"])); m["khu"] = C.khu_that(m, theo); v = C.kiem_muc(m, theo); (chan.append({"cau": m["cau"], "commit": m["commit"], "vi": v, "boi": "mã"}) if v else xet.append(m))
            qua = {x["commit"][:7]: x["ly_do"] for x in n["bo_qua"] if x["commit"][:7] in theo and not C.kiem_cau(x["ly_do"].ljust(10), list(theo.values()))}
            so = [(f"M{i}", m["cau"], m["commit"]) for i, m in enumerate(xet, 1)]
            if so:
                r = hoi(ch["doi_chieu"], "<muc>\n" + C.rao("\n".join(f"{a}. Câu: {b}\n" + "".join(f"  commit {x} (chạm tới: {', '.join(theo[x]['khu'])}): {theo[x]['tieu_de']}" + (f" {theo[x]['than']}" if theo[x]["than"] else "") + "\n" for x in c) for a, b, c in so)) + "</muc>", KHUON_SO, ch["muc_doi_chieu"])
                if r is None: ly, xet, qua = "phiên đối chiếu: " + phien[-1]["loi"], [], {}
                else:
                    ket = {x["ma"]: x for x in r["ket_qua"]}; hong = {a: (ket.get(a) or {"ket": "", "ly_do": "không có kết quả đối chiếu"}) for a, _, _ in so}; hong = {a: x for a, x in hong.items() if x["ket"] != "dung"}
                    chan += [{"cau": b, "commit": c, "vi": hong[a]["ly_do"], "boi": "đối chiếu"} for a, b, c in so if a in hong]; muc = [m for i, m in enumerate(xet, 1) if f"M{i}" not in hong]
    co = {x for m in muc for x in m["commit"]}; qua = {x: l for x, l in qua.items() if x not in co}
    return {**du, "phien_ban": ch["phien_ban"], "model": ch["model"], "muc": muc, "bo_qua": [{"commit": x, "ly_do": l} for x, l in qua.items()], "tho": [x for x in theo if x not in co and x not in qua], "ket": "tho" if ly else "mot-phan" if chan else "ai", "ly_do": ly, "chan": chan, "phien": phien, "giay": round(time.monotonic() - dau, 1)}


def in_ra(k, ten):
    """Bản Markdown, dựng hoàn toàn bằng mã từ dữ liệu."""
    theo = {c["ma"]: c for c in k["commit"]}; lk = lambda ds: ", ".join(f"[`{x}`]({KHO}/commit/{x})" for x in ds); ngay = sorted(c["ngay"] for c in k["commit"]); moi = set(k["moi"])
    ra = [f"# Ghi chú phát hành {ten}", "", f"{len(theo)} commit" + (f", {ngay[0]} tới {ngay[-1]}" if ngay else "") + (f", không kể {k['gop']} commit gộp nhánh" if k["gop"] else "") + ".", ""]
    khu = sorted({x for c in k["commit"] for x in c["khu"]} - {"chung"}); cu = [x for x in khu if x not in moi]; them = [x for x in khu if x in moi]
    ra += [x for de, ds in (("Đã có, nay thay đổi", cu), ("Mới", them)) if ds for x in (f"**{de}:** {', '.join(map(C.an, ds))}.", "")]      # lấy từ git, không phải lời mô hình
    def phan(ds): return C.an(', '.join(ds[:4])) + (f" và {len(ds) - 4} phần khác" if len(ds) > 4 else "")
    dong = lambda m: f"- **{phan(m['khu'])}** ({LOAI[m['loai']]}): {C.an(m['cau'])} {lk(m['commit'])}"
    cu = [m for m in k["muc"] if set(m["khu"]) - moi - {"chung"}]; them = [m for m in k["muc"] if m not in cu and set(m["khu"]) & moi]; chung = [m for m in k["muc"] if m not in cu and m not in them]
    for de, ds in (("Phần đã có, nay thay đổi: nên xem lại", cu), ("Phần mới", them), ("Việc chung của kho", chung)): ra += [f"## {de}", "", *map(dong, ds), ""] if ds else []
    if k["tho"]: ra += ["## Nguyên lời commit", "", *([f"Bản này không có câu nào do mô hình viết. Lý do: {C.an(k['ly_do'])}.", ""] if k["ket"] == "tho" else []), *(f"- {C.an(theo[x]['tieu_de'])} ({phan(theo[x]['khu'])}) {lk([x])}" for x in k["tho"]), ""]
    if k["bo_qua"]: ra += ["## Lược bớt", "", *(f"- {phan(theo[x['commit']]['khu'])}: {C.an(x['ly_do'])} {lk([x['commit']])}" for x in k["bo_qua"]), ""]
    return "\n".join(ra + ["---", "", ("Câu chữ do AI viết" if k["muc"] else "Ghi bằng mã") + f", phiên bản {k['phien_ban']}" + (f", model `{k['model']}`" if k["muc"] else "") + f". [Ghi chú sai hay khó hiểu? Góp ý ở đây]({KHO}/issues/new?template=gop-y-ghi-chu.yml&title=%5Bghi-chu%5D+{ten}).", ""])


def muc_luc(ph=PH):
    ds = sorted((doc(t) | {"ten": t.stem} for t in ph.glob("*.json")), key=lambda k: k["luc"], reverse=True); tt = {"ai": "AI viết, qua hết cửa kiểm", "mot-phan": "AI viết, có câu bị thay", "tho": "nguyên lời commit"}
    return "# Ghi chú phát hành của kho\n\n| Bản | Commit | Cách viết |\n|---|---|---|\n" + "".join(f"| [{k['ten']}]({k['ten']}.md) | {len(k['commit'])} | {tt[k['ket']]}{' (đã rút bản AI)' if k.get('rut') else ''} |\n" for k in ds)


def dang(ten, k, goc=O):
    if not re.fullmatch(r"[0-9a-z][0-9a-z.-]{2,40}", ten): raise ValueError(f"tên bản không hợp lệ: {ten!r}")
    k = {"luc": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), **k}; ph = goc / "phat-hanh"; ghi(ph / f"{ten}.json", json.dumps(k, ensure_ascii=False, indent=1) + "\n"); ghi(ph / f"{ten}.md", in_ra(k, ten)); ghi(ph / "README.md", muc_luc(ph)); return k


def nhat_ky(ten, k, cli, goc=O):
    d = {"luc": k["luc"], "ten": ten, "phien_ban": k["phien_ban"], "model": k["model"], "model_chay": sorted({m for p in k["phien"] for m in p["model"] or []}), "cli": cli, "commit": len(k["commit"]), "ket": k["ket"], "ly_do": k["ly_do"], "muc": len(k["muc"]), "chan": len(k["chan"]), "giay": k["giay"], "token": sum(p["token"] or 0 for p in k["phien"]), "usd": round(sum(p["usd"] or 0 for p in k["phien"]), 5), "phien": len(k["phien"])}
    (goc / "nhat-ky").mkdir(exist_ok=True)
    with open(goc / "nhat-ky/chay.jsonl", "a", encoding="utf-8", newline="\n") as f: f.write(json.dumps(d, ensure_ascii=False) + "\n")
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ban, tat = cong_tac(); ch = nap(ban)
    if len(sys.argv) == 4: ten, tu, den = sys.argv[1:]; tu = "" if tu == "-" else tu
    elif len(sys.argv) == 1:
        cu = sorted((doc(t) for t in PH.glob("*.json")), key=lambda k: k["luc"]); tu, den = cu[-1]["den"] if cu else "", "origin/main"; ten = datetime.date.today().isoformat()
        while (PH / f"{ten}.json").exists(): a, _, b = ten.partition("."); ten = f"{a}.{int(b or 1) + 1}"
    else: sys.exit(__doc__)
    du = T.thu_thap(tu, den)
    if not du["commit"]: sys.exit("Không có gì mới để ghi chú.")
    k = dang(ten, lam(du, ch, tat=tat)); d = nhat_ky(ten, k, ban_cli()); print(in_ra(k, ten)); print(json.dumps(d, ensure_ascii=False))
    for x in k["chan"]: print(f"ĐÃ CHẶN ({x['boi']}): {x['cau']}\n   vì {x['vi']}")
