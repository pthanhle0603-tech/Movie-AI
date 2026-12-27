"""Dọn đồ thừa của xưởng phim. Không xóa hẳn thứ gì: chỉ chuyển vào .cong-cu/thung-rac/ và chuyển lại được.
  python don.py xem  <phạm vi>          liệt kê, không đổi gì, in mã của danh sách
  python don.py don  <phạm vi> <mã>     chuyển đúng danh sách đã xem; danh sách đổi thì từ chối
  python don.py hoan <lần dọn>          chuyển mọi thứ của lần đó về chỗ cũ, không ghi đè
Phạm vi: tat-ca, một tập (tap/01), hoặc đúng một thư mục (tap/01/giong/nhap). Món ngoài danh sách thì bị từ chối và không có mã.
Mã thoát: 0 xong, 1 làm dở vì tệp đang bị giữ, 2 từ chối và chưa đổi gì."""
import hashlib, json, os, re, sys, time
from pathlib import Path
GOC = Path(__file__).resolve().parents[4]; RAC = GOC / ".cong-cu/thung-rac"
TAP = re.compile(r"tap/\d{2}"); LAN = re.compile(r"\d{8}-\d{6}")
# Chỉ những thư mục khớp nguyên đường dẫn ở đây mới được đụng tới, và chỉ khi bên trong toàn đuôi tệp đã biết.
LUAT = [("đo tiếng cũ", re.compile(r"tap/\d{2}/kiem/dong-bo-\d{4}-\d{6}"), {".jpg", ".png", ".html", ".json"}),
        ("nháp giọng", re.compile(r"tap/\d{2}/giong/nhap"), {".wav"}),
        ("tệp tạm Python", re.compile(r"(\.claude/skills|bai-tap)/([\w-]+/)+__pycache__"), {".pyc"})]


class TuChoi(Exception): pass


def la_lien_ket(p): return p.is_symlink() or getattr(os.path, "isjunction", lambda _: False)(p)


def soat(duong):
    """Đường dẫn phải khớp một luật và không đi qua liên kết nào, để không bị dẫn ra ngoài xưởng."""
    for ten, mau, duoi in LUAT:
        if mau.fullmatch(duong): break
    else: raise TuChoi(f"{duong} không nằm trong danh sách được dọn")
    p = GOC
    for phan in duong.split("/"):
        p /= phan
        if la_lien_ket(p): raise TuChoi(f"{duong} đi qua một liên kết sang chỗ khác")
    return ten, duoi


def tep(thu_muc):
    for g, con, ten in os.walk(thu_muc):
        for t in con + ten:
            if la_lien_ket(Path(g, t)): raise TuChoi(f"bên trong có liên kết: {t}")
        yield from (Path(g, t) for t in ten)


def cac_tap(pham_vi):
    if (m := re.fullmatch(r"(tap/\d{2})/giong/nhap", pham_vi)) and chua_ghep(GOC / m[1]): pham_vi = m[1]        # để in được lý do GIỮ LẠI
    if pham_vi == "tat-ca": return [p for p in sorted((GOC / "tap").glob("[0-9][0-9]")) if p.is_dir()]
    if TAP.fullmatch(pham_vi) and (GOC / pham_vi).is_dir(): return [GOC / pham_vi]
    raise TuChoi(f"{pham_vi} {co_that(pham_vi)}không nằm trong danh sách được dọn. Người dùng muốn bỏ thì tự xóa bằng tay. Báo lại đúng câu này rồi dừng: đừng chạy xem cho cả tập, đừng gợi ý dọn món khác")


def co_that(d):
    """Người dùng hay gọi tắt tên tệp. Nói rõ tệp thật là gì để agent khỏi đi tìm tiếp. Chỉ nhìn trong tap/."""
    if not re.fullmatch(r"tap/\d{2}(/[\w-]+)*/[\w-]+(\.\w+)?", d) or la_lien_ket(GOC / d): return ""
    if (GOC / d).exists(): return ""
    gan = sorted(p.name for p in (GOC / d).parent.glob(Path(d).name + ".*"))
    return f"(tệp thật là {', '.join(gan)}) " if gan else "(không có tệp này) "


def chua_ghep(t): return (t / "giong/nhap").is_dir() and not (t / "loi.wav").is_file()      # chưa ghép giọng thì nháp còn cần


def ung_vien(pham_vi):
    for t in cac_tap(pham_vi):
        db = sorted((p for p in t.glob("kiem/dong-bo-*") if p.is_dir()), key=lambda p: (p.stat().st_mtime, p.name))
        yield from db[:-1]                                   # luôn giữ lần đo mới nhất
        if (t / "giong/nhap").is_dir() and not chua_ghep(t): yield t / "giong/nhap"
    if pham_vi == "tat-ca":
        for g in (".claude/skills", "bai-tap"): yield from sorted(p for p in (GOC / g).rglob("__pycache__") if p.is_dir())


def lap(pham_vi):
    """Trả về (danh sách, thứ bỏ qua, mã). Mã đổi khi có tệp nào thêm, bớt, đổi cỡ hay đổi giờ sửa."""
    ds, bo, bam = [], [], hashlib.sha256(pham_vi.encode())
    mot = next((p for p in ung_vien("tat-ca") if p.relative_to(GOC).as_posix() == pham_vi), None)         # người dùng chỉ đích danh một thư mục
    for p in [mot] if mot else ung_vien(pham_vi):
        d = p.relative_to(GOC).as_posix()
        try:
            ten, duoi = soat(d); ts = sorted(tep(p)); la = [t.name for t in ts if t.suffix.lower() not in duoi]
            if la: raise TuChoi(f"có tệp lạ bên trong: {la[0]}")
        except TuChoi as e: bo.append((d, str(e))); continue
        so = [t.stat() for t in ts]; ds.append({"duong": d, "loai": ten, "so_tep": len(ts), "byte": sum(s.st_size for s in so)}); bam.update(f"\n{d}/".encode())
        for t, s in zip(ts, so): bam.update(f"\n{t.relative_to(GOC).as_posix()}|{s.st_size}|{s.st_mtime_ns}".encode())
    return ds, bo, bam.hexdigest()[:10]


co = lambda b: f"{b / 1048576:.1f} MB" if b >= 1048576 else f"{b / 1024:.0f} KB"


def xem(pham_vi):
    pham_vi = pham_vi.rstrip("/"); ds, bo, ma = lap(pham_vi)
    for x in ds: print(f"{x['duong']} | {x['loai']} | {x['so_tep']} tệp | {co(x['byte'])}")
    for d, vi in bo: print(f"BỎ QUA {d}: {vi}")
    for t in cac_tap(pham_vi) if pham_vi == "tat-ca" or not ds else []:
        if chua_ghep(t): print(f"GIỮ LẠI tap/{t.name}/giong/nhap: tập này chưa ghép giọng (chưa có loi.wav) nên bản nháp còn cần")
    if ds: print(f"TỔNG {len(ds)} thư mục, {co(sum(x['byte'] for x in ds))}. MÃ {ma}\nChưa đổi gì. Đưa danh sách cho người dùng xem và chờ họ đồng ý rồi mới chạy: don {pham_vi} {ma}")
    else: print("Không có gì để dọn.")
    lan = sorted(p.name for p in RAC.glob("*") if LAN.fullmatch(p.name)) if RAC.is_dir() and not la_lien_ket(RAC) else []
    for l in lan: print(f"Đã dọn trước đây: {l} ({', '.join(x['duong'] for x in doc_so(l))})")


def thung_rac():
    for p in (GOC / ".cong-cu", RAC):
        if la_lien_ket(p): raise TuChoi("thùng rác là một liên kết sang chỗ khác")


def doc_so(lan):
    try:
        so = json.loads((RAC / lan / "so.json").read_text(encoding="utf-8")); assert isinstance(so, list) and all(isinstance(x["duong"], str) for x in so); return so
    except (OSError, ValueError, KeyError, TypeError, AssertionError): return []


def don(pham_vi, ma):
    thung_rac(); ds, _, moi = lap(pham_vi)
    if not ds: raise TuChoi("không có gì để dọn")
    if ma != moi: raise TuChoi("mã không khớp danh sách hiện tại. Chạy lại xem, đưa danh sách mới cho người dùng và hỏi lại")
    lan = time.strftime("%Y%m%d-%H%M%S"); cho = RAC / lan; RAC.mkdir(parents=True, exist_ok=True)
    try: cho.mkdir()
    except FileExistsError: raise TuChoi("vừa có một lần dọn khác, chờ một giây rồi chạy lại") from None
    (cho / "so.json").write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")       # ghi sổ trước, đứt giữa chừng vẫn lấy lại được
    loi = chuyen([(GOC / x["duong"], cho / str(i)) for i, x in enumerate(ds)])
    print(f"Đã chuyển {len(ds) - len(loi)}/{len(ds)} thư mục vào .cong-cu/thung-rac/{lan}. Lấy lại: hoan {lan}"); return loi


def hoan(lan):
    thung_rac()
    if not LAN.fullmatch(lan) or not (so := doc_so(lan)) or la_lien_ket(RAC / lan): raise TuChoi("không có lần dọn này, hoặc sổ của nó hỏng")
    viec = []
    for i, x in enumerate(so):
        soat(x["duong"]); tu, den = RAC / lan / str(i), GOC / x["duong"]
        if not tu.is_dir(): continue                                     # lần dọn hay lần lấy lại trước làm dở
        if den.exists(): raise TuChoi(f"{x['duong']} đang có bản mới, không ghi đè")
        viec.append((tu, den))
    if not viec: raise TuChoi("lần dọn này đã lấy lại hết rồi")
    loi = chuyen(viec); print(f"Đã lấy lại {len(viec) - len(loi)}/{len(viec)} thư mục về chỗ cũ.")
    if not loi: (RAC / lan / "so.json").rename(RAC / lan / "so-da-hoan.json")
    return loi


def chuyen(viec):
    loi = []
    for tu, den in viec:
        try: den.parent.mkdir(parents=True, exist_ok=True); tu.rename(den)      # đổi tên trong cùng ổ đĩa: hoặc xong cả thư mục, hoặc không đổi gì
        except OSError as e: loi.append(tu); print(f"CHƯA CHUYỂN ĐƯỢC {tu.relative_to(GOC).as_posix()}: {e.strerror}")
    return loi


def main():
    sys.stdout.reconfigure(encoding="utf-8"); lenh, so_ts = {"xem": (xem, 1), "don": (don, 2), "hoan": (hoan, 1)}.get((sys.argv[1:] or [""])[0], (None, 0))
    try:
        if not lenh or len(sys.argv) - 2 != so_ts: raise TuChoi("cú pháp: xem <phạm vi> | don <phạm vi> <mã> | hoan <lần dọn>")
        sys.exit(1 if lenh(*sys.argv[2:]) else 0)
    except TuChoi as e: print(f"TỪ CHỐI: {e}"); sys.exit(2)


if __name__ == "__main__": main()
