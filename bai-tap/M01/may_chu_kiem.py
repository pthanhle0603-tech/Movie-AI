"""MCP server có một tool: chạy bài kiểm của đúng phiên này, trên đúng worktree này. Phiên không có Bash."""
import asyncio, json, os, sys
import mcp_types as t
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from kiem import kiem
def chay(): kq = [kiem(os.environ["DU_AN"], v, tep) for v, tep in json.loads(os.environ["VAI"]).items()]; return "\n".join(c for _, c in kq)
async def liet_ke(ctx, p): return t.ListToolsResult(tools=[t.Tool(name="kiem", description="Chạy bài kiểm cho phần việc của bạn: chạy thật bài thử hoặc ví dụ vừa viết, trả về chỗ chưa đạt. Dùng sau khi viết và sau mỗi lần sửa.", inputSchema={"type": "object", "additionalProperties": False, "properties": {}}, annotations=t.ToolAnnotations(readOnlyHint=True))], ttlMs=0, cacheScope="private")
async def goi(ctx, p):
    chu, loi = (f"Không có tool {p.name}.", True) if p.name != "kiem" else (await asyncio.to_thread(chay), False)
    return t.CallToolResult(content=[t.TextContent(type="text", text=chu)], isError=loi)
async def main():
    s = Server("kiem", version="1.0.0", on_list_tools=liet_ke, on_call_tool=goi)
    async with stdio_server() as (doc, ghi): await s.run(doc, ghi, s.create_initialization_options())
if __name__ == "__main__": asyncio.run(main())
