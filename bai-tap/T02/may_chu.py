"""T02: máy chủ MCP tìm việc trong sổ việc của xưởng phim. Chỉ đọc.
  python may_chu.py            stdio: client tự bật máy chủ này làm tiến trình con
  python may_chu.py --http     Streamable HTTP ở http://127.0.0.1:8765/mcp"""
import json, sys, unicodedata
from pathlib import Path
from typing import Annotated, Literal
from pydantic import Field
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp_types import ToolAnnotations

TEP = Path(__file__).resolve().parents[1] / "du-lieu-viec/viec.json"
CHI_DOC = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
TrangThai = Literal["mo", "dang-lam", "cho-duyet", "xong"]
Ma = Annotated[str, Field(pattern=r"^XP-[0-9]{2}$", description="Mã việc: XP, gạch nối, đúng hai chữ số. Ví dụ XP-07.")]
mcp = MCPServer("so-viec-xuong-phim", version="1.0.0", instructions="Sổ việc của xưởng phim. Tìm bằng tim_viec, rồi xem kỹ bằng xem_viec. Chỉ đọc.")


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
    if not v: raise ToolError(f"Không có việc {ma}. Dùng tim_viec để tìm mã đúng.")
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
