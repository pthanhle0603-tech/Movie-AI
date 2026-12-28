"""Client MCP thử máy chủ T02, chạy như nhau qua hai đường nối.
  python khach.py            stdio
  python khach.py --http     Streamable HTTP: tự bật máy chủ, thử thêm Origin lạ, rồi tắt
  python khach.py --hong     server mất tệp dữ liệu, chạy trong cùng tiến trình"""
import asyncio, json, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path
from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import MCPError
sys.stdout.reconfigure(encoding="utf-8")
MAY, URL = str(Path(__file__).with_name("may_chu.py")), "http://127.0.0.1:8765/mcp"; hong = 0

CA_SAI = [("mã sai dạng", "xem_viec", {"ma": "4"}, {"ma": "sai_dang"}), ("dính ký tự xuống dòng", "xem_viec", {"ma": "XP-04\n"}, {"ma": "ngoai_khoang"}), ("thiếu mã", "xem_viec", {}, {"ma": "thieu"}), ("mã là số", "xem_viec", {"ma": 4}, {"ma": "sai_kieu"}),
          ("mã không có", "xem_viec", {"ma": "XP-99"}, {"ma": "khong_ton_tai"}, False), ("trường lạ", "xem_viec", {"ma": "XP-04", "xoa": True}, {"xoa": "truong_la"}), ("trạng thái lạ", "tim_viec", {"tu_khoa": "miệng", "trang_thai": "xoa"}, {"trang_thai": "gia_tri_la"}),
          ("sai ba trường, báo cả ba", "tim_viec", {"tu_khoa": "a", "trang_thai": "xoa", "gioi_han": 99}, {"tu_khoa": "ngoai_khoang", "trang_thai": "gia_tri_la", "gioi_han": "ngoai_khoang"}), ("tool lạ", "xoa_viec", {"ma": "XP-04"}, {"name": "cong_cu_la"})]

def cham(ten, dat, ra=""):
    global hong; hong += not dat; print(f"[{'ĐẠT' if dat else 'HỎNG'}] {ten}" + (f"\n      {ra}" if ra else ""))


async def chay(noi, ten):
    async with Client(noi) as c:
        print(f"Nối qua {ten} | máy chủ {c.server_info.name} {c.server_info.version} | giao thức {c.protocol_version}\n")
        tl, rs, rt, pr = (await c.list_tools()).tools, (await c.list_resources()).resources, (await c.list_resource_templates()).resource_templates, (await c.list_prompts()).prompts
        cham("tools/list", [x.name for x in tl] == ["tim_viec", "xem_viec"], ", ".join(x.name for x in tl)); cham("resources/list", len(rs) == 1 and len(rt) == 1, f"{rs[0].uri}, {rt[0].uri_template}"); cham("prompts/list", len(pr) == 1, pr[0].name)
        async def goi(ten_ca, cc, vao, loi, chu):
            r = await c.call_tool(cc, vao); s = r.content[0].text; cham(f"{ten_ca}: {cc}({json.dumps(vao, ensure_ascii=False)})", bool(r.is_error) == loi and chu in s, ("isError=true  " if r.is_error else "") + " ".join(s.split())[:230])
        await goi("tìm có dấu", "tim_viec", {"tu_khoa": "miệng"}, False, "XP-01"); await goi("tìm không dấu, lọc trạng thái", "tim_viec", {"tu_khoa": "mieng", "trang_thai": "mo"}, False, '"tong":1,"viec":[{"ma":"XP-02"')
        await goi("không có kết quả", "tim_viec", {"tu_khoa": "tàu vũ trụ"}, False, '"tong":0'); await goi("xem một việc", "xem_viec", {"ma": "XP-04"}, False, "Chín ảnh")
        async def sai(ten_ca, cc, vao, mong, lai=True):
            """Lỗi phải nêu đúng tập trường sai, đúng loại, và trường nào cũng nói cần gì."""
            r = await c.call_tool(cc, vao); s = r.content[0].text
            try: d = json.loads(s); dat = bool(r.is_error) and len(d["loi"]) == len(mong) and {x["truong"]: x["loai"] for x in d["loi"]} == mong and all(x["can"] for x in d["loi"]) and d["goi_lai"] is lai and bool(d["lam_tiep"]); s = json.dumps(d["loi"], ensure_ascii=False) + f"  goi_lai={json.dumps(d['goi_lai'])}"
            except ValueError: dat = False
            cham(f"{ten_ca}: {cc}({json.dumps(vao, ensure_ascii=False)})", dat, f"isError={json.dumps(bool(r.is_error))}  {s}")
        for ca in CA_SAI: await sai(*ca)
        r = await c.read_resource("viec://tap/1"); cham("resources/read viec://tap/1", len(json.loads(r.contents[0].text)) == 4, f"{len(json.loads(r.contents[0].text))} việc của tập 1")
        try: await c.read_resource("viec://tap/99"); cham("đọc địa chỉ không có", False)
        except MCPError as e: cham("đọc địa chỉ không có: lỗi giao thức", True, str(e))
        r = await c.get_prompt("bao_cao_tap", {"so_tap": "1"}); cham("prompts/get bao_cao_tap", "tập 1" in r.messages[0].content.text, r.messages[0].content.text[:110] + "...")


def origin(o):
    """Gửi một yêu cầu thô với Origin cho trước, trả mã HTTP."""
    y = urllib.request.Request(URL, b'{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}', {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "Origin": o})
    try: return urllib.request.urlopen(y, timeout=5).status
    except urllib.error.HTTPError as e: return e.code


if "--http" in sys.argv:
    m = subprocess.Popen([sys.executable, MAY, "--http"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try: origin("http://127.0.0.1:8765"); break
            except OSError: time.sleep(.2)
        asyncio.run(chay(URL, "Streamable HTTP")); k = origin("http://trang-la.example"); cham("trang web lạ gọi vào máy chủ trong máy", k == 403, f"HTTP {k}")
    finally: m.terminate()
elif "--hong" in sys.argv:       # server mất tệp dữ liệu: mô hình phải biết đây không phải lỗi tham số, và không thấy đường dẫn
    import may_chu
    async def hu():
        may_chu.TEP = may_chu.TEP.with_name("khong-co.json")
        async with Client(may_chu.mcp) as c: r = await c.call_tool("xem_viec", {"ma": "XP-04"}); s = r.content[0].text; d = json.loads(s); cham("server hỏng", r.is_error and d["loi"][0]["loai"] == "cong_cu_hong" and d["goi_lai"] is False and "khong-co" not in s, s)
    asyncio.run(hu())
else: asyncio.run(chay(StdioServerParameters(command=sys.executable, args=[MAY]), "stdio"))
print("\nKết quả:", "ĐẠT HẾT" if not hong else f"{hong} HỎNG"); sys.exit(bool(hong))
