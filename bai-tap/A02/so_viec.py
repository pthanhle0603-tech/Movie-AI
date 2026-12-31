"""Kế hoạch và tiến độ trên đĩa. Tắt máy lúc nào thì trên đĩa cũng còn một bản trọn vẹn.

  ke-hoach.json   mục tiêu và các bước. Ghi một lần, có mã băm, không sửa nữa.
  tien-do.json    bước nào xong, đang ở điểm dừng nào, đã tốn bao nhiêu. Ghi lại sau mỗi việc.
  KE-HOACH.md     hai tệp trên viết lại cho người đọc.
  diem-dung/N/    bản chép mã sau bước N. diem-dung/0 là lúc chưa làm gì.

Thứ tự ghi: chép mã vào điểm dừng mới, rồi mới đổi tien-do.json trỏ sang nó. tien-do.json là nơi duy nhất quyết định bước nào đã xong."""
import hashlib, json, os, shutil, time
from pathlib import Path


class HongTrangThai(Exception): pass
def bam(b): return hashlib.sha256(b).hexdigest()


def ghi_tron(tep, chu):
    """Ghi ra tệp tạm, đẩy xuống đĩa, rồi đổi tên đè lên: người đọc thấy bản cũ hoặc bản mới, không thấy bản dở."""
    tam = tep.with_name(tep.name + ".tam")
    with open(tam, "w", encoding="utf-8", newline="\n") as f: f.write(chu); f.flush(); os.fsync(f.fileno())
    for lan in range(20):
        try: os.replace(tam, tep); return
        except PermissionError:                     # Windows: chương trình khác (trình diệt virus) đang giữ tệp
            if lan == 19: raise
            time.sleep(.05)


class SoViec:
    """d là thư mục của một lần chạy: d/ma-nguon là dự án đang sửa, các tệp kia là trạng thái."""
    def __init__(s, d): s.d = Path(d); s.goc = s.d / "ma-nguon"; s.kh = s.td = None
    def _js(s, ten): return json.dumps(getattr(s, ten), ensure_ascii=False, indent=2) + "\n"
    def tep_ma(s, goc=None): goc = goc or s.goc; return {p.relative_to(goc).as_posix(): bam(p.read_bytes()) for p in sorted(goc.glob("ma/*.py")) + sorted(goc.glob("thu/*.py"))}

    def tao(s, muc_tieu, buoc):
        s._chep(0); s.kh = {"muc_tieu": muc_tieu, "buoc": [{"so": i, **b} for i, b in enumerate(buoc, 1)]}
        ghi_tron(s.d / "ke-hoach.json", s._js("kh"))
        s.td = {"bam_ke_hoach": bam(s._js("kh").encode()), "xong_toi": 0, "dang_lam": None, "tep": s.tep_ma(), "token": 0, "luot": 0, "lan_chay": 1, "nhat_ky": []}; s.luu()

    def mo(s):
        """Đọc lại từ đĩa và soát. Có gì không khớp thì báo, không đoán."""
        try: s.kh, s.td = (json.loads((s.d / t).read_text(encoding="utf-8")) for t in ("ke-hoach.json", "tien-do.json"))
        except (OSError, ValueError) as e: raise HongTrangThai(f"không đọc được trạng thái: {e}")
        if bam(s._js("kh").encode()) != s.td["bam_ke_hoach"]: raise HongTrangThai("kế hoạch đã bị sửa sau khi chốt")
        dd = s.d / "diem-dung" / str(s.td["xong_toi"])
        if not dd.is_dir() or s.tep_ma(dd) != s.td["tep"]: raise HongTrangThai(f"điểm dừng {s.td['xong_toi']} thiếu hoặc đã bị sửa")
        s.td["lan_chay"] += 1; return s

    def khoi_phuc(s):
        """Đưa mã về điểm dừng gần nhất. Tệp dở của bước đang làm thì bỏ; tệp khác bị ai đó sửa thì dừng, không ghi đè."""
        nay, chuan = s.tep_ma(), s.td["tep"]; lech = {t for t in nay | chuan if nay.get(t) != chuan.get(t)}
        do = {s.kh["buoc"][s.td["dang_lam"] - 1]["tep"]} if s.td["dang_lam"] else set()
        if la := lech - do: raise HongTrangThai(f"tệp đổi ngoài kế hoạch: {', '.join(sorted(la))}. Xem lại rồi chạy tiếp, chương trình không tự ghi đè")
        for t in lech:
            nguon = s.d / "diem-dung" / str(s.td["xong_toi"]) / t
            if nguon.exists(): shutil.copyfile(nguon, s.goc / t)
            else: (s.goc / t).unlink()
        s.td["dang_lam"] = None; s.luu(); return sorted(lech)

    def _chep(s, n):
        dich, tam = s.d / "diem-dung" / str(n), s.d / "diem-dung" / f"{n}.tam"
        for x in (tam, dich): shutil.rmtree(x, ignore_errors=True)      # sót lại từ lần tắt giữa lúc chép; tien-do.json chưa trỏ tới
        shutil.copytree(s.goc, tam, ignore=shutil.ignore_patterns("__pycache__")); os.replace(tam, dich)

    def bat_dau(s, n): s.td["dang_lam"] = n; s.luu()
    def them_phi(s, k): s.td["token"] += k["token"]; s.td["luot"] += k["luot"]
    def xong(s, n, k):
        s._chep(n); s.td.update(xong_toi=n, dang_lam=None, tep=s.tep_ma()); s.td["nhat_ky"].append({"buoc": n, "lan_chay": s.td["lan_chay"], "luot": k["luot"], "token": k["token"]}); s.luu()

    def luu(s):
        ghi_tron(s.d / "tien-do.json", s._js("td")); d = s.td
        dau = lambda b: "x" if b["so"] <= d["xong_toi"] else "~" if b["so"] == d["dang_lam"] else " "
        ghi_tron(s.d / "KE-HOACH.md", f"# Kế hoạch\n\n**Mục tiêu:** {s.kh['muc_tieu']}\n\n" + "".join(f"- [{dau(b)}] {b['so']}. `{b['tep']}`: {b['viec']}\n" for b in s.kh["buoc"]) + f"\n`[x]` xong, `[~]` đang làm. Lần chạy {d['lan_chay']}, đã dùng {d['luot']} lượt, {d['token']} token.\n")
