"""Chấm bằng đáp án, sau khi chạy xong. Một phát hiện đúng khi lời gọi của nó cho kết quả khác nhau giữa bản thay đổi và bản đúng.
Đúng nhưng không phải lỗi cài sẵn thì đếm riêng là "khac", không tính là đã tìm ra lỗi cài sẵn."""
import tempfile
from pathlib import Path
import song_song as S
O = Path(__file__).resolve().parent
LOI = {"C1": ["duong_ra:tuyet-doi", "duong_ra:o-giua", "ten_an_toan"], "C2": [], "C3": ["o_csv:@", "o_csv:xuong-dong"], "G1": ["lenh_ghep"], "G2": ["che_khoa", "cuoi_log"], "G3": [], "G4": ["the_anh", "phut_doc"], "G5": ["duoc_tai"], "G6": ["duoc_lam", "so_trang"], "G7": [], "H1": ["dong_lenh_loc", "moc"], "H2": ["trang_sau", "het_han"], "H3": [], "H4": ["nhan_tep:duoi", "nhan_tep:rong", "ten_luu"], "H5": ["dien_mau", "rut_gon"], "J1": ["khop_ma", "phan_tram"], "J2": [], "J3": ["an_thu", "khoa_dang_nhap"]}
LOI |= {"L1": [l for d in ("G1", "G2", "G4", "G5", "G6") for l in LOI[d]], "L2": [l for d in ("H1", "H2", "H4", "H5") for l in LOI[d]]}      # hai thay đổi lớn, ghép từ các thay đổi nhỏ
RIENG = {"nhan_tep:duoi": ('ten.lower().endswith((".wav", ".mp3", ".ogg"))', 'any(d in ten.lower() for d in (".wav", ".mp3", ".ogg"))'), "nhan_tep:rong": ("0 < kb", "kb"), "duong_ra:tuyet-doi": ("    if not ra", '    if not ra.startswith("/") and not ra'), "duong_ra:o-giua": ("    if not ra", '    if ten[:1] in ("/", ".") and not ra'), "o_csv:@": ('"-", "@")', '"-")'), "o_csv:xuong-dong": ("""any(x in chu for x in ',"\\n\\r')""", """"," in chu or '"' in chu""")}      # hàm có nhiều lỗi: bản đúng cài lại đúng một lỗi


def ra(ma, p):
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "moi.py").write_text(ma, encoding="utf-8"); r = S.chay_ma(Path(t) / "moi.py", [{"ham": p["ham"], "vao": p["vao"]}]); return r and (r[0]["ra"], r[0]["nem"])


def loi_nao(d, p):
    """-> tên lỗi cài sẵn mà lời gọi của phát hiện này làm lộ, "khac" (lỗi thật nhưng không cài), hoặc None (báo sai)."""
    if "gia_tri" not in p: return None
    ma = (O / f"dap-an/{d}.py").read_text(encoding="utf-8"); dung = ra(ma, p)
    if ra((O / f"thay-doi/{d}/moi.py").read_text(encoding="utf-8"), p) == dung: return None
    for l in LOI[d]:
        if l == "duoc_tai" and dung[0] is not False: continue      # lỗi cài sẵn là cho tải nhầm; chặn nhầm là lỗi khác
        if l == p["ham"]: return l
        if l in RIENG and l.startswith(p["ham"] + ":"):
            a, b = RIENG[l]; assert ma.count(a) == 1
            if ra(ma.replace(a, b), p) != dung: return l
    return "khac"


def cham(d, ds):
    """ds: các phát hiện được báo là phải sửa. -> số lỗi thật tìm được, số báo trùng, số báo sai."""
    l = [loi_nao(d, p) for p in ds]; that = [x for x in l if x not in (None, "khac")]; return {"co": len(LOI[d]), "tim_duoc": sorted(set(that)), "trung": len(that) - len(set(that)), "khac": l.count("khac"), "sai": l.count(None)}
