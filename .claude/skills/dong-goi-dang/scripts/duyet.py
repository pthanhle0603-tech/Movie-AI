"""Người duyệt tự chạy trong cửa sổ dòng lệnh, agent không chạy được: cần gõ mật khẩu của khóa.
  python duyet.py --tao-khoa      làm một lần: tạo khóa riêng có mật khẩu, ghi khóa công khai vào ho-so/nguoi-duyet.txt
  python duyet.py tap/01          ký duyệt đúng bản phim đang có"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
from goi import TIN, bam, dung, loi_nhan, ssh, tu_choi
KHOA = Path.home() / ".ssh/duyet-phim"


def khong_mat_khau(): return subprocess.run([ssh(), "-y", "-P", "", "-f", str(KHOA)], capture_output=True).returncode == 0


def tao_khoa():
    if not KHOA.exists():
        KHOA.parent.mkdir(exist_ok=True); print("Đặt mật khẩu cho khóa duyệt. Không để trống, không đưa cho ai, kể cả AI.")
        subprocess.run([ssh(), "-q", "-t", "ed25519", "-C", "nguoi-duyet", "-f", str(KHOA)], check=True)
    if khong_mat_khau(): tu_choi("khóa chưa có mật khẩu nên ai cũng ký thay được", f'ssh-keygen -p -f "{KHOA}" rồi chạy lại lệnh này')
    loai, ma = KHOA.with_suffix(".pub").read_text(encoding="utf-8").split()[:2]
    TIN.parent.mkdir(exist_ok=True); TIN.write_text(f"nguoi-duyet {loai} {ma}\n", encoding="utf-8")
    print(f"XONG: khóa công khai nằm ở {TIN.as_posix()}. Khóa riêng ở lại máy bạn, không chép vào dự án.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2: tu_choi("cần một tham số: tap/<số tập> hoặc --tao-khoa")
    if not sys.stdin.isatty(): tu_choi("chỉ người duyệt tự chạy trong cửa sổ dòng lệnh, agent không ký thay")
    if sys.argv[1] == "--tao-khoa": return tao_khoa()
    tap = sys.argv[1].replace("\\", "/").rstrip("/"); d = Path(tap)
    if not re.fullmatch(r"tap/\d{2}", tap) or not (d / "xem-thu.mp4").is_file(): tu_choi(f"không thấy {tap}/xem-thu.mp4")
    if not KHOA.exists() or not TIN.exists(): tu_choi("chưa có khóa duyệt", "chạy duyet.py --tao-khoa trước")
    if khong_mat_khau(): tu_choi("khóa chưa có mật khẩu nên ai cũng ký thay được")
    ma = bam(d / "xem-thu.mp4"); print(f"Bạn sắp duyệt đăng {tap}/xem-thu.mp4, mã {ma[:12]}. Bạn đã xem hết phim này chưa?")
    if input("Gõ DUYET để ký: ").strip() != "DUYET": tu_choi("chưa ký")
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "loi"; f.write_bytes(loi_nhan(tap, ma))
        subprocess.run([ssh(), "-q", "-Y", "sign", "-f", str(KHOA), "-n", "duyet-phim", str(f)], check=True); ky = Path(t, "loi.sig").read_text(encoding="utf-8")
    if not dung(tap, ma, ky): tu_choi("chữ ký không khớp ho-so/nguoi-duyet.txt")
    (d / "duyet.json").write_text(json.dumps({"trang_thai": "da_duyet", "sha256": ma, "chu_ky": ky}, indent=1), encoding="utf-8"); print(f"ĐÃ DUYỆT {tap}")


if __name__ == "__main__": main()
