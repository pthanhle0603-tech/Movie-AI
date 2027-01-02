"""Sổ việc: nơi dữ liệu thật sự bị đọc và ghi. Mọi lệnh ghi BẮT BUỘC có khóa chống lặp.
Việc và khóa nằm chung một tệp, thay bằng một lần os.replace: không có lúc nào việc đã ghi mà khóa chưa ghi."""
import hashlib, json, os, threading, unicodedata
from pathlib import Path
MOI_TRANG, MOI_DOAN, MOI_GHI_CHU = 10, 400, 5      # số việc mỗi trang, số ký tự mô tả và số ghi chú mỗi lần xem
_KHOA, _GIU = {}, threading.Lock()      # mỗi tệp một khóa, dùng chung cho mọi SoViec trong tiến trình


class LoiTool(Exception):
    """Lỗi nói được cho mô hình: trường nào, loại gì, cần gì, có nên gọi lại không, làm gì tiếp."""
    def __init__(s, truong, loai, can, goi_lai, lam_tiep): s.than = {"loi": [{"truong": truong, "loai": loai, "can": can}], "goi_lai": goi_lai, "lam_tiep": lam_tiep}; super().__init__(loai)


class LoiMang(Exception):
    """Không nhận được phản hồi. Lệnh có thể đã chạy rồi."""


def gon(s): return unicodedata.normalize("NFC", s).lower().split()
def bo_dau(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("đ", "d")) if not unicodedata.combining(c))
def so(ma): return int(ma.split("-")[1])


class SoViec:
    def __init__(s, tep):
        s.tep = Path(tep)
        with _GIU: s.khoa_luong = _KHOA.setdefault(str(s.tep.resolve()), threading.RLock())
    def doc(s):
        with s.khoa_luong: return json.loads(s.tep.read_text(encoding="utf-8"))      # Windows không cho thay tệp đang có người mở để đọc

    def _mot(s, d, ma):
        v = next((v for v in d["viec"] if v["ma"] == ma), None)
        if not v: raise LoiTool("ma", "khong_ton_tai", "mã có trong sổ", False, "Đúng dạng nhưng sổ không có mã này. Dùng tim_viec để tìm, hoặc hỏi lại người dùng. Đừng thử lần lượt.")
        return v

    def _ghi(s, khoa, lenh, lam):
        """Cùng khóa, cùng lệnh: trả lại kết quả cũ, không ghi nữa. Cùng khóa mà khác lệnh: từ chối."""
        if not khoa: raise ValueError("lệnh ghi phải có khóa chống lặp")
        bam = hashlib.sha256(json.dumps(lenh, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        with s.khoa_luong:
            d = s.doc(); cu = d["khoa"].get(khoa)
            if cu:
                if cu["bam"] != bam: raise ValueError("khóa này đã dùng cho một lệnh khác")
                return cu["ket_qua"]
            kq = lam(d); d["khoa"][khoa] = {"bam": bam, "ket_qua": kq}
            tam = s.tep.with_suffix(".tam"); tam.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(tam, s.tep); return kq

    # ---------- đọc ----------
    def tim_viec(s, tu_khoa, trang_thai, tap, sau_ma):
        """Trang sau tính theo mã việc cuối đã thấy, không theo số trang: việc vừa đổi trạng thái không làm trang bị trượt."""
        chu = bo_dau(tu_khoa or "").split(); hop = [v for v in s.doc()["viec"] if all(c in bo_dau(v["tieu_de"] + " " + v["mo_ta"]) for c in chu) and trang_thai in (None, v["trang_thai"]) and tap in (None, v["tap"])]
        con = sorted((v for v in hop if not sau_ma or so(v["ma"]) > so(sau_ma)), key=lambda v: so(v["ma"])); trang = con[:MOI_TRANG]; het = len(con) <= MOI_TRANG
        return {"tong_khop": len(hop), "viec": [{k: v[k] for k in ("ma", "tieu_de", "trang_thai")} for v in trang], "con_nua": not het,
                **({} if het else {"lam_tiep": f"Còn {len(con) - MOI_TRANG} việc chưa hiện. Cần thì gọi lại với sau_ma = {trang[-1]['ma']}, giữ nguyên bộ lọc."})}

    def xem_viec(s, ma, tu_ky_tu, bo_qua_ghi_chu):
        v = s._mot(s.doc(), ma); dau = tu_ky_tu or 0; bo = bo_qua_ghi_chu or 0; gc = v["ghi_chu"][:max(len(v["ghi_chu"]) - bo, 0)]; con = []
        if dau + MOI_DOAN < len(v["mo_ta"]): con.append(f"CHƯA đọc hết mô tả, còn {len(v['mo_ta']) - dau - MOI_DOAN} ký tự. Phần sau có thể nói ngược lại phần này, nên đừng kết luận từ mô tả khi chưa đọc hết. Gọi lại với tu_ky_tu = {dau + MOI_DOAN}.")
        if len(gc) > MOI_GHI_CHU: con.append(f"Còn {len(gc) - MOI_GHI_CHU} ghi chú cũ hơn. Cần thì gọi lại với bo_qua_ghi_chu = {bo + MOI_GHI_CHU}.")
        return {**{k: v[k] for k in ("ma", "tieu_de", "trang_thai", "tap")}, "mo_ta": v["mo_ta"][dau:dau + MOI_DOAN], "ghi_chu": gc[-MOI_GHI_CHU:], "so_ghi_chu": len(v["ghi_chu"]),
                **({"lam_tiep": " ".join(con)} if con else {})}

    # ---------- ghi ----------
    def cap_nhat_viec(s, ma, trang_thai, ghi_chu, khoa):
        def lam(d):
            v = s._mot(d, ma); ra = {"ma": ma, "trang_thai_cu": v["trang_thai"]}
            if trang_thai: v["trang_thai"] = trang_thai
            if ghi_chu: v["ghi_chu"].append(ghi_chu)
            return {**ra, "trang_thai": v["trang_thai"], "so_ghi_chu": len(v["ghi_chu"])}
        if not trang_thai and not ghi_chu: raise LoiTool("trang_thai", "thieu", "trang_thai hoặc ghi_chu, ít nhất một", True, "Chưa ghi gì. Điền điều cần đổi rồi gọi lại. Người dùng chưa nói đổi gì thì hỏi lại.")
        return s._ghi(khoa, ["cap_nhat_viec", ma, trang_thai, ghi_chu], lam)

    def tao_viec(s, tieu_de, mo_ta, tap, khoa):
        def lam(d):
            cu = next((v for v in d["viec"] if gon(v["tieu_de"]) == gon(tieu_de)), None)
            if cu: raise LoiTool("tieu_de", "da_ton_tai", "tiêu đề chưa có trong sổ", False, f"Đã có {cu['ma']} cùng tiêu đề, không tạo thêm. Báo người dùng mã đó.")
            ma = f"XP-{max(so(v['ma']) for v in d['viec']) + 1:02d}"; d["viec"].append({"ma": ma, "tieu_de": tieu_de, "trang_thai": "mo", "tap": tap, "mo_ta": mo_ta, "ghi_chu": []}); return {"ma": ma, "tieu_de": tieu_de, "trang_thai": "mo"}
        return s._ghi(khoa, ["tao_viec", tieu_de, mo_ta, tap], lam)


def tao_so(tep):
    """Mười việc thật của xưởng (../du-lieu-viec) cộng 38 việc bịa để sổ đủ dài mà phải phân trang."""
    that = json.loads((Path(__file__).resolve().parents[1] / "du-lieu-viec/viec.json").read_text(encoding="utf-8"))
    viec = [{k: v[k] for k in ("ma", "tieu_de", "trang_thai", "tap", "mo_ta")} | {"ghi_chu": []} for v in that]
    mau = ["Cảnh {c} thiếu bóng đổ", "Cảnh {c} nhạc to hơn lời", "Cảnh {c} phụ đề quá dài", "Cảnh {c} máy quay xuyên tường"]; tt = ["mo", "dang-lam", "mo", "cho-duyet", "xong"]
    for i in range(11, 49): viec.append({"ma": f"XP-{i:02d}", "tieu_de": mau[i % 4].format(c=f"C{i}"), "trang_thai": tt[i % 5], "tap": 2 + i % 3, "mo_ta": f"Thấy khi xem bản nháp tập {2 + i % 3}, cảnh C{i}.", "ghi_chu": []})
    viec[19]["mo_ta"] += " " + " ".join(f"Lần thử {k}: đổi thông số {k}, chưa hết." for k in range(1, 25)) + " Lần thử 25: hết lỗi khi giảm độ dài câu xuống 32 ký tự."
    Path(tep).write_text(json.dumps({"viec": viec, "khoa": {}}, ensure_ascii=False, indent=1), encoding="utf-8"); return SoViec(tep)
