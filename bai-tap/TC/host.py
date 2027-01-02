"""Host: gửi yêu cầu, chạy tool mô hình đề xuất, trả kết quả, lặp lại. Tin nhắn theo đúng khuôn Messages API.

Ba luật của bài này nằm ở đây:
  1. Mọi tool_use của một lượt đều có đúng một tool_result cùng id, tất cả trong MỘT tin user ngay sau đó, kể cả tool hỏng hay không được chạy.
  2. Lệnh ghi luôn kèm khóa chống lặp do host tạo từ id của tool_use. Mất phản hồi thì gửi lại bằng chính khóa đó.
  3. tool_choice chỉ là auto hoặc none, tool nào cũng strict. Không bao giờ ép gọi tool, nên chạy được cả trên mô hình từ chối ép."""
import hashlib, json, time
from concurrent.futures import ThreadPoolExecutor
from cong_cu import BO, GHI, TOOL, nguyen, soat, strict
from so_viec import LoiMang, LoiTool

HE = """Bạn là trợ lý sổ việc của một xưởng phim hoạt hình. Chỉ trả lời theo dữ liệu tool trả về, nêu mã việc kèm theo.
Các lệnh không phụ thuộc nhau thì gọi cùng lúc trong một lượt. Lệnh nào báo lỗi thì đọc loi, goi_lai, lam_tiep rồi làm theo.
Trả lời ngắn bằng tiếng Việt. Việc nào không làm được thì nói rõ."""
LUOT_CUOI = "Hết lượt tra cứu cho câu hỏi này, lượt tới không gọi được tool nữa. Trả lời từ những gì đã có. Chưa đủ thì nói rõ còn thiếu gì và người dùng nên hỏi tiếp thế nào."
NHIEU_NHAT = 12      # lệnh mỗi lượt


class Host:
    def __init__(s, goi, so, loai, model="claude-opus-5-5", phien="phien", luot=8, ra=4000, phai_goi=False, lai=2, nghi=0.3):
        s.goi, s.so, s.ten_tool, s.model, s.phien, s.luot, s.ra, s.phai_goi, s.lai, s.nghi, s.vet = goi, so, BO[loai], model, phien, luot, ra, phai_goi, lai, nghi, []

    def yeu_cau(s, tin, cuoi=False):
        """Lượt cuối dùng none: mô hình buộc phải trả lời bằng chữ từ những gì đã có, thay vì gọi thêm tool rồi bị cắt ngang."""
        return {"model": s.model, "max_tokens": s.ra, "system": HE, "messages": tin, "tools": [strict(TOOL[t]) for t in s.ten_tool], "tool_choice": {"type": "none" if cuoi else "auto"}}

    def chay(s, cau):
        tin = [{"role": "user", "content": cau}]; da_goi = nhac = False; hong = 0; luot = 0; tran = s.luot
        def ra(tt, chu=""): return {"trang_thai": tt, "tra_loi": chu, "luot": luot, "tin": tin, "vet": s.vet}
        while luot < tran:
            luot += 1; yc = s.yeu_cau(tin, luot == tran); p = s.goi(yc); sr, khoi = p["stop_reason"], p["content"]; lenh = [k for k in khoi if k["type"] == "tool_use"]
            s.vet.append({"luot": luot, "tool_choice": yc["tool_choice"]["type"], "stop_reason": sr, "goi": [(k["name"], k["input"]) for k in lenh]})
            if sr in ("max_tokens", "schema_enforcement_failed"):      # phản hồi dở dang: bỏ cả, không chạy lệnh nào trong đó
                hong += 1; tran += 1      # lượt hỏng không tính, để lượt cuối luôn đi kèm lời báo hết lượt
                if hong > 2: return ra(sr)
                if sr == "max_tokens": s.ra *= 2
                continue
            if sr not in ("tool_use", "end_turn") or (sr == "tool_use") != bool(lenh): return ra(sr if sr not in ("tool_use", "end_turn") else "phan_hoi_mau_thuan")
            chu = "\n".join(k["text"] for k in khoi if k["type"] == "text").strip()
            if sr == "end_turn":
                if s.phai_goi and not da_goi and not nhac:      # auto không hứa là sẽ gọi, nên host phải tự kiểm và nhắc một lần
                    nhac = True; tran = max(tran + 1, luot + 2); tin += ([{"role": "assistant", "content": khoi}] if khoi else []) + [{"role": "user", "content": f"Chưa có tool nào được gọi nên chưa có gì thay đổi hay được tra. Đủ thông tin thì dùng {' hoặc '.join(s.ten_tool)}. Thiếu thì nói rõ thiếu gì."}]; continue
                return ra("khong_goi_tool" if s.phai_goi and not da_goi else "het_luot_tra_cuu" if luot == tran else "xong", chu)      # câu trả lời lúc hết lượt có thể thiếu, nơi gọi phải phân biệt được
            # khối của mô hình gửi lại nguyên vẹn, kể cả khối thinking
            tin += [{"role": "assistant", "content": khoi}, {"role": "user", "content": s.tra_ket_qua(lenh)}]; da_goi = True
            if luot == tran - 1: tin[-1]["content"].append({"type": "text", "text": LUOT_CUOI})      # chữ đứng SAU mọi tool_result. Không nói thì mô hình tưởng tool bị hỏng
        return ra("het_luot")

    def tra_ket_qua(s, lenh):
        """Một tin, đúng thứ tự, đủ id. Toàn lệnh đọc thì chạy song song. Có lệnh ghi thì chạy lần lượt theo thứ tự mô hình đưa ra."""
        vao = lenh[:NHIEU_NHAT]
        if any(k["name"] in GHI for k in vao): kq = [s.mot(k) for k in vao]
        else:
            with ThreadPoolExecutor(max(len(vao), 1)) as ex: kq = list(ex.map(s.mot, vao))
        kq += [({"loi": [{"truong": None, "loai": "qua_nhieu_lenh", "can": f"tối đa {NHIEU_NHAT} lệnh một lượt"}], "goi_lai": True, "lam_tiep": "Lệnh này chưa chạy. Gọi lại ở lượt sau."}, True)] * (len(lenh) - len(vao))
        return [{"type": "tool_result", "tool_use_id": k["id"], "content": json.dumps(than, ensure_ascii=False), **({"is_error": True} if loi else {})} for k, (than, loi) in zip(lenh, kq)]

    def mot(s, k):
        """Chạy một lệnh. Không bao giờ ném lỗi ra ngoài: lỗi nào cũng thành (thân, True)."""
        def loi(loai, can, lai, tiep): return {"loi": [{"truong": None, "loai": loai, "can": can}], "goi_lai": lai, "lam_tiep": tiep}, True
        ten, vao = k["name"], k["input"]
        if ten not in s.ten_tool: return loi("cong_cu_la", ", ".join(s.ten_tool), True, "Tool này không có trong việc đang làm. Chỉ dùng tool nêu ở can nếu đúng việc cần.")
        if sai := soat(TOOL[ten], vao): return {"loi": sai, "goi_lai": True, "lam_tiep": "Chưa chạy. Chỉ sửa các trường nêu trong loi rồi gọi lại. Không suy ra được từ lời người dùng thì hỏi lại."}, True
        them = {"khoa": hashlib.sha256(f"{s.phien}:{k['id']}".encode()).hexdigest()[:32]} if ten in GHI else {}
        for lan in range(s.lai + 1):
            try: return getattr(s.so, ten)(**nguyen(vao), **them), False
            except LoiTool as e: return e.than, True
            except LoiMang:
                s.vet.append({"mat_phan_hoi": ten, "lan": lan + 1}); 
                if lan < s.lai: time.sleep(s.nghi * 2 ** lan)
            except Exception as e: s.vet.append({"tool_hong": ten, "loi": type(e).__name__}); return loi("cong_cu_hong", "không phải lỗi tham số", False, "Gọi lại cũng không được. Báo người dùng là tool hỏng.")      # câu lỗi gốc có thể chứa đường dẫn, không đưa cho mô hình
        if ten in GHI: return loi("khong_ro", "xem lại dữ liệu", False, "Mất kết nối, CHƯA RÕ đã ghi hay chưa. Đừng ghi lại. " + ("Tìm theo tiêu đề bằng tim_viec để biết" if ten == "tao_viec" else "Xem lại việc đó bằng xem_viec để biết") + ", không được thì báo người dùng.")
        return loi("mat_ket_noi", "thử lại sau", False, f"Đã thử {s.lai + 1} lần không được. Báo người dùng thử lại sau.")


def qua_sdk(client):
    """Nối với Messages API bằng SDK chính thức."""
    return lambda yc: client.messages.create(**yc).to_dict()
