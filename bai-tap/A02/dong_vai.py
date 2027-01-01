"""Mô hình đóng thế cho các bài thử của A02: làm đúng từng bước, không nhớ gì giữa các bước."""
from pathlib import Path
import tach_lai as T
from mo_hinh import HET, dung_tool
O = Path(__file__).resolve().parent
CHUNG = '"""Đổi giờ."""\n\n\ndef ra_moc(giay, dau=","):\n    ms = round(giay * 1000)\n    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{dau}{ms % 1000:03d}"\n\n\ndef ra_giay(moc):\n    gio, phut, giay = moc.strip().replace(",", ".").split(":")\n    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)\n\n\ndef ra_giay_long(moc):\n    """Như ra_giay, nhưng bỏ qua phần thừa."""\n    return ra_giay(":".join(moc.split(":")[:3]))\n'
THU_TU = ["srt", "vtt", "doc", "doi", "bao_cao"]; KE = [{"tep": T.CHUNG, "viec": "tạo"}] + [{"tep": f"ma/{t}.py", "viec": "dùng chung"} for t in THU_TU]


def pha(tep):
    """Kịch bản đúng cho một bước: sửa đúng tệp đó."""
    if tep == T.CHUNG: return [dung_tool("tao_tep", duong_dan=tep, noi_dung=CHUNG), HET]
    goc = (O / "du-an" / tep).read_text(encoding="utf-8"); i = goc.index("\ndef _"); cu = goc[i:goc.index("\n\n\n", i)]; vtt = "vtt" in tep
    moi = "\nfrom ma.thoi_gian import ra_moc\n\n\ndef _moc(giay):\n    return ra_moc(giay" + (', "."' if vtt else "") + ")" if "_moc" in cu else f"\nfrom ma.thoi_gian import ra_giay{'_long' if 'doi' in tep else ''} as _giay"      # bản gốc của doi.py bỏ qua phần thừa, phải giữ
    return [dung_tool("sua_tep", duong_dan=tep, cu=cu, moi=moi), HET]


class DienVien:
    """Nhìn đề bài để biết đang ở bước nào, như mô hình thật: không nhớ gì giữa các bước. Ghi lại từng lần gọi ra đĩa để đếm qua các lần chạy."""
    ten = "đóng thế"
    def __init__(s, so): s.so = Path(so)
    def goi(s, he, tin, khai, ra, giay):
        de = tin[0]["content"]; tep = de.rsplit("chỉ sửa ", 1)[1][:-1] if "Làm bước" in de else "ke-hoach"
        with open(s.so, "a", encoding="utf-8") as f: f.write(tep + "\n")
        ds = [dung_tool("nop_ke_hoach", buoc=KE), HET] if tep == "ke-hoach" else pha(tep); return {"vao": 100, "ra": 50, **ds[min((len(tin) - 1) // 2, 1)]}
