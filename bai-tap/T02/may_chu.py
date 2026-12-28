"""T02: máy chủ MCP tìm việc trong sổ việc của xưởng phim. Chỉ đọc.
  python may_chu.py            stdio: client tự bật máy chủ này làm tiến trình con
  python may_chu.py --http     Streamable HTTP ở http://127.0.0.1:8765/mcp"""
import json, sys, unicodedata
from pathlib import Path
from typing import Annotated, Literal, get_args
from jsonschema import Draft202012Validator
from pydantic import Field
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError, UnexpectedToolError
from mcp_types import ToolAnnotations

TEP = Path(__file__).resolve().parents[1] / "du-lieu-viec/viec.json"
CHI_DOC = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
TrangThai = Literal["mo", "dang-lam", "cho-duyet", "xong"]
Ma = Annotated[str, Field(pattern=r"^XP-[0-9]{2}$", max_length=5, description="Mã việc: XP, gạch nối, đúng hai chữ số. Ví dụ XP-07.")]
# Mỗi tham số cần gì, nói cho mô hình khi nó gửi sai
CAN = {"ma": "chuỗi dạng XP, gạch nối, đúng hai chữ số", "tu_khoa": "chuỗi từ 2 tới 60 ký tự", "trang_thai": f"một trong: {', '.join(get_args(TrangThai))}; hoặc bỏ trống", "gioi_han": "số nguyên từ 1 tới 10"}
LOAI = {"pattern": "sai_dang", "maxLength": "ngoai_khoang", "minLength": "ngoai_khoang", "minimum": "ngoai_khoang", "maximum": "ngoai_khoang", "anyOf": "gia_tri_la", "type": "sai_kieu"}


def loi_json(loi, goi_lai, lam_tiep): return json.dumps({"loi": loi, "goi_lai": goi_lai, "lam_tiep": lam_tiep}, ensure_ascii=False)
def mot_loi(truong, loai, can, **them): return {"truong": truong, "loai": loai, **them, "can": can}


class LoiViec(ToolError):
    """Lỗi do dữ liệu, đã viết sẵn thành JSON cho mô hình."""


def soat(schema, vao):
    """Kiểm tham số theo schema đã công bố, chưa chạy gì. Trả về mỗi trường sai một dòng."""
    sai, khai = {}, schema["properties"]
    for e in Draft202012Validator(schema).iter_errors(vao):
        if e.validator == "required": ds = [mot_loi(k, "thieu", CAN[k]) for k in e.validator_value if k not in vao]
        elif e.validator == "additionalProperties": ds = [mot_loi(k[:60], "truong_la", f"bỏ trường này, chỉ nhận: {', '.join(khai)}") for k in vao if k not in khai]
        else: k = str(e.path[0]); ds = [mot_loi(k, LOAI.get(e.validator, "sai_gia_tri"), CAN[k], da_nhan=vao[k][:60] if isinstance(vao[k], str) else vao[k])]
        for d in ds: sai.setdefault(d["truong"], d)
    return list(sai.values())


class MayChu(MCPServer):
    """Mọi lỗi của tool đều là JSON: loi = [{truong, loai, da_nhan, can}], goi_lai, lam_tiep. SDK tự gắn isError=true."""
    async def list_tools(s):
        ds = await super().list_tools()              # công bố luôn là không nhận trường lạ; SDK mặc định lặng lẽ bỏ qua
        return [t.model_copy(update={"input_schema": {**t.input_schema, "additionalProperties": False}}) for t in ds]

    async def call_tool(s, name, arguments, context=None):
        co = {t.name: t.input_schema for t in await s.list_tools()}
        if name not in co: raise ToolError(loi_json([mot_loi("name", "cong_cu_la", ", ".join(co), da_nhan=name[:60])], True, "Tool này không có. Chỉ gọi tool nêu ở can, nếu nó đúng việc đang cần."))
        if sai := soat(co[name], arguments): raise ToolError(loi_json(sai, True, "Chưa chạy. Chỉ sửa các trường nêu trong loi, giữ nguyên trường khác, rồi gọi lại. Không suy ra được giá trị đúng từ lời người dùng thì hỏi lại."))
        try: return await super().call_tool(name, arguments, context)
        except UnexpectedToolError as e: raise UnexpectedToolError(loi_json([mot_loi(None, "cong_cu_hong", "không phải lỗi tham số")], False, "Gọi lại cũng không được. Báo người dùng.")) from e.__cause__      # chi tiết chỉ nằm trong log của server
        except ToolError as e:
            if isinstance(e.__cause__, LoiViec): raise ToolError(str(e.__cause__)) from e.__cause__      # bỏ phần "Error executing tool" SDK chèn vào trước JSON
            raise


mcp = MayChu("so-viec-xuong-phim", version="1.1.0", instructions="Sổ việc của xưởng phim. Tìm bằng tim_viec, rồi xem kỹ bằng xem_viec. Chỉ đọc.")


def doc(): return json.loads(TEP.read_text(encoding="utf-8"))
def bo_dau(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("đ", "d")) if not unicodedata.combining(c))


# ---------- tools: mô hình tự quyết lúc nào gọi ----------
@mcp.tool(annotations=CHI_DOC)
def tim_viec(tu_khoa: Annotated[str, Field(min_length=2, max_length=60, description="Vài chữ có trong tiêu đề hoặc mô tả. Có dấu hay không dấu đều được.")],
             trang_thai: Annotated[TrangThai | None, Field(description="Chỉ lấy việc ở trạng thái này. Bỏ trống là lấy hết.")] = None,
             gioi_han: Annotated[int, Field(ge=1, le=10, description="Số việc tối đa trả về.")] = 5) -> dict:
    """Tìm việc trong sổ theo từ khóa, có thể lọc theo trạng thái. Dùng khi chưa biết mã việc. Đã biết mã thì dùng xem_viec. Không có kết quả vẫn là chạy đúng: trả về danh sách rỗng."""
    chu = bo_dau(tu_khoa).split(); hop = [v for v in doc() if all(c in bo_dau(v["tieu_de"] + " " + v["mo_ta"]) for c in chu) and trang_thai in (None, v["trang_thai"])]
    return {"tong": len(hop), "viec": [{k: v[k] for k in ("ma", "tieu_de", "trang_thai", "uu_tien")} for v in hop[:gioi_han]]}


@mcp.tool(annotations=CHI_DOC)
def xem_viec(ma: Ma) -> dict:
    """Xem đầy đủ một việc khi đã biết mã, gồm cả mô tả và số tập phim liên quan."""
    v = next((v for v in doc() if v["ma"] == ma), None)
    if not v: raise LoiViec(loi_json([mot_loi("ma", "khong_ton_tai", "mã có trong sổ", da_nhan=ma)], False, "Đúng dạng nhưng sổ không có mã này. Dùng tim_viec để tìm mã đúng, hoặc hỏi lại người dùng. Đừng thử lần lượt."))
    return v


# ---------- resources: ứng dụng chọn đưa vào ngữ cảnh, đọc theo địa chỉ ----------
@mcp.resource("viec://so-viec", mime_type="application/json")
def so_viec() -> str:
    """Toàn bộ sổ việc."""
    return json.dumps(doc(), ensure_ascii=False, indent=1)


@mcp.resource("viec://tap/{so}", mime_type="application/json")
def viec_cua_tap(so: str) -> str:
    """Các việc của một tập phim, ví dụ viec://tap/1."""
    ds = [v for v in doc() if str(v["tap"]) == so]
    if not ds: raise ResourceNotFoundError(f"Tập {so} không có việc nào")
    return json.dumps(ds, ensure_ascii=False, indent=1)


# ---------- prompts: người dùng chủ động chọn, như chọn một mẫu câu ----------
@mcp.prompt()
def bao_cao_tap(so_tap: str) -> str:
    """Mẫu yêu cầu viết báo cáo ngắn về một tập phim."""
    return f"Viết báo cáo tối đa năm câu về tập {so_tap}: việc nào đang chờ duyệt, việc nào đang chặn, nên làm gì trước. Lấy số liệu bằng tim_viec và xem_viec, ghi mã việc sau mỗi ý. Không có thông tin thì nói là không có."


if __name__ == "__main__":
    if "--http" in sys.argv: mcp.run("streamable-http", host="127.0.0.1", port=8765)      # chỉ nghe trong máy; SDK tự chặn Origin và Host lạ
    else: mcp.run()
