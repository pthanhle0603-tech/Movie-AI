"""Khóa chống lặp có ích gì: máy chủ GHI phiếu rồi mới làm mất phản hồi. HTTP thật, không gọi mô hình.  python doi_chung.py"""
import json, sys
from ben import Loi, NganSach, http_goi, thu_lai
from may_chu import MayChu
sys.stdout.reconfigure(encoding="utf-8")


def mot(khoa, lap_an_toan):
    with MayChu({"/phieu": ["mat-loi"]}) as m:
        ns = NganSach(1, 60)
        try: so = json.loads(thu_lai("gửi phiếu", lambda: http_goi(f"{m.url}/phieu", {"viec": "T07"}, khoa), ns, lambda *a, **k: None, lap_an_toan=lap_an_toan))["so"]; biet = f"nhận được số {so}"
        except Loi as e: biet = f"dừng, khong_ro={e.khong_ro}: {e.ma}"
        return len(m.phieu), biet


CA = (("Thử lại, không có khóa", {}, True), ("Không có khóa nên không dám thử lại", {}, False), ("Thử lại, có khóa (cách đang dùng)", {"Idempotency-Key": "viec-T07"}, True))
def bang(): return ["| Cách | Phiếu trên máy chủ | Bên gửi biết gì |", "|---|---|---|", *(f"| {t} | {n} | {b} |" for t, n, b in ((t, *mot(k, l)) for t, k, l in CA))]
if __name__ == "__main__": print("\n".join(bang()))
