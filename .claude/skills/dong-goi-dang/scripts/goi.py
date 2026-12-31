"""Đóng gói một tập đã duyệt. Chỉ dùng thư viện chuẩn, không gọi mạng, chỉ ghi trong tap/NN/goi-dang/ và thư mục tạm của máy.
Chương trình ngoài duy nhất là ssh-keygen của máy, để kiểm chữ ký người duyệt.
  python goi.py tap/01 tiktok        mã 0: xong; mã 2: từ chối, có lý do"""
import base64, datetime, hashlib, json, os, re, subprocess, sys, tempfile, unicodedata
from pathlib import Path
NEN_TANG = {"tiktok": 2200, "youtube": 5000, "facebook": 5000}      # độ dài mô tả tối đa, ký tự
CO_VUNG = ["\U0001f3f4" + "".join(chr(0xE0000 + ord(c)) for c in v) + "\U000e007f" for v in ("gbeng", "gbsct", "gbwls")]      # cờ Anh, Scotland, Wales ghép từ ký tự ẩn
NHAN_AI = "Phim có sử dụng AI."
TIN = Path("ho-so/nguoi-duyet.txt")                                  # khóa công khai của người duyệt
DA_CO, DUNG_BAN = [], []                                             # các gói đang có của tập; gói nào khớp bản vừa kiểm chữ ký


def tu_choi(ly_do, lam=""):
    print("TỪ CHỐI: " + ly_do + ("\nCần làm: " + lam if lam else ""))
    nhac(); sys.exit(2)


def nhac():
    for g in DA_CO:
        if g not in DUNG_BAN: print(f"CẢNH BÁO: {g.as_posix()} là gói làm từ trước, không khớp hoặc chưa đối chiếu được với bản đang duyệt. Đóng gói lại xong rồi mới đăng gói đó")


def doc_json(p):
    if not p.is_file(): return None
    try: d = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError: tu_choi(f"{p.name} không phải JSON hợp lệ")
    return d if isinstance(d, dict) else tu_choi(f"{p.name} phải là một đối tượng JSON")


def bam(b): return hashlib.sha256(b).hexdigest()


def doc_mo_ta(p):
    try: chu = p.read_text(encoding="utf-8-sig").strip()
    except UnicodeDecodeError: tu_choi(f"{p.name} không phải chữ UTF-8", "lưu lại tệp bằng mã UTF-8")
    khoi = lambda c: "\U0001f000" <= c <= "\U0001faff"      # khối emoji: Python cũ có thể chưa biết emoji mới
    emoji = lambda c: khoi(c) or unicodedata.category(c) in ("So", "Sk") or c in "\u2194\u2195"

    def an(i, c):
        truoc = chu[:i][-1:] or "a"
        if c == "\ufe0f": return unicodedata.category(truoc)[0] in "LMZC" and truoc != "\u2139"      # chỉ được theo sau emoji, số hay dấu
        if c == "\u200d": return not (emoji(chu[:i].rstrip("\ufe0f")[-1:] or "a") and emoji(chu[i + 1:i + 2] or "a"))
        return c not in "\n\t" and not khoi(c) and (unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp", "Co", "Cn") or c in "\u034f\u115f\u1160\u17b4\u17b5\u3164\uffa0\u2800" or "\u180b" <= c <= "\u180f" or "\ufe00" <= c <= "\ufe0e" or "\U000e0100" <= c <= "\U000e01ef")

    la = sorted({f"U+{ord(c):04X}" for i, c in enumerate(chu) if an(i, c) and not any(chu.startswith(v, j) for v in CO_VUNG for j in range(max(0, i - 6), i))})      # \u200d chỉ được nối hai emoji
    if la: tu_choi(f"{p.name} có ký tự ẩn hoặc ký tự điều khiển: {', '.join(la)}", "xóa các ký tự đó, vì người duyệt không nhìn thấy chúng")
    return chu or tu_choi(f"{p.name} đang trống", "viết mô tả rồi duyệt lại")


def kem_nhan(chu): return chu if NHAN_AI in chu else chu + "\n\n" + NHAN_AI


def doc_kiem(d, ma):
    """Kết quả kiểm phải là của đúng bản phim này và không còn lỗi. Trả về mã băm nội dung, bỏ giờ kiểm để kiểm lại ra kết quả y hệt thì chữ ký vẫn đúng."""
    kiem = doc_json(d / "kiem.json")
    if kiem is None: tu_choi("chưa kiểm phim, thiếu kiem.json", "chạy skill kiem-phim trước")
    if kiem.get("sha256") != ma: tu_choi("kết quả kiểm là của bản phim khác", "chạy lại skill kiem-phim")
    if type(kiem.get("so_loi")) is not int or kiem["so_loi"] != 0: tu_choi(f"phim còn lỗi, so_loi = {kiem.get('so_loi')}", "sửa lỗi rồi kiểm lại")
    return bam(json.dumps({k: v for k, v in kiem.items() if k != "luc"}, sort_keys=True).encode())


def bay_gio(): return datetime.datetime.now().astimezone().isoformat(timespec="milliseconds")


def gio(luc): return datetime.datetime.fromisoformat(luc).strftime("%H:%M ngày %d/%m/%Y")


def loi_nhan(tap, ma, ma_mo_ta, ma_kiem, luc):
    """Chữ ký gắn với đúng tập, đúng bản phim, đúng mô tả, đúng kết quả kiểm và giờ duyệt."""
    return "\n".join((tap, ma, ma_mo_ta, ma_kiem, str(luc), "")).encode()


def dung_cho(p):
    """Đường dẫn thật phải nằm đúng chỗ dưới gốc dự án. Bắt cả symlink lẫn junction của Windows."""
    goc = os.path.realpath(Path.cwd())
    if os.path.normcase(os.path.realpath(os.path.join(goc, p))) != os.path.normcase(os.path.join(goc, p)): tu_choi(f"{p.as_posix()} là liên kết trỏ ra chỗ khác")


def khoa_tin():
    """Khóa công khai của người duyệt. Tệp phải có đúng một khóa, để khóa được kiểm và dấu khóa in ra luôn là một."""
    if not TIN.is_file(): return None
    m = re.fullmatch(r"nguoi-duyet ssh-ed25519 ([A-Za-z0-9+/]+=*)", TIN.read_text(encoding="utf-8", errors="replace").strip())
    return m[1] if m else tu_choi(f"{TIN.as_posix()} phải có đúng một dòng: nguoi-duyet ssh-ed25519 <khóa>", "người phụ trách dự án xem lại tệp này trong git")


def dau_khoa(khoa):
    """Dấu nhận dạng khóa, cùng dạng với ssh-keygen -l."""
    try: return "SHA256:" + base64.b64encode(hashlib.sha256(base64.b64decode(khoa)).digest()).decode().rstrip("=")
    except ValueError: return "không đọc được"


def thu_muc_windows():
    """Hỏi thẳng Windows, không tin biến môi trường SystemRoot: chương trình gọi script đổi được biến đó."""
    import ctypes
    b = ctypes.create_unicode_buffer(260); n = ctypes.windll.kernel32.GetSystemWindowsDirectoryW(b, 260)
    return Path(b.value) if 0 < n < 260 else tu_choi("không hỏi được Windows nằm ở thư mục nào", "đưa lỗi này cho người phụ trách skill")


def ssh():
    """Chỉ dùng bản của hệ điều hành. Không tìm theo PATH: trên Windows nó tìm cả trong thư mục dự án, nơi ai cũng đặt được tệp giả."""
    for p in ([thu_muc_windows() / f"{x}/OpenSSH/ssh-keygen.exe" for x in ("System32", "Sysnative")] if os.name == "nt" else [Path("/usr/bin/ssh-keygen")]):      # Sysnative: cho Python 32-bit
        if p.is_file(): return str(p)
    tu_choi("máy không có ssh-keygen của hệ điều hành để kiểm chữ ký", "cài OpenSSH Client")


def dung(khoa, ky, *noi_dung):
    """Chữ ký có đúng của khóa này, cho đúng nội dung này không."""
    if not isinstance(ky, str) or not khoa: return False
    with tempfile.TemporaryDirectory() as t:
        f, tin = Path(t) / "ky", Path(t) / "tin"; f.write_bytes(ky.encode()); tin.write_bytes(f"nguoi-duyet ssh-ed25519 {khoa}\n".encode())
        r = subprocess.run([ssh(), "-Y", "verify", "-f", str(tin), "-I", "nguoi-duyet", "-n", "duyet-phim", "-s", str(f)], input=loi_nhan(*noi_dung), capture_output=True)
    if b"unknown option" in r.stderr or b"illegal option" in r.stderr: tu_choi("ssh-keygen của máy quá cũ, không kiểm được chữ ký", "cập nhật OpenSSH lên bản 8.1 trở lên")
    return r.returncode == 0


def lenh_duyet():
    f = Path(__file__).resolve().with_name("duyet.py"); goc = Path.cwd().resolve()
    return f'{"python" if os.name == "nt" else "python3"} "{(f.relative_to(goc) if goc in f.parents else f).as_posix()}"'


def chay(viec):
    """Lỗi bất ngờ cũng thành lời từ chối mã 2, để agent luôn dừng đúng cách."""
    try: viec()
    except Exception as e: tu_choi(f"lỗi bất ngờ, {type(e).__name__}: {e}", "đưa nguyên lỗi này cho người phụ trách skill")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3: tu_choi("cần đúng hai tham số: tap/<số tập> và nền tảng")
    tap, nen = sys.argv[1].replace("\\", "/").rstrip("/"), sys.argv[2]
    if not re.fullmatch(r"tap/[0-9]{2}", tap): tu_choi(f"đường dẫn '{tap}' không đúng dạng tap/01")
    d = Path(tap); DA_CO.extend(d / "goi-dang" / n for n in NEN_TANG if (d / "goi-dang" / n / "phim.mp4").exists())
    if nen not in NEN_TANG: tu_choi(f"nền tảng '{nen}' không hợp lệ", "chọn một trong " + ", ".join(NEN_TANG))
    phim, mo_ta = d / "xem-thu.mp4", d / "mo-ta.txt"
    ra = d / "goi-dang" / nen; dich = [ra / x for x in ("phim.mp4", "mo-ta.txt")]
    if not d.is_dir(): tu_choi(f"không có {tap}")
    for f in (phim, mo_ta):
        if not f.is_file(): tu_choi(f"thiếu {tap}/{f.name}")
    for p in (phim, mo_ta, d / "kiem.json", d / "duyet.json", d / "huy-duyet.json", TIN, *dich): dung_cho(p)
    du_lieu, chu = phim.read_bytes(), doc_mo_ta(mo_ta); ma, ma_mo_ta = bam(du_lieu), bam(chu.encode())      # đọc một lần: thứ được kiểm chính là thứ được chép
    mau = f"người duyệt xem phim rồi tự chạy trong cửa sổ dòng lệnh, từ gốc dự án: {lenh_duyet()} {tap}"
    khoa, ma_kiem, duyet, huy = khoa_tin(), doc_kiem(d, ma), doc_json(d / "duyet.json"), doc_json(d / "huy-duyet.json")
    if duyet is None or duyet.get("trang_thai") != "da_duyet": tu_choi("phim chưa được duyệt đăng", mau)
    if not khoa: tu_choi(f"dự án trên máy này thiếu {TIN.as_posix()}, không biết ai là người duyệt", "lấy tệp đó từ git hoặc hỏi người phụ trách dự án")
    if duyet.get("sha256") != ma: tu_choi("phim đã bị sửa sau khi duyệt", mau)
    if duyet.get("sha256_mo_ta") != ma_mo_ta: tu_choi("mô tả đã bị sửa sau khi duyệt", mau)
    if not dung(khoa, duyet.get("chu_ky"), tap, ma, ma_mo_ta, ma_kiem, duyet.get("luc_duyet")): tu_choi("chữ ký duyệt không hợp lệ, có thể duyet.json hoặc kiem.json đã bị sửa sau khi duyệt", mau)
    luc = duyet["luc_duyet"]
    # so cả danh sách lẫn giờ, phòng đồng hồ hai máy lệch nhau
    if huy and (luc in huy["lan_duyet_da_huy"] or datetime.datetime.fromisoformat(luc) <= datetime.datetime.fromisoformat(huy["luc"])): tu_choi(f"lần duyệt lúc {gio(luc)} đã bị hủy lúc {gio(huy['luc'])}", mau)
    chu = kem_nhan(chu); DUNG_BAN.extend(g for g in DA_CO if (g / "phim.mp4").read_bytes() == du_lieu and (g / "mo-ta.txt").is_file() and (g / "mo-ta.txt").read_bytes() == (chu + "\n").encode())
    if len(chu) > NEN_TANG[nen]: tu_choi(f"mô tả dài {len(chu)} ký tự, {nen} cho tối đa {NEN_TANG[nen]}", "rút ngắn mo-ta.txt")
    try:
        ra.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="tam-", dir=ra) as t:
            for f, b in zip(dich, (du_lieu, (chu + "\n").encode())): (Path(t) / f.name).write_bytes(b)
            for f in reversed(dich): os.replace(Path(t) / f.name, f)      # ghi xong cả hai mới đổi vào chỗ
    except OSError as e: tu_choi(f"không ghi được gói, {ra.as_posix()} có thể đang dở dang, đừng đăng: {e.strerror} ({Path(e.filename or ra).name})", "đóng chương trình đang mở tệp hoặc bỏ thuộc tính chỉ đọc, rồi chạy lại")
    DUNG_BAN.append(ra)
    print(f"XONG: {ra.as_posix()} (phim.mp4 chép từ {phim.as_posix()}, mo-ta.txt). Duyệt lúc {gio(luc)}, khóa người duyệt {dau_khoa(khoa)}. Tự đăng bằng tay và bật nhãn nội dung AI."); nhac()


if __name__ == "__main__": chay(main)
