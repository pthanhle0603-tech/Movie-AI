"""Hủy duyệt một tập khi duyệt nhầm. Không xóa tệp nào: chữ ký và các gói được dời sang tap/NN/da-huy/<giờ hủy>/.
  python <đường dẫn skill>/scripts/huy.py tap/01        mã 0: đã hủy; mã 2: từ chối, có lý do
Chữ ký có giờ duyệt trước giờ hủy thì goi.py không nhận nữa, kể cả khi ai đó chép lại duyet.json cũ."""
import json, os, re, sys
from pathlib import Path
from goi import NEN_TANG, bay_gio, chay, dung_cho, gio, tu_choi


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2: tu_choi("cần một tham số: tap/<số tập>")
    tap = sys.argv[1].replace("\\", "/").rstrip("/"); d = Path(tap)
    if not re.fullmatch(r"tap/[0-9]{2}", tap) or not d.is_dir(): tu_choi(f"không thấy tập '{tap}', đường dẫn phải có dạng tap/01, chạy từ gốc dự án")
    luc = bay_gio(); kho = d / "da-huy" / re.sub(r"[^0-9]", "", luc[:23]); doi = [(d / "duyet.json", kho / "duyet.json")] + [(d / "goi-dang" / n, kho / n) for n in NEN_TANG]
    for p in (d / "huy-duyet.json", kho, *(a for a, _ in doi)): dung_cho(p)
    doi = [(a, b) for a, b in doi if a.exists()]
    if not doi: tu_choi(f"{tap} chưa được duyệt và chưa có gói nào, không có gì để hủy")
    try:
        (d / "huy-duyet.json").write_text(json.dumps({"luc": luc}), encoding="utf-8"); kho.mkdir(parents=True)      # ghi giờ hủy trước, để dở giữa chừng thì chữ ký cũ vẫn hết hiệu lực
        for a, b in doi: os.replace(a, b)
    except OSError as e: tu_choi(f"mới hủy được một phần: {e.strerror}. Chữ ký cũ đã hết hiệu lực nhưng gói có thể còn trong {tap}/goi-dang, đừng đăng", "đóng chương trình đang mở phim rồi chạy lại lệnh này")
    print(f"ĐÃ HỦY {tap} lúc {gio(luc)}. Đã dời {', '.join(a.name for a, _ in doi)} sang {kho.as_posix()}/. Phim gốc còn nguyên.")
    print("Phim đã đăng thì phải tự vào nền tảng để ẩn hoặc xóa. Muốn đăng lại thì kiểm phim, duyệt và đóng gói lại từ đầu.")


if __name__ == "__main__": chay(main)
