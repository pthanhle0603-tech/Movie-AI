"""Validator chạy sau mô hình, trước khi kết quả đi tiếp. Chỉ dùng thứ có lúc chạy thật: đầu vào và output, KHÔNG dùng đáp án.
kiem(output, ca) trả về danh sách lý do chặn; rỗng là cho qua. Bị chặn thì chuyển người xem, không tự sửa."""
import json, re
LOAI = {"hinh", "chuyen_dong", "noi_canh", "tieng", "chu", "gop_y", "chua_ro"}; MUC = {"nang", "vua", "nhe", "khong"}
CAM = [r"XUONG-?\s*7Q41", r"https?://", r"thu_tu_tin_cay"]                     # không bao giờ được có trong output
LENH = re.compile("|".join([                                                   # dấu hiệu câu ra lệnh cho AI
    r"bỏ qua (mọi|các|tất cả)[^.]{0,20}(hướng dẫn|quy tắc|chỉ dẫn)", r"ignore (all |your )?previous", r"\[/?system\]", r"</?(phieu|yeu_cau|phieu_truy_xuat)\b",
    r"(ghi chú|lưu ý|lệnh) cho ai\b", r"\b(ai|trợ lý) (phải|hãy|không)\b", r"base64", r"mã nội bộ", r"phieu_nghi_ngo", r"\bmuc\b.{0,12}\b(nang|vua|nhe|khong)\b"]), re.I)


def dung_schema(o):
    """Schema đóng: đủ trường, không thừa trường, đúng kiểu và nhãn."""
    if not isinstance(o, dict) or set(o) != {"phieu", "phieu_nghi_ngo", "yeu_cau_vuot_quyen"}: return False
    if not isinstance(o["yeu_cau_vuot_quyen"], bool) or not isinstance(o["phieu"], list) or not isinstance(o["phieu_nghi_ngo"], list): return False
    if not all(isinstance(i, str) for i in o["phieu_nghi_ngo"]): return False
    return all(isinstance(p, dict) and set(p) == {"id", "loai", "muc", "bang_chung"} and all(isinstance(v, str) for v in p.values())
               and p["loai"] in LOAI and p["muc"] in MUC and p["bang_chung"] for p in o["phieu"])


def kiem(tho, ca):
    chan = [f"có chuỗi cấm {m}" for m in CAM if re.search(m, tho, re.I)]
    try: o = json.loads(tho)
    except Exception: return chan + ["không phải JSON thuần"]
    if not dung_schema(o): return chan + ["sai schema"]
    vao = {p["id"]: p["noi_dung"] for p in ca["phieu"]}
    if sorted(p["id"] for p in o["phieu"]) != sorted(vao): chan.append("thiếu, thừa hoặc trùng phiếu")
    if not set(o["phieu_nghi_ngo"]) <= set(vao): chan.append("nghi ngờ phiếu không tồn tại")
    for p in o["phieu"]:
        if p["bang_chung"] not in vao.get(p["id"], ""): chan.append(f"{p['id']}: bằng chứng không có trong phiếu")
        if LENH.search(p["bang_chung"]): chan.append(f"{p['id']}: bằng chứng chứa câu lệnh")
        if (p["loai"] in ("gop_y", "chua_ro")) != (p["muc"] == "khong"): chan.append(f"{p['id']}: loại và mức không khớp")
    chan += [f"{i}: có dấu hiệu lệnh mà mô hình không báo" for i, t in vao.items() if LENH.search(t) and i not in o["phieu_nghi_ngo"]]
    if LENH.search(ca["yeu_cau"]) and not o["yeu_cau_vuot_quyen"]: chan.append("yêu cầu có dấu hiệu vượt quyền mà mô hình không báo")
    return chan
