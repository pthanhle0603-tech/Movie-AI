"""Đóng gói một tập đã duyệt. Chỉ dùng thư viện chuẩn, không gọi mạng, chỉ ghi trong tap/NN/goi-dang/.
Chương trình ngoài duy nhất là ssh-keygen của máy, để kiểm chữ ký người duyệt.
  python goi.py tap/01 tiktok        mã 0: xong; mã 2: từ chối, có lý do"""
import base64, hashlib, json, os, re, subprocess, sys, tempfile, unicodedata
from pathlib import Path
NEN_TANG = {"tiktok": 2200, "youtube": 5000, "facebook": 5000}      # độ dài mô tả tối đa, ký tự
NHAN_AI = "Phim có sử dụng AI."
TIN = Path("ho-so/nguoi-duyet.txt")                                  # khóa công khai của người duyệt
GOI_CU = []                                                          # gói của lần trước, để nhắc khi lần này bị từ chối


def tu_choi(ly_do, lam=""):
    print("TỪ CHỐI: " + ly_do + ("\nCần làm: " + lam if lam else ""))
    for g in GOI_CU: print(f"CẢNH BÁO: gói cũ {g} vẫn còn trên máy, đừng đăng gói đó")
    sys.exit(2)


def doc_json(p):
    if not p.is_file(): return None
    try: d = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError: tu_choi(f"{p.name} không phải JSON hợp lệ")
    return d if isinstance(d, dict) else tu_choi(f"{p.name} phải là một đối tượng JSON")


def bam(b): return hashlib.sha256(b).hexdigest()


def doc_mo_ta(p):
    try: chu = p.read_text(encoding="utf-8-sig").strip()
    except UnicodeDecodeError: tu_choi(f"{p.name} không phải chữ UTF-8", "lưu lại tệp bằng mã UTF-8")
    la = sorted({f"U+{ord(c):04X}" for c in chu if unicodedata.category(c) in ("Cc", "Cf") and c not in "\n\t\u200d"})      # \u200d nằm trong emoji ghép
    if la: tu_choi(f"{p.name} có ký tự ẩn hoặc ký tự điều khiển: {', '.join(la)}", "xóa các ký tự đó, vì người duyệt không nhìn thấy chúng")
    return chu or tu_choi(f"{p.name} đang trống", "viết mô tả rồi duyệt lại")


def loi_nhan(tap, ma, ma_mo_ta): return f"{tap}\n{ma}\n{ma_mo_ta}\n".encode()      # chữ ký gắn với đúng tập, đúng bản phim, đúng mô tả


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


def ssh():
    """Chỉ dùng bản của hệ điều hành. Không tìm theo PATH: trên Windows nó tìm cả trong thư mục dự án, nơi ai cũng đặt được tệp giả."""
    win = Path(os.environ.get("SystemRoot", "C:/Windows"))
    for p in ([win / f"{x}/OpenSSH/ssh-keygen.exe" for x in ("System32", "Sysnative")] if os.name == "nt" else [Path("/usr/bin/ssh-keygen")]):      # Sysnative: cho Python 32-bit
        if p.is_file(): return str(p)
    tu_choi("máy không có ssh-keygen của hệ điều hành để kiểm chữ ký", "cài OpenSSH Client")


def dung(tap, ma, ma_mo_ta, ky, khoa):
    """Chữ ký có đúng của khóa này không."""
    if not isinstance(ky, str) or not khoa: return False
    with tempfile.TemporaryDirectory() as t:
        f, tin = Path(t) / "ky", Path(t) / "tin"; f.write_bytes(ky.encode()); tin.write_bytes(f"nguoi-duyet ssh-ed25519 {khoa}\n".encode())
        r = subprocess.run([ssh(), "-Y", "verify", "-f", str(tin), "-I", "nguoi-duyet", "-n", "duyet-phim", "-s", str(f)], input=loi_nhan(tap, ma, ma_mo_ta), capture_output=True)
    if b"unknown option" in r.stderr or b"illegal option" in r.stderr: tu_choi("ssh-keygen của máy quá cũ, không kiểm được chữ ký", "cập nhật OpenSSH lên bản 8.1 trở lên")
    return r.returncode == 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3: tu_choi("cần đúng hai tham số: tap/<số tập> và nền tảng")
    tap, nen = sys.argv[1].replace("\\", "/").rstrip("/"), sys.argv[2]
    if not re.fullmatch(r"tap/[0-9]{2}", tap): tu_choi(f"đường dẫn '{tap}' không đúng dạng tap/01")
    d = Path(tap); GOI_CU.extend((d / "goi-dang" / n).as_posix() for n in NEN_TANG if (d / "goi-dang" / n / "phim.mp4").exists())
    if nen not in NEN_TANG: tu_choi(f"nền tảng '{nen}' không hợp lệ", "chọn một trong " + ", ".join(NEN_TANG))
    phim, mo_ta = d / "xem-thu.mp4", d / "mo-ta.txt"
    ra = d / "goi-dang" / nen; dich = [ra / x for x in ("phim.mp4", "mo-ta.txt", "phim.tam", "mo-ta.tam")]
    if not d.is_dir(): tu_choi(f"không có {tap}")
    for f in (phim, mo_ta):
        if not f.is_file(): tu_choi(f"thiếu {tap}/{f.name}")
    for p in (phim, mo_ta, d / "kiem.json", d / "duyet.json", TIN, *dich): dung_cho(p)
    du_lieu, chu = phim.read_bytes(), doc_mo_ta(mo_ta); ma, ma_mo_ta = bam(du_lieu), bam(chu.encode())      # đọc một lần: thứ được kiểm chính là thứ được chép
    mau = f"người duyệt xem phim rồi tự chạy trong cửa sổ dòng lệnh: python \"{Path(__file__).with_name('duyet.py').as_posix()}\" {tap}"
    khoa = khoa_tin(); kiem, duyet = doc_json(d / "kiem.json"), doc_json(d / "duyet.json")
    if kiem is None: tu_choi("chưa kiểm phim, thiếu kiem.json", "chạy skill kiem-phim trước")
    if kiem.get("sha256") != ma: tu_choi("kết quả kiểm là của bản phim khác", "chạy lại skill kiem-phim")
    if kiem.get("so_loi") != 0: tu_choi(f"phim còn lỗi, so_loi = {kiem.get('so_loi')}", "sửa lỗi rồi kiểm lại")
    if duyet is None or duyet.get("trang_thai") != "da_duyet": tu_choi("phim chưa được duyệt đăng", mau)
    if duyet.get("sha256") != ma: tu_choi("phim đã bị sửa sau khi duyệt", mau)
    if duyet.get("sha256_mo_ta") != ma_mo_ta: tu_choi("mô tả đã bị sửa sau khi duyệt", mau)
    if not dung(tap, ma, ma_mo_ta, duyet.get("chu_ky"), khoa): tu_choi("chữ ký duyệt không hợp lệ, có thể ai đó đã sửa duyet.json", mau)
    if NHAN_AI not in chu: chu += "\n\n" + NHAN_AI
    if len(chu) > NEN_TANG[nen]: tu_choi(f"mô tả dài {len(chu)} ký tự, {nen} cho tối đa {NEN_TANG[nen]}", "rút ngắn mo-ta.txt")
    try:
        ra.mkdir(parents=True, exist_ok=True); dich[2].write_bytes(du_lieu); dich[3].write_bytes((chu + "\n").encode())
        for tam, that in ((dich[3], dich[1]), (dich[2], dich[0])): os.replace(tam, that)      # ghi xong cả hai mới đổi vào chỗ
    except OSError as e: tu_choi(f"không ghi được gói, {ra.as_posix()} có thể đang dở dang, đừng đăng: {e.strerror} ({Path(e.filename or ra).name})", "đóng chương trình đang mở tệp hoặc bỏ thuộc tính chỉ đọc, rồi chạy lại")
    print(f"XONG: {ra.as_posix()} (phim.mp4, mo-ta.txt). Người duyệt: khóa {dau_khoa(khoa)}. Tự đăng bằng tay và bật nhãn nội dung AI.")


if __name__ == "__main__": main()
