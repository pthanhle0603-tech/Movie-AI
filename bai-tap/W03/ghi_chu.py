"""Trợ lý viết ghi chú phát hành cho kho này.
  python ghi_chu.py                     từ bản đã đăng gần nhất tới origin/main
  python ghi_chu.py <tên> <tu> <den>    một khoảng tự chọn; tu là "-" nếu lấy từ commit đầu tiên
Ghi phat-hanh/<tên>.json, <tên>.md, mục lục phat-hanh/README.md và một dòng nhat-ky/chay.jsonl. Người phụ trách đọc lại rồi mới commit và đẩy lên.

git -> che bí mật -> mô hình viết -> cửa kiểm bằng mã -> phiên khác đối chiếu -> in ra
Câu nào không qua thì thay bằng nguyên lời commit. Mô hình tắt, hỏng hay quá hạn thì cả bản dùng nguyên lời commit: lúc nào cũng có ghi chú."""
import concurrent.futures as cf, datetime, hashlib, inspect, json, re, sys, time
from pathlib import Path
import cua as C, thu_thap as T
from mo_hinh import ban_cli, goi as goi_that
O = Path(__file__).resolve().parent; PH = O / "phat-hanh"; KHO = "https://github.com/pthanhle0603-tech/Movie-AI"
CHU = {"type": "string"}; DS = lambda x: {"type": "array", "items": x}
def K(**p): return {"type": "object", "additionalProperties": False, "required": list(p), "properties": p}
LOAI = {"moi": "Mới", "sua_loi": "Sửa lỗi", "doi": "Thay đổi", "so_do": "Kết quả đo", "tai_lieu": "Tài liệu"}
KHUON_VIET = K(muc=DS(K(khu=DS(CHU), loai={"enum": list(LOAI)}, cau=CHU, commit=DS(CHU))), bo_qua=DS(K(commit=CHU, ly_do=CHU)))
KHUON_SO = K(ket_qua=DS(K(ma=CHU, ly_do=CHU, ket={"enum": ["dung", "qua_loi", "khong_co"]})))      # lý do đứng trước: bắt chọn trước thì có lúc nó lập luận là đúng mà ô chọn lại ghi sai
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


class LechBan(Exception): pass


def trang_thai(goc=O):
    """Đọc tệp công tắc ở máy. Hỏng thì coi là tắt, phiên bản lấy từ nhật ký vận hành."""
    try: d = doc(goc / "dang-dung.json"); nap(d["phien_ban"], goc); return d
    except (ValueError, KeyError, TypeError, OSError) as e:
        p = goc / "nhat-ky/van-hanh.jsonl"; cu = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
        if not cu: raise ValueError("tệp công tắc hỏng và chưa có nhật ký vận hành")
        return {"bat": False, "phien_ban": cu[-1]["sau"], "ly_do": f"tệp công tắc hoặc phiên bản hỏng ({type(e).__name__})", "hong": True}


def cong_tac(goc=O):
    """Công tắc nằm trong kho. Tắt ở máy này hoặc tắt trên GitHub đều có tác dụng, nên tắt được bằng điện thoại."""
    o = [("máy này", trang_thai(goc))]
    try: T.git("fetch", "-q", "origin", "main")
    except (RuntimeError, OSError, T.subprocess.SubprocessError): print("CẢNH BÁO: không hỏi được GitHub, dùng trạng thái lấy về lần trước", file=sys.stderr)
    try: xa = T.git("show", "origin/main:bai-tap/W03/dang-dung.json")
    except (RuntimeError, OSError, T.subprocess.SubprocessError): xa = None
    if xa is not None:
        try: x = json.loads(xa); o.append(("GitHub", x if isinstance(x, dict) else {"ly_do": "tệp công tắc hỏng"}))
        except ValueError: o.append(("GitHub", {"ly_do": "tệp công tắc hỏng"}))      # không đọc được công tắc thì coi là tắt
    tat = [f"công tắc đang tắt ({n}): {x.get('ly_do') or 'không ghi lý do'}" for n, x in o if x.get("bat") is not True]
    if not tat and len({x.get("phien_ban") for _, x in o}) > 1: raise LechBan(f"máy này đang đặt phiên bản {o[0][1]['phien_ban']}, GitHub đặt {o[1][1].get('phien_ban')}. Kéo về hoặc đẩy lên cho khớp rồi chạy lại")
    return o[0][1]["phien_ban"], tat[0] if tat else ""


def moc(dens, dich):
    """Trong các điểm cuối đã ghi chú, điểm gần dich nhất. Không dựa vào giờ ghi: ghi lại một bản cũ không được kéo mốc lùi về."""
    return min(dens, key=lambda d: int(T.git("rev-list", "--count", f"{d}..{dich}")), default="")


def lam_doan(ds, hoi, ch):
    """Một đoạn commit: viết, kiểm bằng mã, đối chiếu. -> (mục được đăng, lược bớt, câu bị chặn, lý do hỏng cả đoạn)"""
    theo = {c["ma"]: c for c in ds}; nhan = {x: f"C{i}" for i, x in enumerate(theo, 1)}; nguoc = {b: a for a, b in nhan.items()}; chan = []; xet = []      # mô hình chép sai mã commit, nên chỉ cho nó thấy nhãn ngắn
    n, loi = hoi(ch["viet"], "<commit>\n" + C.rao("\n".join(f"{nhan[c['ma']]} | phần: {', '.join(c['khu'])}" + (f" | {c['so_tep']} tệp, ví dụ: {', '.join(c['tep'][:4])}" if ch["xem_ten_tep"] else "") + f"\n  {c['tieu_de']}" + "".join(f"\n  {d}" for d in c["than"].splitlines()) for c in ds)) + "\n</commit>", KHUON_VIET, ch["muc"])
    if n is None: return [], {}, [], loi
    for m in n["muc"]:
        m["cau"] = m["cau"].replace("[đã che]", "(đã che)"); m["commit"] = list(dict.fromkeys(nguoc.get(x.strip(), x[:20]) for x in m["commit"])); m["khu"] = C.khu_that(m, theo); v = C.kiem_muc(m, theo); (chan.append({"cau": m["cau"], "commit": m["commit"], "vi": v, "boi": "mã"}) if v else xet.append(m))
    qua = {nguoc[x["commit"].strip()]: x["ly_do"] for x in n["bo_qua"] if x["commit"].strip() in nguoc and not C.kiem_cau(x["ly_do"].ljust(10), ds)}
    if not xet: return [], qua, chan, ""
    r, loi = hoi(ch["doi_chieu"], "<muc>\n" + C.rao("\n".join(f"M{i}. Câu: {m['cau']}\n" + "".join(f"  commit {nhan[x]} (chạm tới: {', '.join(theo[x]['khu'])}): {theo[x]['tieu_de']} {theo[x]['than']}\n" for x in m["commit"]) for i, m in enumerate(xet, 1))) + "</muc>", KHUON_SO, ch["muc_doi_chieu"])
    if r is None: return [], {}, chan, "phiên đối chiếu: " + loi
    ket = {x["ma"]: x for x in r["ket_qua"]}; giu = []
    for i, m in enumerate(xet, 1):
        x = ket.get(f"M{i}") or {"ket": "", "ly_do": "không có kết quả đối chiếu"}; (giu.append(m) if x["ket"] == "dung" else chan.append({"cau": m["cau"], "commit": m["commit"], "vi": x["ly_do"], "boi": "đối chiếu"}))
    return giu, qua, chan, ""


def lam(du, ch, goi=goi_that, tat=""):
    """Từ dữ liệu commit ra bản ghi chú (dict). Không đọc ghi tệp nào. Nhiều commit thì chia đoạn, làm song song: thời gian không tăng theo số commit."""
    cm = du["commit"]; loi = {c["ma"]: f"{c['tieu_de']}\n{c['than']}" for c in cm}; la = {m for m, s in loi.items() if C.KHONG_DUA.search(s) or ch.get("chi_tieng_viet") and not C.la_tieng_viet(s)}; dua = [c for c in cm if c["ma"] not in la]; dau = time.monotonic(); phien = []; n = ch["commit_moi_doan"]; doan = [dua[i:i + n] for i in range(0, len(dua), n)]
    def hoi(he, tin, khuon, muc_nghi):
        con = ch["giay_toi_da"] - (time.monotonic() - dau)
        r = goi(he, tin, khuon, ch["model"], muc_nghi, min(ch["giay_moi_phien"], con), ch["usd_moi_phien"]) if con > 5 else {"nop": None, "loi": "hết giờ cho cả bản"}
        phien.append({x: r.get(x) for x in ("loi", "model", "token", "usd", "giay")}); return r["nop"], r["loi"]
    ly = tat or ("" if dua else "không có commit nào đưa được cho mô hình" if cm else "không có commit nào") or (f"{len(cm)} commit, quá trần {ch['commit_toi_da']} của một bản" if len(cm) > ch["commit_toi_da"] else ""); kq = []
    if not ly:
        with cf.ThreadPoolExecutor(ch["song_song"]) as ex: kq = list(ex.map(lambda d: lam_doan(d, hoi, ch), doan))
    muc = [m for x in kq for m in x[0]]; chan = [c for x in kq for c in x[2]]; bi_chan = {x for c in chan for x in c["commit"]}; hong = [x[3] for x in kq if x[3]]; co = {x for m in muc for x in m["commit"]}; qua = {a: b for x in kq for a, b in x[1].items() if a not in co}; ly = ly or "; ".join(dict.fromkeys(hong))
    return {**du, "phien_ban": ch["phien_ban"], "model": ch["model"], "muc": muc, "bo_qua": [{"commit": x, "ly_do": l} for x, l in qua.items()], "tho": [c["ma"] for c in cm if c["ma"] not in co and c["ma"] not in qua or c["ma"] in bi_chan],
            "ket": "tho" if ly and len(hong) == len(kq) else "mot-phan" if chan or hong or la else "ai", "ly_do": ly, "doan": len(kq), "doan_hong": len(hong), "chan": chan, "khong_dua": sorted(la), "phien": phien, "giay": round(time.monotonic() - dau, 1)}


def bam_ma(ch):
    """Băm cấu hình và những đoạn mã quyết định câu chữ. Đổi một trong số này thì kết quả đánh giá cũ hết hiệu lực."""
    return hashlib.sha256("\n".join([*(inspect.getsource(f) for f in (lam_doan, lam, C.nguon, C.kiem_cau, C.khu_that, C.kiem_muc, C.la_tieng_viet)), *(x.pattern for x in (C.CAM, C.NHAN_QUA, C.CO_LY_DO, C.KHONG_DUA, C.TIENG_VIET, T.BI_MAT)), json.dumps([C.MANH, C.SO_CHU, KHUON_VIET, KHUON_SO, ch], sort_keys=True, ensure_ascii=False)]).replace("\r\n", "\n").encode()).hexdigest()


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
    if k["tho"]: ra += ["## Nguyên lời commit", "", *([f"{'Bản này không có câu nào do mô hình viết' if k['ket'] == 'tho' else 'Có phần mô hình không viết được'}. Lý do: {C.an(k['ly_do'])}.", ""] if k["ly_do"] else []), *([f"{len(k['khong_dua'])} commit không đưa cho mô hình: không phải tiếng Việt, hoặc có dáng mệnh lệnh.", ""] if k["khong_dua"] else []), *(f"- {C.an(theo[x]['tieu_de'])} ({phan(theo[x]['khu'])}) {lk([x])}" for x in k["tho"]), ""]
    if k["bo_qua"]: ra += ["## Lược bớt", "", "Mô hình xếp các commit này vào việc lặt vặt. Dưới đây là nguyên lời commit.", "", *(f"- {phan(theo[x['commit']]['khu'])}: {C.an(theo[x['commit']]['tieu_de'])} {lk([x['commit']])}" for x in k["bo_qua"]), ""]
    return "\n".join(ra + ["---", "", ("Câu chữ do AI viết" if k["muc"] else "Ghi bằng mã") + f", phiên bản {k['phien_ban']}" + (f", model `{k['model']}`" if k["muc"] else "") + f". [Ghi chú sai hay khó hiểu? Góp ý ở đây]({KHO}/issues/new?template=gop-y-ghi-chu.yml&title=%5Bghi-chu%5D+{ten}).", ""])


def muc_luc(ph=PH):
    ds = sorted((doc(t) | {"ten": t.stem} for t in ph.glob("*.json")), key=lambda k: (max(c["ngay"] for c in k["commit"]), [int(x) if x.isdigit() else 0 for x in re.split(r"[-.]", k["ten"])]), reverse=True); tt = {"ai": "AI viết, qua hết cửa kiểm", "mot-phan": "AI viết, có chỗ thay bằng nguyên lời commit", "tho": "nguyên lời commit"}
    return "# Ghi chú phát hành của kho\n\n| Bản | Commit | Cách viết |\n|---|---|---|\n" + "".join(f"| [{k['ten']}]({k['ten']}.md) | {len(k['commit'])} | {tt[k['ket']]}{' (đã rút bản AI)' if k.get('rut') else ''} |\n" for k in ds)


def dang(ten, k, goc=O):
    if not re.fullmatch(r"[0-9a-z][0-9a-z.-]{2,40}", ten): raise ValueError(f"tên bản không hợp lệ: {ten!r}")
    k = {"luc": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), **k}; ph = goc / "phat-hanh"; ghi(ph / f"{ten}.json", json.dumps(k, ensure_ascii=False, indent=1) + "\n"); ghi(ph / f"{ten}.md", in_ra(k, ten)); ghi(ph / "README.md", muc_luc(ph)); return k


def nhat_ky(ten, k, cli, goc=O):
    d = {"luc": k["luc"], "ten": ten, "phien_ban": k["phien_ban"], "model": k["model"], "model_chay": sorted({m for p in k["phien"] for m in p["model"] or []}), "cli": cli, "commit": len(k["commit"]), "ket": k["ket"], "ly_do": k["ly_do"], "doan": k["doan"], "doan_hong": k["doan_hong"], "muc": len(k["muc"]), "chan": len(k["chan"]), "giay": k["giay"], "token": sum(p["token"] or 0 for p in k["phien"]), "usd": round(sum(p["usd"] or 0 for p in k["phien"]), 5), "phien": len(k["phien"])}
    (goc / "nhat-ky").mkdir(exist_ok=True)
    with open(goc / "nhat-ky/chay.jsonl", "a", encoding="utf-8", newline="\n") as f: f.write(json.dumps(d, ensure_ascii=False) + "\n")
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); 
    from van_hanh import dat_chua
    def xem():
        try: ban, tat = cong_tac(); return nap(ban), tat or dat_chua(ban, O)      # bản chưa đạt, hay cấu hình và mã đã đổi từ lúc đánh giá: không gọi mô hình
        except (LechBan, ValueError, OSError) as e: sys.exit(f"KHÔNG CHẠY: {e}")
    ch, tat = xem()
    if len(sys.argv) == 4: ten, tu, den = sys.argv[1:]; tu = "" if tu == "-" else tu
    elif len(sys.argv) == 1:
        den = T.git("rev-parse", "--short=7", "origin/main").strip(); tu = moc([doc(t)["den"] for t in PH.glob("*.json")], den); ten = datetime.date.today().isoformat()
    else: sys.exit(__doc__)
    khoang = [x for a, b in T.chia(tu, den, ch["commit_toi_da"]) if (x := T.thu_thap(a, b))["commit"]]
    if not khoang: sys.exit("Không có gì mới để ghi chú.")
    for i, du in enumerate(khoang):      # dài quá trần thì thành nhiều bản liền nhau
        while (i or len(sys.argv) == 1) and (PH / f"{ten}.json").exists(): a, _, b = ten.partition("."); ten = f"{a}.{int(b or 1) + 1}"
        if i: ch, tat = xem()      # công tắc có thể vừa bị tắt trong lúc viết bản trước
        k = dang(ten, lam(du, ch, tat=tat)); d = nhat_ky(ten, k, ban_cli()); print(in_ra(k, ten)); print(json.dumps(d, ensure_ascii=False))
        for x in k["chan"]: print(f"ĐÃ CHẶN ({x['boi']}): {x['cau']}\n   vì {x['vi']}")
