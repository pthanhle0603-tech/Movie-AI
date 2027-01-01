"""MCP server cho agent con: chỉ có những tool hợp đồng cho."""
import asyncio, os, sys
import mcp_types as t
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
import giao as G
KHAI = {"chay_bai_thu": ("Chạy toàn bộ bài thử của dự án trên mã hiện tại.", {"type": "object", "additionalProperties": False, "properties": {}}),
        "thu_bang_chung": ("Chạy một đoạn >>> trên mã hiện tại và trên mã lúc nhận việc, nói mỗi bên đúng hay sai. Dùng trước khi nộp bằng chứng loại chay.", {"type": "object", "additionalProperties": False, "required": ["ma"], "properties": {"ma": {"type": "string", "description": "đoạn kiểu doctest: >>> from ma.x import y, rồi >>> y(...), rồi kết quả máy sẽ in"}}})}
CO = [x for x in os.environ["TOOL"].split(",") if x]; PHONG, CU = os.environ["PHONG"], os.environ["CU"]
def lam(ten, ts):
    with G.ghep(PHONG, CU) as moi:
        if ten == "chay_bai_thu": return "\n".join(G.K.kiem_test(moi, "thu/test_api.py")) or "XANH, mọi bài thử đạt."
        return "\n".join(f"{n}: {'ĐÚNG' if not (e := G.dung(ts['ma'], g)) else 'SAI. ' + e[0]}" for n, g in (("Mã hiện tại", moi), ("Mã lúc nhận việc", CU)))
async def liet_ke(ctx, p): return t.ListToolsResult(tools=[t.Tool(name=x, description=KHAI[x][0], inputSchema=KHAI[x][1], annotations=t.ToolAnnotations(readOnlyHint=True)) for x in CO], ttlMs=0, cacheScope="private")
async def goi(ctx, p):
    ts = p.arguments or {}
    if p.name not in CO or p.name == "thu_bang_chung" and not isinstance(ts.get("ma"), str): chu, loi = "Không có tool này, hoặc thiếu trường ma (chuỗi).", True
    else: chu, loi = await asyncio.to_thread(lam, p.name, ts), False
    return t.CallToolResult(content=[t.TextContent(type="text", text=chu)], isError=loi)
async def main():
    s = Server("viec", version="1.0.0", on_list_tools=liet_ke, on_call_tool=goi)
    async with stdio_server() as (doc, ghi): await s.run(doc, ghi, s.create_initialization_options())
if __name__ == "__main__": asyncio.run(main())
