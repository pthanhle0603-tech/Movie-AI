"""Người duyệt tự chạy trong cửa sổ dòng lệnh, agent không chạy được: cần gõ mật khẩu của khóa.
Đứng ở gốc dự án (nơi có thư mục tap/):
  python <đường dẫn skill>/scripts/duyet.py --tao-khoa      người phụ trách làm một lần: tạo khóa riêng có mật khẩu, ghi khóa công khai vào ho-so/nguoi-duyet.txt
  python <đường dẫn skill>/scripts/duyet.py tap/01          ký duyệt đúng bản phim và mô tả đang có"""
import datetime, json, re, subprocess, sys, tempfile
from pathlib import Path
from goi import NEN_TANG, TIN, bam, bay_gio, chay, dau_khoa, doc_kiem, doc_mo_ta, dung, dung_cho, gio, kem_nhan, khoa_tin, loi_nhan, ssh, tu_choi
KHOA = Path.home() / ".ssh/duyet-phim"


def khong_mat_khau():
    r = subprocess.run([ssh(), "-y", "-P", "", "-f", str(KHOA)], capture_output=True)
    if r.returncode and b"passphrase" not in r.stderr: tu_choi("không đọc được khóa: " + r.stderr.decode("utf-8", "replace").strip(), "sửa quyền tệp khóa rồi chạy lại")
    return r.returncode == 0


def khoa_cong_khai():
    if not KHOA.with_suffix(".pub").is_file(): tu_choi(f"thiếu {KHOA.with_suffix('.pub')}", f'chạy: ssh-keygen -y -f "{KHOA}" rồi lưu kết quả vào tệp đó')
    return KHOA.with_suffix(".pub").read_text(encoding="utf-8").split()[1]


def tao_khoa():
    cu = khoa_tin()
    if cu and (not KHOA.exists() or cu != khoa_cong_khai()):
        tu_choi(f"dự án đã có người duyệt khác (khóa {dau_khoa(cu)}), không ghi đè", f"nhờ người đó duyệt. Muốn đổi người duyệt thì người phụ trách dự án tự xóa {TIN.as_posix()} rồi chạy lại lệnh này")
    if not KHOA.exists():
        KHOA.parent.mkdir(exist_ok=True); print("Đặt mật khẩu cho khóa duyệt. Không để trống, không đưa cho ai, kể cả AI.")
        subprocess.run([ssh(), "-q", "-t", "ed25519", "-C", "nguoi-duyet", "-f", str(KHOA)], check=True)
    if khong_mat_khau(): tu_choi("khóa chưa có mật khẩu nên ai cũng ký thay được", f'ssh-keygen -p -f "{KHOA}" rồi chạy lại lệnh này')
    ma = khoa_cong_khai()
    TIN.parent.mkdir(exist_ok=True); TIN.write_text(f"nguoi-duyet ssh-ed25519 {ma}\n", encoding="utf-8")
    print(f"XONG: khóa công khai {dau_khoa(ma)} nằm ở {TIN.resolve()}. Khóa riêng ở lại máy bạn, không chép vào dự án, không nạp vào ssh-agent (ssh-add): nạp rồi thì chương trình khác ký được mà không cần mật khẩu.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2: tu_choi("cần một tham số: tap/<số tập> hoặc --tao-khoa")
    if not sys.stdin.isatty(): tu_choi("chỉ người duyệt tự chạy trong cửa sổ dòng lệnh, agent không ký thay")
    if not Path("tap").is_dir(): tu_choi("không thấy thư mục tap/", "chạy lại từ gốc dự án")
    dung_cho(TIN)
    if sys.argv[1] == "--tao-khoa": return tao_khoa()
    tap = sys.argv[1].replace("\\", "/").rstrip("/"); d = Path(tap)
    if not re.fullmatch(r"tap/\d{2}", tap) or not (d / "xem-thu.mp4").is_file(): tu_choi(f"không thấy {tap}/xem-thu.mp4")
    if not (d / "mo-ta.txt").is_file(): tu_choi(f"thiếu {tap}/mo-ta.txt", "viết mô tả trước, vì chữ ký duyệt cả mô tả")
    for p in (d / "xem-thu.mp4", d / "mo-ta.txt", d / "kiem.json", d / "duyet.json"): dung_cho(p)
    khoa = khoa_tin()
    if not khoa: tu_choi("dự án chưa có người duyệt", "người phụ trách dự án chạy duyet.py --tao-khoa trước")
    if not KHOA.exists() or khoa != khoa_cong_khai(): tu_choi(f"bạn không phải người duyệt của dự án này (khóa {dau_khoa(khoa)})", "nhờ người duyệt chạy lệnh này trên máy của họ")
    if khong_mat_khau(): tu_choi("khóa chưa có mật khẩu nên ai cũng ký thay được")
    chu = doc_mo_ta(d / "mo-ta.txt"); ma, ma_mo_ta = bam((d / "xem-thu.mp4").read_bytes()), bam(chu.encode()); ma_kiem = doc_kiem(d, ma)
    sua = datetime.datetime.fromtimestamp((d / "xem-thu.mp4").stat().st_mtime).astimezone(); phut = int((datetime.datetime.now().astimezone() - sua).total_seconds() // 60)
    print(f"Mô tả sẽ đăng kèm:\n---\n{kem_nhan(chu)}\n---\n" + "".join(f"Lưu ý: mô tả dài {len(kem_nhan(chu))} ký tự, {n} chỉ cho {dai} nên sẽ từ chối.\n" for n, dai in NEN_TANG.items() if len(kem_nhan(chu)) > dai) + f"Bạn sắp duyệt đăng {tap}/xem-thu.mp4, mã {ma[:12]}, cùng mô tả trên.\nPhim được sửa lần cuối lúc {gio(sua.isoformat())}, cách đây {phut // 60} giờ {phut % 60} phút. Nếu bạn xem phim trước giờ đó thì đây KHÔNG phải bản bạn đã xem.\nKết quả kiểm: 0 lỗi máy bắt được. Bạn đã xem hết đúng bản này chưa?")
    if input("Gõ DUYET để ký: ").strip() != "DUYET": tu_choi("chưa ký")
    noi_dung = (tap, ma, ma_mo_ta, ma_kiem, bay_gio())
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "loi"; f.write_bytes(loi_nhan(*noi_dung))
        if subprocess.run([ssh(), "-q", "-Y", "sign", "-f", str(KHOA), "-n", "duyet-phim", str(f)]).returncode: tu_choi("chưa ký được, có thể gõ sai mật khẩu", "chạy lại lệnh này")
        ky = Path(t, "loi.sig").read_text(encoding="utf-8")
    if not dung(khoa, ky, *noi_dung): tu_choi("chữ ký không khớp ho-so/nguoi-duyet.txt")
    (d / "duyet.json").write_text(json.dumps({"trang_thai": "da_duyet", "sha256": ma, "sha256_mo_ta": ma_mo_ta, "luc_duyet": noi_dung[-1], "chu_ky": ky}, indent=1), encoding="utf-8"); print(f"ĐÃ DUYỆT {tap} lúc {gio(noi_dung[-1])}. Duyệt nhầm thì chạy huy.py {tap}")


if __name__ == "__main__": chay(main)
