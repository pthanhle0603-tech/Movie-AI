"""Kế hoạch và tiến độ trên đĩa. Tắt máy lúc nào thì trên đĩa cũng còn một bản trọn vẹn.

  ke-hoach.json   mục tiêu và các bước. Ghi một lần, có mã băm, không sửa nữa.
  tien-do.json    bước nào xong, đang ở điểm dừng nào, đã tốn bao nhiêu. Ghi lại sau mỗi việc.
  KE-HOACH.md     hai tệp trên viết lại cho người đọc.
  diem-dung/N/    bản chép mã sau bước N. diem-dung/0 là lúc chưa làm gì.
  bo-do/          tệp dở bị bỏ khi chạy tiếp, giữ lại phòng khi người dùng có sửa trong đó.
  .khoa           tiến trình đang chạy giữ khóa tệp này. Hệ điều hành tự nhả khi tiến trình chết.

Thứ tự ghi: chép mã vào điểm dừng mới, rồi mới đổi tien-do.json trỏ sang nó. tien-do.json là nơi duy nhất quyết định bước nào đã xong."""
import hashlib, json, os, shutil, time
from pathlib import Path


PHIEN_BAN = 3
class HongTrangThai(Exception): pass
def bam(b): return hashlib.sha256(b).hexdigest()


def ghi_tron(tep, chu):
    """Ghi ra tệp tạm, đẩy xuống đĩa, rồi đổi tên đè lên: người đọc thấy bản cũ hoặc bản mới, không thấy bản dở."""
    tam = tep.with_name(tep.name + ".tam")
    with open(tam, "w", encoding="utf-8", newline="\n") as f: f.write(chu); f.flush(); os.fsync(f.fileno())
    doi_ten(tam, tep)


def doi_ten(tam, tep):
    for lan in range(20):
        try: os.replace(tam, tep); return
        except PermissionError:                     # Windows: chương trình khác (trình diệt virus) đang giữ tệp
            if lan == 19: raise
            time.sleep(.05)


def soat_tien_do(t):
    """tien-do.json đọc được chưa chắc dùng được. Trả câu nói chỗ sai, hoặc None."""
    if not isinstance(t, dict): return "không phải một đối tượng"
    if t.get("phien_ban") != PHIEN_BAN: return f"phien_ban là {t.get('phien_ban')!r}, cần {PHIEN_BAN}"
    if t.get("giai_doan") not in ("chuan_bi", "lap_ke_hoach", "lam"): return f"giai_doan lạ: {t.get('giai_doan')!r}"
    if thieu := [k for k in ("dang_lam", "dang_goi", "bam_goc") if k not in t]: return f"thiếu {', '.join(thieu)}"
    for k in ("xong_toi", "token", "luot", "lan_chay"):
        if type(t.get(k)) is not int or t[k] < 0: return f"{k} phải là số nguyên không âm, đang là {t.get(k)!r}"
    if t.get("dang_lam") not in (None, t["xong_toi"] + 1): return f"dang_lam là {t.get('dang_lam')!r} trong khi xong_toi là {t['xong_toi']}"
    if t.get("dang_goi") is not None and (type(t["dang_goi"]) is not int or t["dang_goi"] < 0): return "dang_goi không phải số token"
    if t["giai_doan"] != "lam" and (t["xong_toi"] or t.get("dang_lam") is not None): return f"giai_doan là {t['giai_doan']} mà lại ghi đã làm tới bước {t['xong_toi']}"
    if t["giai_doan"] == "lam" and not isinstance(t.get("bam_ke_hoach"), str): return "thiếu bam_ke_hoach"
    if not isinstance(t.get("tep"), dict) or not isinstance(t.get("nhat_ky"), list): return "thiếu tep hoặc nhat_ky"


class SoViec:
    """d là thư mục của một lần chạy: d/ma-nguon là dự án đang sửa, các tệp kia là trạng thái."""
    def __init__(s, d): s.d = Path(d); s.goc = s.d / "ma-nguon"; s.kh = s.td = s._k = None
    def _js(s, ten): return json.dumps(getattr(s, ten), ensure_ascii=False, indent=2) + "\n"
    def tep_ma(s, goc=None): goc = goc or s.goc; return {p.relative_to(goc).as_posix(): bam(p.read_bytes()) for p in sorted(goc.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}      # mọi tệp, không chỉ .py
    def bam_tep(s, ds): return bam(json.dumps(ds, sort_keys=True).encode())
    def dd(s, n): return s.d / "diem-dung" / str(n)

    def giu_khoa(s):
        """Mỗi thư mục chỉ một tiến trình. Khóa của hệ điều hành, nên tắt ngang thì tự nhả, không để lại khóa chết."""
        s.d.mkdir(parents=True, exist_ok=True); s._k = open(s.d / ".khoa", "a+b")
        try:
            if os.name == "nt": import msvcrt; s._k.seek(0); msvcrt.locking(s._k.fileno(), msvcrt.LK_NBLCK, 1)
            else: import fcntl; fcntl.flock(s._k, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: s._k.close(); s._k = None; raise HongTrangThai("một tiến trình khác đang chạy trên thư mục này")
    def nha_khoa(s):
        if s._k: s._k.close(); s._k = None

    def bat_dau_moi(s, du_an):
        """Chỉ bắt đầu trên thư mục chưa có gì. Mất tien-do.json mà mã còn đó thì dừng: có thể là mã đã làm, hoặc của người khác."""
        if con := [t for t in ("ma-nguon", "diem-dung", "ke-hoach.json", "KE-HOACH.md", "luot.jsonl", "bo-do") if (s.d / t).exists()]: raise HongTrangThai(f"không có tien-do.json nhưng thư mục đã có {', '.join(con)}. Không tự xóa; muốn làm lại từ đầu thì chọn thư mục khác")
        s.td = {"phien_ban": PHIEN_BAN, "giai_doan": "chuan_bi", "bam_ke_hoach": None, "bam_goc": None, "xong_toi": 0, "dang_lam": None, "dang_goi": None, "tep": {}, "token": 0, "luot": 0, "lan_chay": 1, "nhat_ky": []}; s.luu(); s.chuan_bi(du_an)
    def chuan_bi(s, du_an):
        if s.goc.exists() and (la := set(s.tep_ma()) - set(s.tep_ma(Path(du_an)))): raise HongTrangThai(f"ma-nguon có tệp không phải của dự án: {', '.join(sorted(la))}. Chương trình không xóa; chuyển tệp đó đi rồi chạy tiếp")
        shutil.rmtree(s.goc, ignore_errors=True); shutil.copytree(du_an, s.goc, ignore=shutil.ignore_patterns("__pycache__"))      # chỉ tới đây khi tien-do.json ghi là chính ta đang chép dở
        s._chep(0); goc = s.tep_ma(s.dd(0)); s.td.update(tep=goc, bam_goc=s.bam_tep(goc), giai_doan="lap_ke_hoach"); s.luu()
    def chot(s, muc_tieu, buoc):
        s.kh = {"muc_tieu": muc_tieu, "buoc": [{"so": i, **b} for i, b in enumerate(buoc, 1)]}; ghi_tron(s.d / "ke-hoach.json", s._js("kh"))
        s.td.update(bam_ke_hoach=bam(s._js("kh").encode()), giai_doan="lam"); s.luu()

    def mo(s):
        """Đọc lại từ đĩa và soát. Có gì không khớp thì báo, không đoán."""
        def doc(ten):
            try: return json.loads((s.d / ten).read_text(encoding="utf-8"))
            except (OSError, ValueError) as e: raise HongTrangThai(f"không đọc được {ten}: {type(e).__name__}")
        s.td = doc("tien-do.json")
        if sai := soat_tien_do(s.td): raise HongTrangThai(f"tien-do.json không dùng được: {sai}")
        if s.td["giai_doan"] == "lam":
            s.kh = doc("ke-hoach.json")
            if bam(s._js("kh").encode()) != s.td["bam_ke_hoach"]: raise HongTrangThai("kế hoạch đã bị sửa sau khi chốt")
        if s.td["giai_doan"] != "chuan_bi" and (not s.dd(s.td["xong_toi"]).is_dir() or s.tep_ma(s.dd(s.td["xong_toi"])) != s.td["tep"]): raise HongTrangThai(f"điểm dừng {s.td['xong_toi']} thiếu hoặc đã bị sửa")
        if s.td["giai_doan"] != "chuan_bi" and s.bam_tep(s.tep_ma(s.dd(0))) != s.td["bam_goc"]: raise HongTrangThai("điểm dừng 0 (mã gốc, dùng để so hành vi) thiếu hoặc đã bị sửa")
        if s.td["giai_doan"] == "chuan_bi" and s.dd(1).exists(): raise HongTrangThai("tien-do.json ghi là chưa làm gì, nhưng đã có diem-dung/1")
        s.td["lan_chay"] += 1; g = s.td["dang_goi"]
        if g is not None: s.them_phi(g)
        s.luu(); return g      # lưu số lần chạy ngay, để hai lần chạy không bao giờ dùng chung một thư mục bo-do/. dang_goi còn đó nghĩa là bị tắt lúc đang chờ mô hình: không rõ đã tốn bao nhiêu, tính mức ước lượng cao nhất

    def _soat_la(s, nay, duoc):
        """Tệp nào khác điểm dừng gần nhất mà không phải tệp của bước đang làm thì là người khác sửa."""
        chuan = s.td["tep"]; lech = {t for t in nay | chuan if nay.get(t) != chuan.get(t)}
        if la := lech - duoc: raise HongTrangThai(f"tệp đổi ngoài kế hoạch: {', '.join(sorted(la))}. Chương trình không ghi đè và không tính vào điểm dừng. Bản trước đó ở diem-dung/{s.td['xong_toi']}/; trả tệp về như cũ rồi chạy tiếp")
        return lech
    def tep_buoc(s, n): return {s.kh["buoc"][n - 1]["tep"]} if n else set()

    def khoi_phuc(s):
        """Đưa mã về điểm dừng gần nhất. Tệp dở của bước đang làm thì cất vào bo-do/ rồi bỏ; tệp khác bị ai đó sửa thì dừng."""
        for t in s.goc.rglob("*.dang-khoi-phuc"): t.unlink()      # sót lại nếu lần trước tắt đúng lúc đang khôi phục
        lech = s._soat_la(s.tep_ma(), s.tep_buoc(s.td["dang_lam"]))
        for t in lech:
            nguon, nay = s.dd(s.td["xong_toi"]) / t, s.goc / t
            if nay.exists(): giu = s.d / "bo-do" / f"lan-{s.td['lan_chay']}" / t; giu.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(nay, giu)
            if nguon.exists(): tam = nay.with_name(nay.name + ".dang-khoi-phuc"); shutil.copyfile(nguon, tam); doi_ten(tam, nay)
            else: nay.unlink()
        s.td["dang_lam"] = None; s.luu(); return sorted(lech)

    def _chep(s, n):
        dich, tam = s.dd(n), s.d / "diem-dung" / f"{n}.tam"
        for x in (tam, dich): shutil.rmtree(x, ignore_errors=True)      # sót lại từ lần tắt giữa lúc chép; tien-do.json chưa trỏ tới
        shutil.copytree(s.goc, tam, ignore=shutil.ignore_patterns("__pycache__"))
        for p in tam.rglob("*"):
            if p.is_file():
                with open(p, "r+b") as f: os.fsync(f.fileno())
        doi_ten(tam, dich)

    def bat_dau(s, n): s._soat_la(s.tep_ma(), set()); s.td["dang_lam"] = n; s.luu()
    def sap_goi(s, uoc): s.td["dang_goi"] = uoc; s.luu()
    def them_phi(s, token): s.td["token"] += token; s.td["luot"] += 1; s.td["dang_goi"] = None
    def xong(s, n, k):
        s._chep(n); tep = s.tep_ma(s.dd(n)); s._soat_la(tep, s.tep_buoc(n))      # soát trên bản đã chép, không phải trên mã còn có thể đổi
        s.td.update(xong_toi=n, dang_lam=None, tep=tep); s.td["nhat_ky"].append({"buoc": n, "lan_chay": s.td["lan_chay"], "luot": k["luot"], "token": k["token"]}); s.luu()

    def luu(s):
        ghi_tron(s.d / "tien-do.json", s._js("td")); d = s.td
        dau = lambda b: "x" if b["so"] <= d["xong_toi"] else "~" if b["so"] == d["dang_lam"] else " "
        viec = f"**Mục tiêu:** {s.kh['muc_tieu']}\n\n" + "".join(f"- [{dau(b)}] {b['so']}. `{b['tep']}`: {b['viec']}\n" for b in s.kh["buoc"]) if s.kh else "Đang lập kế hoạch.\n"
        ghi_tron(s.d / "KE-HOACH.md", f"# Kế hoạch\n\n{viec}\n`[x]` xong, `[~]` đang làm. Lần chạy {d['lan_chay']}, đã dùng {d['luot']} lượt, {d['token']} token.\n")
