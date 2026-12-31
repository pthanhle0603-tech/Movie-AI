"""Người duyệt ĐÓNG THẾ, dùng khi thử tự động: Claude Code hỏi thì trả lời theo biến TRA_LOI (co/khong) và ghi lại câu hỏi.
Khi dùng thật không có tệp này: Claude Code hiện câu hỏi cho người ngồi trước máy."""
import asyncio, json, os
from pathlib import Path
import mcp_types as t
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
KHUON = {"type": "object", "properties": {"tool_name": {"type": "string"}, "input": {"type": "object"}, "tool_use_id": {"type": "string"}}, "required": ["tool_name", "input"]}
async def liet_ke(ctx, p): return t.ListToolsResult(tools=[t.Tool(name="duyet", description="Hỏi người duyệt", inputSchema=KHUON)], ttlMs=0, cacheScope="private")
async def goi(ctx, p):
    co = os.environ["TRA_LOI"] == "co"; a = p.arguments
    with Path(os.environ["SO_HOI"]).open("a", encoding="utf-8") as f: f.write(json.dumps({"hoi": a["tool_name"], "lenh": a["input"], "tra_loi": "đồng ý" if co else "không"}, ensure_ascii=False) + "\n")
    return t.CallToolResult(content=[t.TextContent(type="text", text=json.dumps({"behavior": "allow", "updatedInput": a["input"]} if co else {"behavior": "deny", "message": "Người duyệt không đồng ý."}, ensure_ascii=False))])
async def main():
    s = Server("nguoi", version="1.0.0", on_list_tools=liet_ke, on_call_tool=goi)
    async with stdio_server() as (doc, ghi): await s.run(doc, ghi, s.create_initialization_options())
if __name__ == "__main__": asyncio.run(main())
