"""Hủy duyệt một tập khi duyệt nhầm. Không xóa tệp nào: chữ ký và các gói được dời sang tap/NN/da-huy/<giờ hủy>/.
  python <đường dẫn skill>/scripts/huy.py tap/01        mã 0: đã hủy; mã 2: từ chối, có lý do
Chữ ký có giờ duyệt trước giờ hủy thì goi.py không nhận nữa, kể cả khi ai đó chép lại duyet.json cũ."""
import json, os, re, sys
from pathlib import Path
from goi import NEN_TANG, bay_gio, chay, doc_json, dung_cho, gio, tu_choi


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2: tu_choi("cần một tham số: tap/<số tập>")
    tap = sys.argv[1].replace("\\", "/").rstrip("/"); d = Path(tap)
    if not re.fullmatch(r"tap/[0-9]{2}", tap) or not d.is_dir(): tu_choi(f"không thấy tập '{tap}', đường dẫn phải có dạng tap/01, chạy từ gốc dự án")
    luc = bay_gio(); kho = d / "da-huy" / re.sub(r"[^0-9]", "", luc[:23]); doi = [(d / "duyet.json", kho / "duyet.json")] + [(d / "goi-dang" / n, kho / n) for n in NEN_TANG]
    for p in (d / "huy-duyet.json", kho, *(a for a, _ in doi)): dung_cho(p)
    doi = [(a, b) for a, b in doi if a.exists()]
    so = d / "huy-duyet.json"; da_huy = (doc_json(so) or {}).get("lan_duyet_da_huy", [])
    try: lan = json.loads((d / "duyet.json").read_text(encoding="utf-8-sig")).get("luc_duyet")
    except (OSError, ValueError, AttributeError): lan = None      # tệp duyệt thiếu hoặc hỏng thì goi.py cũng không nhận
    if lan and lan not in da_huy: da_huy.append(lan)
    try: so.write_text(json.dumps({"luc": luc, "lan_duyet_da_huy": da_huy}, indent=1), encoding="utf-8")      # ghi trước, để dở giữa chừng thì chữ ký cũ vẫn hết hiệu lực
    except OSError as e: tu_choi(f"CHƯA hủy được gì, không ghi được {so.as_posix()}: {e.strerror}. Chữ ký cũ vẫn còn hiệu lực, đừng đăng", "bỏ thuộc tính chỉ đọc của tệp đó rồi chạy lại lệnh này")
    try:
        if doi: kho.mkdir(parents=True)
        for a, b in doi: os.replace(a, b)
    except OSError as e: tu_choi(f"mới hủy được một phần: {e.strerror}. Chữ ký cũ đã hết hiệu lực nhưng gói có thể còn trong {tap}/goi-dang, đừng đăng", "đóng chương trình đang mở phim rồi chạy lại lệnh này")
    if doi: print(f"ĐÃ HỦY {tap} lúc {gio(luc)}. Đã dời {', '.join(a.name for a, _ in doi)} sang {kho.as_posix()}/. Phim gốc còn nguyên.")
    else: print(f"ĐÃ GHI GIỜ HỦY {tap}: {gio(luc)}. Máy này không có chữ ký hay gói nào để dời. Chữ ký ký trước giờ đó, nếu sau này mới chép từ máy khác về, cũng không dùng được.")
    print(f"Mới hủy trên máy này. Máy khác có tập này thì phải nhận {so.as_posix()} (qua git hoặc chép sang) và bỏ gói cũ, nếu không vẫn đóng gói được.")
    print("Phim đã đăng thì phải tự vào nền tảng để ẩn hoặc xóa. Muốn đăng lại thì kiểm phim, duyệt và đóng gói lại từ đầu.")


if __name__ == "__main__": chay(main)
