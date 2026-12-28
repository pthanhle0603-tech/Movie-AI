"""T01: một công cụ tra trạng thái việc của xưởng phim.

Mô hình chỉ ĐỀ XUẤT tên công cụ và tham số. Hàm `xu_ly` là phía host: kiểm tra xong mới chạy.
Vào: khối tool_use {"id", "name", "input"}. Ra: khối tool_result, lỗi thì có "is_error": true.
Nội dung lỗi là JSON: loi = [{truong, loai, da_nhan, can}], goi_lai (có nên gọi lại không), lam_tiep."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator

TEP = Path(__file__).resolve().parents[1] / "du-lieu-viec/viec.json"
TOOL = {
    "name": "tra_trang_thai_viec",
    "description": (
        "Tra trạng thái hiện tại của MỘT việc trong sổ việc của xưởng phim, khi đã biết mã việc (dạng XP-07). "
        "Trả về mã, tiêu đề, trạng thái (mo, dang-lam, cho-duyet, xong) và mức ưu tiên. "
        "Dùng khi người dùng hỏi một việc cụ thể tới đâu rồi. "
        "Không dùng để tìm việc theo từ khóa hay liệt kê nhiều việc, và không sửa được gì trong sổ. "
        "Người dùng không cho mã thì hỏi lại, đừng đoán mã."),
    "input_schema": {
        "type": "object",
        "properties": {
            "ma_viec": {"type": "string", "pattern": "^XP-[0-9]{2}$", "maxLength": 5, "description": "Mã việc: XP, gạch nối, đúng hai chữ số. Ví dụ XP-07."},
            "kem_mo_ta": {"type": "boolean", "description": "true để lấy thêm phần mô tả. Mặc định là false."},
        },
        "required": ["ma_viec"],
        "additionalProperties": False,
    },
}
Draft202012Validator.check_schema(TOOL["input_schema"])
SOAT = Draft202012Validator(TOOL["input_schema"])


DANG_MA = "XP, gạch nối, đúng hai chữ số"
KIEU = {"string": "chuỗi", "boolean": "true hoặc false"}


class LoiCongCu(Exception):
    """Lỗi đã lường trước. Mang theo danh sách trường sai và việc nên làm tiếp, gửi nguyên cho mô hình."""
    def __init__(s, loi, goi_lai, lam_tiep): super().__init__(lam_tiep); s.than = {"loi": loi, "goi_lai": goi_lai, "lam_tiep": lam_tiep}


def mot_loi(truong, loai, can, **them): return {"truong": truong, "loai": loai, **them, "can": can}


def tra(ma_viec, kem_mo_ta=False):
    viec = {v["ma"]: v for v in json.loads(TEP.read_text(encoding="utf-8"))}
    if ma_viec not in viec:
        raise LoiCongCu([mot_loi("ma_viec", "khong_ton_tai", f"mã có trong sổ, từ {min(viec)} tới {max(viec)}", da_nhan=ma_viec)], False, "Đúng dạng nhưng sổ không có mã này. Hỏi lại người dùng, đừng thử lần lượt.")
    return {k: viec[ma_viec][k] for k in ("ma", "tieu_de", "trang_thai", "uu_tien", *(["mo_ta"] if kem_mo_ta else []))}


def truong_sai(e):
    """Đổi một lỗi của jsonschema thành các dòng: trường nào sai, sai loại gì, đã nhận gì, cần gì."""
    khai = e.schema.get("properties", {})
    if e.validator == "required": return [mot_loi(k, "thieu", khai[k]["description"]) for k in e.validator_value if k not in e.instance]
    if e.validator == "additionalProperties": return [mot_loi(k[:60], "truong_la", f"bỏ trường này, chỉ nhận: {', '.join(khai)}") for k in sorted(set(e.instance) - set(khai))]
    if not e.path: return [mot_loi(None, "sai_kieu", "một object chứa các tham số")]
    truong = str(e.path[0]); nhan = e.instance[:60] if isinstance(e.instance, str) else e.instance
    if e.validator == "type": return [mot_loi(truong, "sai_kieu", KIEU.get(e.validator_value, e.validator_value) + (f", dạng {DANG_MA}" if truong == "ma_viec" else ""), da_nhan=nhan)]
    return [mot_loi(truong, "sai_dang", DANG_MA, da_nhan=nhan)]


def xu_ly(tool_use):
    """Host: 1. công cụ có được phép không  2. tham số có đúng schema không  3. chạy  4. gói kết quả."""
    def goi(than, loi=False): return {"type": "tool_result", "tool_use_id": tool_use["id"], "content": json.dumps(than, ensure_ascii=False), **({"is_error": True} if loi else {})}
    if tool_use["name"] != TOOL["name"]: return goi({"loi": [mot_loi("name", "cong_cu_la", TOOL["name"], da_nhan=tool_use["name"][:60])], "goi_lai": True, "lam_tiep": "Công cụ này không có. Chỉ gọi công cụ nêu ở can, nếu nó đúng việc đang cần."}, True)
    sai = {}
    for e in SOAT.iter_errors(tool_use["input"]):
        for d in truong_sai(e): sai.setdefault(d["truong"], d)      # một trường chỉ báo một lần
    if sai: return goi({"loi": sorted(sai.values(), key=lambda d: d["truong"] or ""), "goi_lai": True, "lam_tiep": "Chưa chạy. Chỉ sửa các trường nêu trong loi, giữ nguyên trường khác, rồi gọi lại. Không suy ra được giá trị đúng từ lời người dùng thì hỏi lại."}, True)
    try: return goi(tra(**tool_use["input"]))
    except LoiCongCu as e: return goi(e.than, True)
    except Exception as e:                           # lỗi ngoài dự tính: không để lộ đường dẫn hay chi tiết máy
        return goi({"loi": [mot_loi(None, "cong_cu_hong", "không phải lỗi tham số", ma_loi=type(e).__name__)], "goi_lai": False, "lam_tiep": "Gọi lại cũng không được. Báo người dùng."}, True)
