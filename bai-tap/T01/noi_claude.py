"""Đưa công cụ T01 cho Claude Code qua MCP (stdio), để có lần gọi thật của mô hình. Mọi lần gọi đều đi qua cong_cu.xu_ly.
--giau-dang: giấu dạng mã khỏi mô tả và schema gửi cho mô hình, để mô hình gọi sai thật và chỉ còn thông báo lỗi để dựa vào. Host vẫn kiểm bằng schema đủ."""
import asyncio, sys
import mcp_types as t
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from cong_cu import TOOL, xu_ly

MO_TA, SCHEMA = TOOL["description"], TOOL["input_schema"]
if "--giau-dang" in sys.argv:
    MO_TA = MO_TA.replace(" (dạng XP-07)", ""); SCHEMA = {**SCHEMA, "properties": {**SCHEMA["properties"], "ma_viec": {"type": "string", "description": "Mã việc."}}}


async def liet_ke(ctx, p): return t.ListToolsResult(tools=[t.Tool(name=TOOL["name"], description=MO_TA, inputSchema=SCHEMA)], ttlMs=0, cacheScope="private")


async def goi(ctx, p):
    r = xu_ly({"id": "mcp", "name": p.name, "input": p.arguments or {}})
    return t.CallToolResult(content=[t.TextContent(type="text", text=r["content"])], isError=r.get("is_error", False))


async def main():
    s = Server("so-viec-t01", version="1.0.0", on_list_tools=liet_ke, on_call_tool=goi)
    async with stdio_server() as (doc, ghi): await s.run(doc, ghi, s.create_initialization_options())


if __name__ == "__main__": asyncio.run(main())
