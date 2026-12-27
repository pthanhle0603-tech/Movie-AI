"""T01: một công cụ tra trạng thái việc của xưởng phim.

Mô hình chỉ ĐỀ XUẤT tên công cụ và tham số. Hàm `xu_ly` là phía host: kiểm tra xong mới chạy.
Vào: khối tool_use {"id", "name", "input"}. Ra: khối tool_result, lỗi thì có "is_error": true và lý do để mô hình tự sửa."""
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


class LoiCongCu(Exception):
    """Lỗi đã lường trước; lời nhắn được gửi nguyên văn cho mô hình."""


def tra(ma_viec, kem_mo_ta=False):
    viec = {v["ma"]: v for v in json.loads(TEP.read_text(encoding="utf-8"))}
    if ma_viec not in viec: raise LoiCongCu(f"Không có việc {ma_viec}. Sổ đang có từ {min(viec)} tới {max(viec)}. Hỏi lại người dùng mã đúng, đừng thử lần lượt.")
    return {k: viec[ma_viec][k] for k in ("ma", "tieu_de", "trang_thai", "uu_tien", *(["mo_ta"] if kem_mo_ta else []))}


def ly_do(e):
    """Đổi lỗi schema thành câu nói rõ: sai ở đâu, đang là gì, cần gì."""
    cho = ".".join(map(str, e.path)) or "tham số"
    if e.validator == "required": return f"Thiếu tham số bắt buộc: {', '.join(k for k in e.validator_value if k not in e.instance)}."
    if e.validator == "additionalProperties": return f"Có tham số lạ: {', '.join(sorted(set(e.instance) - set(e.schema['properties'])))}. Chỉ nhận: {', '.join(e.schema['properties'])}."
    if e.validator in ("pattern", "maxLength"): return f"{cho} = {json.dumps(e.instance, ensure_ascii=False)} sai dạng. Cần XP, gạch nối, đúng hai chữ số, ví dụ XP-07."
    if e.validator == "type": return f"{cho} = {json.dumps(e.instance, ensure_ascii=False)} sai kiểu. Cần kiểu {e.validator_value}."
    return f"{cho}: {e.message}"


def xu_ly(tool_use):
    """Host: 1. công cụ có được phép không  2. tham số có đúng schema không  3. chạy  4. gói kết quả."""
    def goi(noi_dung, loi=False): return {"type": "tool_result", "tool_use_id": tool_use["id"], "content": noi_dung, **({"is_error": True} if loi else {})}
    if tool_use["name"] != TOOL["name"]: return goi(f"Không có công cụ {tool_use['name']}. Chỉ có: {TOOL['name']}.", True)
    sai = sorted(SOAT.iter_errors(tool_use["input"]), key=lambda e: list(map(str, e.path)))
    if sai: return goi("Chưa chạy vì tham số không hợp lệ. " + " ".join(map(ly_do, sai)), True)
    try: return goi(json.dumps(tra(**tool_use["input"]), ensure_ascii=False))
    except LoiCongCu as e: return goi(str(e), True)
    except Exception as e:                           # lỗi ngoài dự tính: không để lộ đường dẫn hay chi tiết máy
        return goi(f"Công cụ đang hỏng ({type(e).__name__}). Đây không phải lỗi tham số, gọi lại cũng không được. Báo người dùng.", True)
