"""MCP server có đúng một tool: chạy CI của dự án. Thay cho Bash, vì cả việc này chỉ cần chạy một lệnh cố định.
Mã mô hình viết được soát trước khi chạy, dùng lại bộ soát của A01."""
import asyncio, os, sys
from pathlib import Path
import mcp_types as t
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "A01"))
from xuong_ci import XuongCI, soat_ma
MO_TA = "Chạy toàn bộ bài thử của dự án, trả về log. Dùng để biết lỗi gì và để kiểm sau khi sửa."


def chay_ci(goc):
    x = XuongCI(goc)
    for tep in sorted(p.relative_to(x.goc).as_posix() for p in x.goc.glob("ma/**/*.py")):
        if e := soat_ma((x.goc / tep).read_text(encoding="utf-8"), x.duoc_import): return f"CI KHÔNG CHẠY: {tep}: {e}", True
    return x.ci(20)[1], False


async def liet_ke(ctx, p): return t.ListToolsResult(tools=[t.Tool(name="chay_ci", description=MO_TA, inputSchema={"type": "object", "additionalProperties": False, "properties": {}}, annotations=t.ToolAnnotations(readOnlyHint=True))], ttlMs=0, cacheScope="private")
async def goi(ctx, p):
    chu, loi = (f"Không có tool {p.name}.", True) if p.name != "chay_ci" else await asyncio.to_thread(chay_ci, os.environ["CI_DU_AN"])
    return t.CallToolResult(content=[t.TextContent(type="text", text=chu)], isError=loi)
async def main():
    s = Server("ci", version="1.0.0", on_list_tools=liet_ke, on_call_tool=goi)
    async with stdio_server() as (doc, ghi): await s.run(doc, ghi, s.create_initialization_options())
if __name__ == "__main__": asyncio.run(main())
