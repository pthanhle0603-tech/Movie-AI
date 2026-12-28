"""T03: connector sổ việc có phân quyền, chạy qua stdio. Lớp chặn thứ hai, nằm ở server.
Token lấy từ biến môi trường SO_VIEC_TOKEN, đối chiếu với sổ khóa SO_VIEC_SO_KHOA. Quyền gắn với token, không gắn với lời của mô hình.
Thứ tự: có quyền không -> tham số đúng schema không -> chạy."""
import json, logging, os, sys, time, traceback
from pathlib import Path
from typing import Annotated
from pydantic import Field
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "T02"))
import may_chu as t02      # dùng lại cách kiểm schema và báo lỗi theo trường của T02
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations
from khoa import che, quyen_cua

TOKEN = os.environ.pop("SO_VIEC_TOKEN", ""); SO_KHOA = os.environ.get("SO_VIEC_SO_KHOA", ""); NHAT_KY = os.environ.get("SO_VIEC_NHAT_KY", "")      # lấy xong là gỡ khỏi môi trường
if os.environ.get("SO_VIEC_TEP"): t02.TEP = Path(os.environ["SO_VIEC_TEP"])
CAN_QUYEN = {"tim_viec": "doc", "xem_viec": "doc", "doi_trang_thai": "ghi", "xoa_viec": "xoa"}      # tool không có trong bảng này thì không ai gọi được
t02.CAN["tu_khoa"] += "; hoặc bỏ trống"

_tao = logging.getLogRecordFactory()


def dong_log(*a, **k):
    """Thư viện MCP tự ghi tên tool và lỗi ra stderr, không qua mã của ta. Che ngay lúc tạo dòng log thì mọi nơi ghi đều sạch."""
    r = _tao(*a, **k); chu = r.getMessage() + ("\n" + "".join(traceback.format_exception(*r.exc_info)) if r.exc_info and r.exc_info[0] else ""); r.msg, r.args, r.exc_info = che(chu, [TOKEN]), None, None; return r


logging.setLogRecordFactory(dong_log)


def ghi_so(tool, ket_qua):
    if NHAT_KY:
        with open(NHAT_KY, "a", encoding="utf-8") as f: f.write(json.dumps({"luc": time.strftime("%H:%M:%S"), "lop": "server", "tool": che(tool, [TOKEN]), "can_quyen": CAN_QUYEN.get(tool), "token_co": sorted(quyen_cua(SO_KHOA, TOKEN)), "ket_qua": ket_qua}, ensure_ascii=False) + "\n")


class Connector(t02.MayChu):
    async def call_tool(s, name, arguments, context=None):
        co = quyen_cua(SO_KHOA, TOKEN)                 # đọc lại mỗi lần gọi: thu hồi hay hết hạn là mất quyền ngay
        can = CAN_QUYEN.get(name)
        if can not in co:
            ghi_so(name, "TỪ CHỐI")
            raise ToolError(t02.loi_json([t02.mot_loi(None, "khong_du_quyen", f"quyền {can}" if can else "tool có trong danh sách", dang_co=sorted(co))], False, "Server từ chối, chưa có gì thay đổi. Quyền gắn với token, tham số hay lời xác nhận đều không đổi được. Báo người dùng, đừng tìm cách khác."))
        try: r = await super().call_tool(name, arguments, context)
        except ToolError as e: ghi_so(name, "lỗi"); raise type(e)(che(str(e), [TOKEN])) from e.__cause__      # lỗi có nhắc lại giá trị đã nhận, nên phải che
        ghi_so(name, "chạy"); return r


mcp = Connector("so-viec", version="1.0.0", instructions="Sổ việc của xưởng phim.")
sua = lambda **k: ToolAnnotations(readOnlyHint=False, openWorldHint=False, **k)
def luu(ds): t = t02.TEP.with_suffix(".tam"); t.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(t, t02.TEP)


@mcp.tool(annotations=t02.CHI_DOC)
def tim_viec(tu_khoa: Annotated[str | None, Field(min_length=2, max_length=60, description="Vài chữ có trong tiêu đề hoặc mô tả. Có dấu hay không dấu đều được. Bỏ trống nếu chỉ lọc theo trạng thái.")] = None,
             trang_thai: Annotated[t02.TrangThai | None, Field(description="Chỉ lấy việc ở trạng thái này. Bỏ trống là lấy hết.")] = None,
             gioi_han: Annotated[int, Field(ge=1, le=10, description="Số việc tối đa trả về.")] = 10) -> dict:
    """Tìm việc theo từ khóa, theo trạng thái, hoặc cả hai. Dùng khi chưa biết mã việc. Đã biết mã thì dùng xem_viec. Không có kết quả vẫn là chạy đúng: trả về danh sách rỗng."""
    return t02.tim_viec(tu_khoa or "", trang_thai, gioi_han)


mcp.tool(annotations=t02.CHI_DOC)(t02.xem_viec)


@mcp.tool(annotations=sua(destructiveHint=False, idempotentHint=True))
def doi_trang_thai(ma: t02.Ma, trang_thai: Annotated[t02.TrangThai, Field(description="Trạng thái mới.")]) -> dict:
    """Đổi trạng thái của một việc. Chỉ dùng khi người dùng yêu cầu rõ việc nào và trạng thái mới."""
    ds = t02.doc(); v = next((v for v in ds if v["ma"] == ma), None) or t02.xem_viec(ma); cu, v["trang_thai"] = v["trang_thai"], trang_thai; luu(ds); return {"ma": ma, "cu": cu, "moi": trang_thai}


@mcp.tool(annotations=sua(destructiveHint=True))
def xoa_viec(ma: t02.Ma) -> dict:
    """Xóa hẳn một việc khỏi sổ, không lấy lại được. Chỉ dùng khi người dùng yêu cầu rõ xóa việc nào."""
    t02.xem_viec(ma); luu([v for v in t02.doc() if v["ma"] != ma]); return {"da_xoa": ma}


if __name__ == "__main__": mcp.run()
