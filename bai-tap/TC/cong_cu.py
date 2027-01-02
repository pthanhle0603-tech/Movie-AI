"""Bốn tool, mỗi tool một ý định của người dùng, và ba bộ tool theo loại việc.
Schema ở đây là bản ĐẦY ĐỦ, host dùng để kiểm. Bản gửi cho API sinh từ nó bằng strict()."""
import copy, re
from jsonschema import Draft202012Validator

TRANG_THAI = ["mo", "dang-lam", "cho-duyet", "xong"]
def null(**k): mo = k.pop("description"); return {"description": mo, "anyOf": [k, {"type": "null"}]}      # strict đòi mọi trường có mặt, nên trường tùy chọn là trường nhận null
DANG_MA = "^XP-[0-9][0-9]+$"
MA = {"type": "string", "pattern": DANG_MA, "maxLength": 12, "description": "Mã việc: XP, gạch nối, từ hai chữ số. Ví dụ XP-07."}


def tool(ten, mo_ta, /, **tr): return {"name": ten, "description": mo_ta, "input_schema": {"type": "object", "additionalProperties": False, "required": list(tr), "properties": tr}}


TOOL = {t["name"]: t for t in [
    tool("tim_viec", "Tìm hoặc liệt kê việc trong sổ của xưởng phim theo từ khóa, trạng thái, tập phim. Dùng khi người dùng chưa nêu mã, hoặc hỏi có những việc nào, bao nhiêu việc. Trả về mã, tiêu đề, trạng thái, tối đa 10 việc mỗi trang, kèm tong_khop là tổng số việc khớp. con_nua là true thì làm theo lam_tiep để lấy trang sau. Chỉ cần đếm thì đọc tong_khop, không cần lật trang. Người dùng đã nêu mã thì không cần tìm. Không thấy việc nào vẫn là chạy đúng.",
         tu_khoa=null(type="string", minLength=2, maxLength=60, description="Vài chữ trong tiêu đề hoặc mô tả, có dấu hay không đều được. null nếu người dùng không nhắc chủ đề."),
         trang_thai=null(type="string", enum=TRANG_THAI, description="Chỉ lấy việc ở trạng thái này. null là lấy hết."),
         tap=null(type="integer", minimum=1, maximum=99, description="Chỉ lấy việc của tập phim này. null là mọi tập."),
         sau_ma=null(type="string", pattern=DANG_MA, maxLength=12, description="Để lấy trang sau: mã việc cuối của trang trước. Trang đầu thì null.")),
    tool("xem_viec", "Xem đầy đủ một việc khi đã biết mã: trạng thái, mô tả, tập phim, năm ghi chú mới nhất kèm tổng số. Cần nhiều việc thì gọi nhiều lần trong cùng một lượt. Mô tả hay ghi chú dài bị cắt thì làm theo lam_tiep để đọc tiếp. Chưa biết mã thì dùng tim_viec.",
         ma=MA, tu_ky_tu=null(type="integer", minimum=0, maximum=100000, description="Đọc mô tả từ ký tự này. Lần đầu thì null."),
         bo_qua_ghi_chu=null(type="integer", minimum=0, maximum=100000, description="Bỏ qua chừng này ghi chú mới nhất, để đọc ghi chú cũ hơn. Lần đầu thì null.")),
    tool("cap_nhat_viec", "Cập nhật một việc: đổi trạng thái, thêm ghi chú, hoặc cả hai trong một lần. Dùng khi người dùng nêu mã và nói rõ muốn đổi gì. Nhiều việc thì gọi nhiều lần trong cùng một lượt. Chưa rõ việc nào hay đổi thành gì thì hỏi lại, đừng đoán. Không dùng để tạo hay xóa việc.",
         ma=MA, trang_thai=null(type="string", enum=TRANG_THAI, description="Trạng thái mới. null là giữ nguyên."),
         ghi_chu=null(type="string", minLength=1, maxLength=300, description="Ghi chú thêm vào việc, theo đúng lời người dùng. null là không thêm.")),
    tool("tao_viec", "Tạo một việc mới, trạng thái ban đầu là mo. Dùng khi người dùng báo một lỗi hay một việc cần làm chưa có trong sổ. Trả về mã mới. Trùng tiêu đề thì báo lỗi kèm mã đã có.",
         tieu_de={"type": "string", "minLength": 5, "maxLength": 80, "description": "Một câu ngắn nói lỗi gì, ở đâu."},
         mo_ta={"type": "string", "minLength": 1, "maxLength": 2000, "description": "Chi tiết người dùng đã kể. Không thêm điều họ không nói."},
         tap=null(type="integer", minimum=1, maximum=99, description="Tập phim có lỗi. null nếu người dùng không nói.")),
]}
GHI = {"cap_nhat_viec", "tao_viec"}
# Loại việc do nơi gọi chọn (nút người dùng bấm, lệnh họ gõ), không phải do mô hình. Mô hình không thấy tool ngoài bộ này.
BO = {"tra-cuu": ("tim_viec", "xem_viec"), "cap-nhat": ("tim_viec", "xem_viec", "cap_nhat_viec"), "bao-loi": ("tim_viec", "tao_viec")}

CHU = {"minimum": "nhỏ nhất {}", "maximum": "lớn nhất {}", "minLength": "ít nhất {} ký tự", "maxLength": "nhiều nhất {} ký tự"}      # strict từ chối hoặc không ép các khóa này
DUOC = {"type", "description", "enum", "const", "anyOf", "properties", "required", "additionalProperties", "pattern", "items"}


def strict(t):
    """Bản gửi API: thêm strict, chuyển giới hạn mà strict không ép được thành lời trong description. Host vẫn kiểm bằng bản đầy đủ. Khóa lạ thì báo ngay lúc này, đừng đợi API trả 400."""
    def don(n):
        loi = []
        for k in CHU:
            if k in n: loi.append(CHU[k].format(n.pop(k)))
        if la := set(n) - DUOC: raise ValueError(f"strict không nhận: {sorted(la)}")
        if n.get("type") == "object":
            if n.get("additionalProperties") is not False or set(n.get("required", ())) != set(n["properties"]): raise ValueError("object phải có additionalProperties false và liệt kê đủ required")
        for c in [*n.get("properties", {}).values(), *([n["items"]] if "items" in n else [])]: 
            if them := don(c): c["description"] = f"{c.get('description', '')} Giới hạn: {', '.join(them)}.".strip()
        for c in n.get("anyOf", []): loi += don(c)
        return loi
    t = copy.deepcopy(t); don(t["input_schema"]); return {**t, "strict": True}


LOAI = {"type": "sai_kieu", "pattern": "sai_dang", "enum": "gia_tri_la", **dict.fromkeys(CHU, "ngoai_khoang")}


def soat(t, vao):
    """Mỗi trường sai một dòng: trường nào, sai kiểu gì, cần gì. Rỗng là đúng hết."""
    khai, sai = t["input_schema"]["properties"], {}
    if not isinstance(vao, dict): return [{"truong": None, "loai": "sai_kieu", "can": "một object gồm: " + ", ".join(khai)}]
    for e in Draft202012Validator(t["input_schema"]).iter_errors(vao):
        if e.validator == "required": ds = [(k, "thieu", khai[k]["description"]) for k in e.validator_value if k not in vao]
        elif e.validator == "additionalProperties": ds = [(k[:40], "truong_la", "bỏ trường này, chỉ nhận: " + ", ".join(khai)) for k in vao if k not in khai]
        else:
            k = e.path[0]; sau = next((c for c in e.context or [] if c.validator != "type"), None) if e.validator == "anyOf" else e      # anyOf [kiểu, null]: lấy lỗi của nhánh không phải null
            nhanh = khai[k] if "anyOf" not in khai[k] else khai[k]["anyOf"][0]; gt = (f" Một trong: {', '.join(nhanh['enum'])}." if "enum" in nhanh else "") + (" Dạng: XP, gạch nối, từ hai chữ số, ví dụ XP-07." if "pattern" in nhanh else "")
            gh = ", ".join(CHU[x].format(y) for x, y in [*khai[k].items(), *khai[k].get("anyOf", [{}])[0].items()] if x in CHU)
            ds = [(k, LOAI.get(sau.validator, "sai_gia_tri") if sau else "sai_kieu", khai[k]["description"] + gt + (f" Giới hạn: {gh}." if gh else ""))]
        for k, l, c in ds: sai.setdefault(k, {"truong": k, "loai": l, "can": c})
    for k, v in vao.items():      # dấu $ trong Python chấp nhận một dấu xuống dòng ở cuối, nên "XP-07\n" lọt qua pattern
        if k in khai and k not in sai and isinstance(v, str) and any("pattern" in n and not re.fullmatch(n["pattern"], v) for n in [khai[k], *khai[k].get("anyOf", [])]): sai[k] = {"truong": k, "loai": "sai_dang", "can": khai[k]["description"]}
    return list(sai.values())


def nguyen(vao):
    """JSON Schema coi 400.0 là số nguyên, Python thì không."""
    return {k: int(v) if isinstance(v, float) and v.is_integer() else v for k, v in vao.items()}
