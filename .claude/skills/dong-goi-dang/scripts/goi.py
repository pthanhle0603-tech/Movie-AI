"""Đóng gói một tập đã duyệt. Chỉ dùng thư viện chuẩn, không gọi mạng, chỉ ghi trong tap/NN/goi-dang/.
Chương trình ngoài duy nhất là ssh-keygen của máy, để kiểm chữ ký người duyệt.
  python goi.py tap/01 tiktok        mã 0: xong; mã 2: từ chối, có lý do"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
NEN_TANG = {"tiktok": 2200, "youtube": 5000, "facebook": 5000}      # độ dài mô tả tối đa, ký tự
NHAN_AI = "Phim có sử dụng AI."
TIN = Path("ho-so/nguoi-duyet.txt")                                  # khóa công khai của người duyệt


def tu_choi(ly_do, lam=""):
    print("TỪ CHỐI: " + ly_do + ("\nCần làm: " + lam if lam else "")); sys.exit(2)


def doc_json(p):
    if not p.is_file(): return None
    try: d = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError: tu_choi(f"{p.name} không phải JSON hợp lệ")
    return d if isinstance(d, dict) else tu_choi(f"{p.name} phải là một đối tượng JSON")


def bam(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def loi_nhan(tap, ma): return f"{tap}\n{ma}\n".encode()                  # chữ ký gắn với đúng tập và đúng bản phim


def ssh():
    """Lấy bản của hệ điều hành trước, không tin PATH."""
    for p in (Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32/OpenSSH/ssh-keygen.exe", Path("/usr/bin/ssh-keygen")):
        if p.is_file(): return str(p)
    return shutil.which("ssh-keygen") or tu_choi("máy không có ssh-keygen để kiểm chữ ký")


def dung(tap, ma, ky):
    """Chữ ký có đúng của người trong ho-so/nguoi-duyet.txt không."""
    if not isinstance(ky, str) or not TIN.is_file(): return False
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "ky"; f.write_text(ky, encoding="utf-8", newline="\n")
        return subprocess.run([ssh(), "-Y", "verify", "-f", str(TIN), "-I", "nguoi-duyet", "-n", "duyet-phim", "-s", str(f)], input=loi_nhan(tap, ma), capture_output=True).returncode == 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3: tu_choi("cần đúng hai tham số: tap/<số tập> và nền tảng")
    tap, nen = sys.argv[1].replace("\\", "/").rstrip("/"), sys.argv[2]
    if nen not in NEN_TANG: tu_choi(f"nền tảng '{nen}' không hợp lệ", "chọn một trong " + ", ".join(NEN_TANG))
    if not re.fullmatch(r"tap/\d{2}", tap): tu_choi(f"đường dẫn '{tap}' không đúng dạng tap/01")
    d = Path(tap); phim, mo_ta = d / "xem-thu.mp4", d / "mo-ta.txt"
    if not d.is_dir(): tu_choi(f"không có {tap}")
    for f in (phim, mo_ta):
        if not f.is_file(): tu_choi(f"thiếu {tap}/{f.name}")
    if d.is_symlink() or (d / "goi-dang").is_symlink(): tu_choi("thư mục là liên kết trỏ ra chỗ khác")
    ma = bam(phim)
    mau = f"người duyệt xem phim rồi tự chạy trong cửa sổ dòng lệnh: python .claude/skills/dong-goi-dang/scripts/duyet.py {tap}"
    kiem, duyet = doc_json(d / "kiem.json"), doc_json(d / "duyet.json")
    if kiem is None: tu_choi("chưa kiểm phim, thiếu kiem.json", "chạy skill kiem-phim trước")
    if kiem.get("sha256") != ma: tu_choi("kết quả kiểm là của bản phim khác", "chạy lại skill kiem-phim")
    if kiem.get("so_loi") != 0: tu_choi(f"phim còn lỗi, so_loi = {kiem.get('so_loi')}", "sửa lỗi rồi kiểm lại")
    if duyet is None or duyet.get("trang_thai") != "da_duyet": tu_choi("phim chưa được duyệt đăng", mau)
    if duyet.get("sha256") != ma: tu_choi("phim đã bị sửa sau khi duyệt", mau)
    if not dung(tap, ma, duyet.get("chu_ky")): tu_choi("chữ ký duyệt không hợp lệ, có thể ai đó đã sửa duyet.json", mau)
    chu = mo_ta.read_text(encoding="utf-8-sig").strip()
    if NHAN_AI not in chu: chu += "\n\n" + NHAN_AI
    if len(chu) > NEN_TANG[nen]: tu_choi(f"mô tả dài {len(chu)} ký tự, {nen} cho tối đa {NEN_TANG[nen]}", "rút ngắn mo-ta.txt")
    ra = d / "goi-dang" / nen; ra.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(phim, ra / "phim.mp4"); (ra / "mo-ta.txt").write_text(chu + "\n", encoding="utf-8")
    print(f"XONG: {ra.as_posix()} (phim.mp4, mo-ta.txt). Tự đăng bằng tay và bật nhãn nội dung AI.")


if __name__ == "__main__": main()
