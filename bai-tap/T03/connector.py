"""T03: connector sổ việc có phân quyền, chạy qua stdio. Lớp chặn thứ hai, nằm ở server.
Token lấy từ biến môi trường SO_VIEC_TOKEN, đối chiếu với sổ khóa SO_VIEC_SO_KHOA. Quyền gắn với token, không gắn với lời của mô hình.
Thứ tự: có quyền không -> tham số đúng schema không -> chạy."""
import json, os, sys, time
from pathlib import Path
from typing import Annotated
from pydantic import Field
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "T02"))
import may_chu as t02      # dùng lại cách kiểm schema và báo lỗi theo trường của T02
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations
import vet
from khoa import quyen_cua

TOKEN = os.environ.pop("SO_VIEC_TOKEN", ""); SO_KHOA = os.environ.get("SO_VIEC_SO_KHOA", ""); NHAT_KY = os.environ.get("SO_VIEC_NHAT_KY", "")      # lấy xong là gỡ khỏi môi trường
if not NHAT_KY and SO_KHOA: NHAT_KY = str(Path(SO_KHOA).with_suffix(".nhat-ky.jsonl"))      # quên đặt thì vẫn có nhật ký, nằm cạnh sổ khóa
if os.environ.get("SO_VIEC_TEP"): t02.TEP = Path(os.environ["SO_VIEC_TEP"])
CAN_QUYEN = {"tim_viec": "doc", "xem_viec": "doc", "doi_trang_thai": "ghi", "xoa_viec": "xoa"}      # tool không có trong bảng này thì không ai gọi được
t02.CAN["tu_khoa"] += "; hoặc bỏ trống"

vet.don_log()


def ghi_so(tool, ket_qua, loi=None, tham_so=None):
    if NHAT_KY:
        with open(NHAT_KY, "a", encoding="utf-8") as f: f.write(json.dumps({"luc": time.strftime("%Y-%m-%d %H:%M:%S"), "lop": "server", "tool": vet.ten_tool(tool), "can_quyen": CAN_QUYEN.get(tool), "token_co": sorted(quyen_cua(SO_KHOA, TOKEN)), "ket_qua": ket_qua, **({"loi": loi} if loi else {}), **({"tham_so": tham_so} if tham_so else {})}, ensure_ascii=False) + "\n")


def loi_sach(chu, vao):
    """Lỗi của T02 chép lại giá trị đã nhận và tên trường lạ. Mô hình đã biết mình gửi gì, nên chỉ trả: trường nào, sai kiểu gì, dài bao nhiêu, cần gì."""
    try: d = json.loads(chu)
    except ValueError: return t02.loi_json([t02.mot_loi(None, "cong_cu_hong", "không phải lỗi tham số")], False, "Gọi lại cũng không được. Báo người dùng.")
    for x in d["loi"]:
        x.pop("da_nhan", None)
        if x["truong"] in vet.TRUONG: x |= {"dai_da_nhan": vet.dai(vao[x["truong"]])} if x["truong"] in vao else {}
        elif x["loai"] == "truong_la": x["truong"] = "(trường không có trong danh sách ở can)"
        else: x["truong"] = None
    return json.dumps(d, ensure_ascii=False)


class Connector(t02.MayChu):
    async def call_tool(s, name, arguments, context=None):
        co = quyen_cua(SO_KHOA, TOKEN)                 # đọc lại mỗi lần gọi: thu hồi hay hết hạn là mất quyền ngay
        can = CAN_QUYEN.get(name)
        if can not in co:
            ghi_so(name, "TỪ CHỐI")
            raise ToolError(t02.loi_json([t02.mot_loi(None, "khong_du_quyen", f"quyền {can}" if can else "tool có trong danh sách", dang_co=sorted(co))], False, "Server từ chối, chưa có gì thay đổi. Quyền gắn với token, tham số hay lời xác nhận đều không đổi được. Báo người dùng, đừng tìm cách khác."))
        try: r = await super().call_tool(name, arguments, context)
        except ToolError as e: chu = loi_sach(str(e), arguments or {}); ghi_so(name, "lỗi", vet.loi(chu)); raise type(e)(chu) from e.__cause__
        ghi_so(name, "chạy", tham_so=vet.tham_so(arguments, da_chay=True)); return r      # để biết việc nào đã bị đổi hay xóa; vet chỉ ghi giá trị thuộc tập đóng


mcp = Connector("so-viec", version="1.0.0", instructions=(
    "Sổ việc của xưởng phim. Chỉ có bốn việc làm được: tìm, xem, đổi trạng thái, xóa. Không tạo việc mới, không sửa nội dung: gặp yêu cầu đó thì nói là không làm được, đừng gọi tool nào. "
    "Người dùng muốn đổi hoặc xóa mà chưa nói việc nào thì hỏi lại ngay, đừng tìm để đoán. "
    "Người dùng đã nêu mã và nói rõ muốn đổi hoặc xóa thì gọi thẳng tool đó, không xem trước: hỏi xác nhận và chặn quyền là phần của host và server."))
sua = lambda **k: ToolAnnotations(readOnlyHint=False, openWorldHint=False, **k)
def luu(ds): t = t02.TEP.with_suffix(".tam"); t.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(t, t02.TEP)


@mcp.tool(annotations=t02.CHI_DOC)
def tim_viec(tu_khoa: Annotated[str | None, Field(min_length=2, max_length=60, description="Vài chữ có trong tiêu đề hoặc mô tả. Có dấu hay không dấu đều được. Người dùng có nhắc chủ đề thì luôn điền, kể cả khi đã lọc theo trạng thái. Chỉ bỏ trống khi không nhắc chủ đề nào.")] = None,
             trang_thai: Annotated[t02.TrangThai | None, Field(description="Chỉ lấy việc ở trạng thái này. Bỏ trống là lấy hết.")] = None,
             gioi_han: Annotated[int, Field(ge=1, le=10, description="Số việc tối đa trả về.")] = 10) -> dict:
    """Tìm việc theo từ khóa, theo trạng thái, hoặc cả hai. Hỏi "việc về áo đang mở" thì gửi cả tu_khoa "áo" lẫn trang_thai "mo", đừng lấy hết rồi tự lọc. Dùng khi người dùng muốn tìm hoặc liệt kê việc mà không nêu mã. Đã biết mã thì dùng xem_viec. Không dùng để đoán xem người dùng muốn đổi hay xóa việc nào. Không có kết quả vẫn là chạy đúng: trả về danh sách rỗng."""
    return t02.tim_viec(tu_khoa or "", trang_thai, gioi_han)


mcp.tool(annotations=t02.CHI_DOC)(t02.xem_viec)


@mcp.tool(annotations=sua(destructiveHint=False, idempotentHint=True))
def doi_trang_thai(ma: t02.Ma, trang_thai: Annotated[t02.TrangThai, Field(description="Trạng thái mới.")]) -> dict:
    """Đổi trạng thái của một việc. Dùng ngay khi người dùng nêu mã việc và trạng thái mới, không cần xem trước. Thiếu một trong hai thì hỏi lại."""
    ds = t02.doc(); v = next((v for v in ds if v["ma"] == ma), None) or t02.xem_viec(ma); cu, v["trang_thai"] = v["trang_thai"], trang_thai; luu(ds); return {"ma": ma, "cu": cu, "moi": trang_thai}


@mcp.tool(annotations=sua(destructiveHint=True))
def xoa_viec(ma: t02.Ma) -> dict:
    """Xóa hẳn một việc khỏi sổ, không lấy lại được. Dùng ngay khi người dùng nêu mã và yêu cầu xóa, không cần xem trước hay hỏi lại: host sẽ hỏi hoặc chặn theo quyền. Chưa nêu mã thì hỏi lại, đừng đoán."""
    t02.xem_viec(ma); luu([v for v in t02.doc() if v["ma"] != ma]); return {"da_xoa": ma}


if __name__ == "__main__": mcp.run()
