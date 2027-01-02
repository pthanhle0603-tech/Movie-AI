"""Cách đối chứng: một phiên làm hết trong một lần gọi, cùng tài liệu, cùng mô hình. Cũng được phép dừng hoặc chuyển người."""
import cua as C
from quy_trinh import CA, CACH_GHI, CHET, CHU, DS, K, LOAI, VO
HE = """Bạn xử lý phiếu gửi tới nhóm làm công cụ phụ đề của một xưởng phim. Làm trọn trong một lần:
1. Phân loại: loi (hàm chạy sai), tinh_nang (xin thêm), cau_hoi (hỏi cách dùng), hoặc nguoi (không chắc, nhiều việc, thiếu thông tin, không phải việc của công cụ, hoặc hàm đang chạy đúng như tài liệu: chuyển cho người, ghi ly_do).
2. loi hoặc tinh_nang: viết 1 hoặc 2 ca thử trong ca, ca đầu đúng tình huống của phiếu, kết quả mong đợi tính theo tài liệu và theo phiếu. Test phải đỏ trên mã đang có lỗi hoặc chưa có tính năng.
3. cau_hoi: trả lời trong tra_loi, trich chép nguyên văn câu tài liệu làm căn cứ. Tài liệu không có thì chuyển cho người.
Phần không dùng tới thì để rỗng. """ + CACH_GHI + "\n\nTÀI LIỆU\n" + C.TAI_LIEU + VO
KHUON = K(loai={"enum": [*LOAI[:3], "nguoi"]}, ham=CHU, ly_do=CHU, ca=DS(CA["items"], maxItems=3), tra_loi=CHU, trich=DS(CHU))


def mot_phien(goi, phieu):
    r = goi("mot-phien", HE, f"<phieu>\n{phieu}\n</phieu>", KHUON); n = r["nop"]; k = {"phieu": phieu, "tuyen": n and n["loai"], "ham": n and n["ham"], "san_pham": None, "ket": "nguoi", "ly_do": n["ly_do"] if n else r["ly_do"], "dung_o": None, "buoc": [{"buoc": "mot-phien", "ra": n, "cua": "không có cửa", **{x: r.get(x) or 0 for x in ("giay", "token", "usd")}}]}
    if r.get("loi_api") or r["ly_do"] in CHET: return k | {"ket": "hong", "ly_do": str(r.get("loi_api") or r["ly_do"])}
    if not n or n["loai"] == "nguoi": return k
    if n["loai"] == "cau_hoi": return k | {"ket": "xong", "san_pham": {"tra_loi": n["tra_loi"], "trich": n["trich"]}}
    ts = None if n["ham"] not in C.MUC else C.ten_ts(n["ham"])
    if not C.ten_hop_le(n["ham"]): return k | {"ket": "dung", "ly_do": "tên hàm không dùng được"}
    ca, v = C.doc_ca(n["ca"], n["ham"], None if n["loai"] == "tinh_nang" else ts or [], [])      # chỉ kiểm tới mức dựng được tệp test
    return k | {"ket": "dung", "ly_do": v} if v else k | {"ket": "xong", "san_pham": {"test": C.viet_test(n["ham"], ca, "Sinh bằng một phiên")}}


