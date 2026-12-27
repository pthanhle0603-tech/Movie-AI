"""Thử noi_claude.py bằng một client MCP: lỗi của host phải ra tới client thành isError. python thu_mcp.py"""
import asyncio, sys
from pathlib import Path
from mcp import Client, StdioServerParameters
sys.stdout.reconfigure(encoding="utf-8")


async def chinh():
    async with Client(StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("noi_claude.py"))])) as c:
        hong = [x.name for x in (await c.list_tools()).tools] != ["tra_trang_thai_viec"]
        for vao, loi in (({"ma_viec": "XP-07"}, False), ({"ma_viec": "7"}, True), ({}, True), ({"ma_viec": "XP-99"}, True)):
            r = await c.call_tool("tra_trang_thai_viec", vao); hong |= bool(r.is_error) != loi; print("ĐẠT " if bool(r.is_error) == loi else "HỎNG", vao, "| isError =", bool(r.is_error), "|", r.content[0].text)
        return hong

sys.exit(asyncio.run(chinh()))
