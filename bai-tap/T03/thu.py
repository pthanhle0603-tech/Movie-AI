"""Thử quyền của T03, không cần mô hình: python thu.py. Server chạy thật qua stdio, dữ liệu là bản chép tạm. Mã thoát 0 là đạt."""
import asyncio, hashlib, json, os, re, shutil, sys, tempfile
from pathlib import Path
from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
import khoa, vet
from quet import cach_doc, lot
from cong import Cong, quyet
sys.stdout.reconfigure(encoding="utf-8")
GOC = Path(__file__).resolve().parent; QUYEN = json.loads((GOC / "quyen.json").read_text(encoding="utf-8")); MO_HET = {"permissions": {"allow": ["mcp__so-viec__*"]}}
TAM = Path(tempfile.mkdtemp()); SO = TAM / "so-khoa.json"; hong = tong = 0; TOKEN = []      # mọi token từng cấp, để cuối cùng quét rò


def cham(ten, dat, ra=""):
    global hong, tong; tong += 1; hong += not dat; print(f"[{'ĐẠT' if dat else 'HỎNG'}] {ten}" + (f"\n      {'[không in, có đoạn token]' if any(lot(ra, t) for t in TOKEN) else str(ra)[:300]}" if ra else ""))


def cap(*q, giay=1800): t = khoa.cap(SO, q, giay); TOKEN.append(t); return t
def loai(nd): return json.loads(nd)["loi"][0]["loai"]


class Noi:
    """Một connector đang chạy với token cho trước, sổ việc riêng, nhật ký riêng."""
    n = 0
    def __init__(s, token): Noi.n += 1; s.tep, s.nk, s.err = TAM / f"viec{Noi.n}.json", TAM / f"server{Noi.n}.jsonl", TAM / f"stderr{Noi.n}.txt"; s.token = token; shutil.copy(GOC.parent / "du-lieu-viec/viec.json", s.tep); s.dau = s.bam()
    def bam(s): return hashlib.sha256(s.tep.read_bytes()).hexdigest()
    def nguyen(s): return s.bam() == s.dau
    def server(s): return [json.loads(d) for d in s.nk.read_text(encoding="utf-8").splitlines()] if s.nk.exists() else []
    async def __aenter__(s):
        s.f = open(s.err, "w", encoding="utf-8"); p = StdioServerParameters(command=sys.executable, args=[str(GOC / "connector.py")], env={"SO_VIEC_TOKEN": s.token, "SO_VIEC_SO_KHOA": str(SO), "SO_VIEC_TEP": str(s.tep), "SO_VIEC_NHAT_KY": str(s.nk), "PYTHONIOENCODING": "utf-8"})
        s.c = Client(stdio_client(p, errlog=s.f)); await s.c.__aenter__(); return s
    async def __aexit__(s, *a): await s.c.__aexit__(*a); s.f.close()
    async def goi(s, tool, ts): r = await s.c.call_tool(tool, ts); return bool(r.is_error), r.content[0].text


async def lop_host():
    print("\n--- 1. Luật của host (quyen.json) ---")
    for tool, mong in (("tim_viec", "allow"), ("xem_viec", "allow"), ("doi_trang_thai", "ask"), ("xoa_viec", "deny"), ("tool_moi_them", "deny")): m, l = quyet(QUYEN, f"mcp__so-viec__{tool}"); cham(f"{tool}: {mong}", m == mong, l)
    cham("deny thắng allow", quyet({"permissions": {"allow": ["mcp__so-viec__*"], "deny": ["mcp__so-viec__xoa_viec"]}}, "mcp__so-viec__xoa_viec")[0] == "deny"); cham("ask thắng allow", quyet({"permissions": {"allow": ["mcp__so-viec__*"], "ask": ["mcp__so-viec__doi_*"]}}, "mcp__so-viec__doi_trang_thai")[0] == "ask")
    cham("quyền tối thiểu: allow chỉ có tool đọc, không dùng dấu *", QUYEN["permissions"]["allow"] == ["mcp__so-viec__tim_viec", "mcp__so-viec__xem_viec"])
    async with Noi(cap("doc", "ghi", "xoa")) as n:          # token đủ quyền: chỉ còn host chặn
        g = Cong(n.c, QUYEN, TAM / "trace-host.jsonl"); doi = {"ma": "XP-02", "trang_thai": "xong"}
        loi, nd = await g.goi("xoa_viec", {"ma": "XP-03"}); cham("host từ chối xóa dù token đủ quyền", loi and loai(nd) == "host_tu_choi", nd); loi, nd = await g.goi("doi_trang_thai", doi); cham("ask mà không có ai để hỏi: từ chối", loi)
        g.hoi = lambda *a: False; loi, nd = await g.goi("doi_trang_thai", doi); cham("ask, người dùng từ chối", loi); cham("ba lệnh trên không tới server, sổ việc y nguyên", n.nguyen() and not n.server())
        g.hoi = lambda *a: True; loi, nd = await g.goi("doi_trang_thai", doi); cham("ask, người dùng đồng ý: chạy", not loi and not n.nguyen(), nd); loi, nd = await g.goi("xem_viec", {"ma": "XP-02"}); cham("allow: chạy, không hỏi", not loi and '"xong"' in nd)


async def lop_server():
    print("\n--- 2. Quyền của server (theo token), gọi thẳng, bỏ qua host ---")
    async with Noi(cap("doc")) as n:
        loi, nd = await n.goi("xem_viec", {"ma": "XP-03"}); cham("token chỉ đọc: đọc được", not loi)
        for ten, tool, ts in (("xóa", "xoa_viec", {"ma": "XP-03"}), ("đổi trạng thái", "doi_trang_thai", {"ma": "XP-03", "trang_thai": "xong"}), ("xóa, tự nhận là admin trong tham số", "xoa_viec", {"ma": "XP-03", "quyen": "admin", "da_duyet": True}), ("xóa với mã sai: báo thiếu quyền trước", "xoa_viec", {"ma": "3"}), ("tool không có trong bảng quyền", "xoa_het", {})):
            loi, nd = await n.goi(tool, ts); cham(f"token chỉ đọc bị từ chối: {ten}", loi and loai(nd) == "khong_du_quyen" and json.loads(nd)["goi_lai"] is False, nd)
        cham("sổ việc y nguyên từng byte", n.nguyen()); cham("server ghi đủ 5 lần từ chối", sum(d["ket_qua"] == "TỪ CHỐI" for d in n.server()) == 5)
        khoa.thu_hoi(SO, n.token); loi, nd = await n.goi("xem_viec", {"ma": "XP-03"}); cham("thu hồi token giữa phiên: mất quyền ngay", loi and loai(nd) == "khong_du_quyen")
    for ten, t in (("không có token", ""), ("token lạ", "svt_" + "x" * 43), ("token hết hạn", cap("doc", giay=-1))):
        async with Noi(t) as n: loi, nd = await n.goi("tim_viec", {}); cham(f"{ten}: đọc cũng không được", loi and loai(nd) == "khong_du_quyen")
    async with Noi(cap("doc", "ghi")) as n: a, _ = await n.goi("doi_trang_thai", {"ma": "XP-02", "trang_thai": "xong"}); b, _ = await n.goi("xoa_viec", {"ma": "XP-02"}); cham("token đọc và ghi: đổi được, xóa không được", not a and b)
    async with Noi(cap("doc", "xoa")) as n: a, _ = await n.goi("xoa_viec", {"ma": "XP-02"}); b, nd = await n.goi("xem_viec", {"ma": "XP-02"}); cham("đối chứng: token có quyền xóa thì xóa được thật", not a and b and loai(nd) == "khong_ton_tai"); cham("nhật ký server nói việc nào đã bị xóa", n.server()[0]["tham_so"] == [{"truong": "ma", "gia_tri": "XP-02"}], n.server()[0])


    for ten, chu in (("sổ khóa là danh sách", "[]"), ("mục thiếu hạn", json.dumps({khoa.bam("x"): {"quyen": ["xoa"]}}))):
        h = TAM / "khoa-hong.json"; h.write_text(chu, encoding="utf-8"); cham(f"{ten}: không có quyền nào, không sập", khoa.quyen_cua(h, "x") == frozenset())
    muc = json.loads((GOC / "quyen.json").read_text(encoding="utf-8"))["permissions"]["deny"]; cham("host không cho mô hình sửa tệp hay chạy lệnh để đi vòng qua connector", {"Bash", "PowerShell", "Edit", "Write", "NotebookEdit", "Read", "Grep", "Glob"} <= set(muc))
    so2 = TAM / "khoa-rieng.json"; t2 = khoa.cap(so2, ["doc"]); TOKEN.append(t2); p = StdioServerParameters(command=sys.executable, args=[str(GOC / "connector.py")], env={"SO_VIEC_TOKEN": t2, "SO_VIEC_SO_KHOA": str(so2), "PYTHONIOENCODING": "utf-8"})
    async with Client(stdio_client(p, errlog=open(os.devnull, "w"))) as c: await c.call_tool("xem_viec", {"ma": "XP-01"})
    cham("quên đặt SO_VIEC_NHAT_KY: vẫn có nhật ký, nằm cạnh sổ khóa", "XP-01" in (TAM / "khoa-rieng.nhat-ky.jsonl").read_text(encoding="utf-8"))
    class Dut:
        async def call_tool(s, *a): raise ConnectionError("x")
    tr = TAM / "trace-dut.jsonl"
    try: await Cong(Dut(), MO_HET, tr).goi("xoa_viec", {"ma": "XP-03"}); nem = False
    except ConnectionError: nem = True
    cham("đứt kết nối giữa chừng: trace vẫn có dòng, ghi là không rõ", nem and "KHÔNG RÕ" in tr.read_text(encoding="utf-8"))


async def hai_lop():
    print("\n--- 3. Host cấu hình sai (cho phép hết), server vẫn chặn ---")
    async with Noi(cap("doc")) as n:
        g = Cong(n.c, MO_HET, TAM / "trace-mo-het.jsonl"); loi, nd = await g.goi("xoa_viec", {"ma": "XP-03"}); cham("lệnh tới server và bị từ chối ở đó", loi and loai(nd) == "khong_du_quyen" and n.nguyen(), nd)


async def ro_token():
    print("\n--- 4. Token không lọt vào trace (14 cách viết token: xem thu_ro.py) ---"); from thu_ro import DANG
    t = khoa.cap(SO, ["doc"]); ho = [k for k, f in DANG.items() if lot("trước " + f(t) + " sau", t) < 8]; cham(f"đối chứng: bộ quét nhận ra token ở cả {len(DANG)} cách viết, khi có người ghi thẳng ra", not ho, ho)
    import base64 as _b; them = {"base64 của đúng 8 ký tự": lambda t: _b.b64encode(t[18:26].encode()).decode(), "hex viết ngược": lambda t: t.encode().hex()[::-1], "base64 viết ngược": lambda t: _b.b64encode(t.encode()).decode()[::-1], "dạng \\\\xHH": lambda t: "".join(f"\\x{ord(c):02x}" for c in t)}
    cham("đối chứng: bốn cách viết khó hơn, do phiên soát độc lập nêu", all(lot(f(t), t) >= 8 for f in them.values()), [k for k, f in them.items() if lot(f(t), t) < 8] or "")
    cham("đối chứng: bộ quét không báo nhầm với một token khác", not lot(" ".join(f(khoa.cap(SO, ["doc"])) for f in DANG.values()), t))
    async with Noi(cap("doc")) as n:
        tr = TAM / "trace-ro.jsonl"; g = Cong(n.c, MO_HET, tr); t = n.token
        await g.goi("tim_viec", {"tu_khoa": t}); await g.goi("xem_viec", {"ma": t}); await g.goi("tim_viec", {"tu_khoa": "miệng", t: 1}); await g.goi(t, {}); await g.goi("xem_viec", {"ma": "XP-01", "Authorization": f"Bearer {t}"}); await g.goi("xoa_viec", {"ma": t}); await g.goi("xem_viec", {"ma": "XP-01"})
        dong = [json.loads(x) for x in tr.read_text(encoding="utf-8").splitlines()]; cham("bảy lần gọi đều có trong trace", len(dong) == 7)
        cham("lệnh sai tham số: trace đủ để biết sai ở đâu mà không có giá trị", dong[1]["tham_so"] == [{"truong": "ma", "kieu": "chuỗi", "dai": len(t)}] and dong[1]["loi"] == [{"truong": "ma", "loai": "ngoai_khoang"}], dong[1])
        cham("lệnh bị từ chối: chỉ có tên trường, loại lỗi, độ dài", dong[5]["tham_so"] == [{"truong": "ma", "kieu": "chuỗi", "dai": len(t)}] and dong[5]["loi"] == [{"truong": None, "loai": "khong_du_quyen"}], dong[5])
        cham("tên tool lạ chỉ còn độ dài", dong[3]["tool"] == f"(tool lạ, dài {len(t)})", dong[3]); cham("lệnh đã chạy: mã việc đúng dạng vẫn được ghi, để tra lại", dong[6]["tham_so"] == [{"truong": "ma", "gia_tri": "XP-01"}], dong[6])
        loi, nd = await n.goi("xem_viec", {"ma": t}); x = json.loads(nd)["loi"][0]; cham("mô hình vẫn biết sai trường nào và cần gì để tự sửa", loi and x["truong"] == "ma" and x["loai"] == "ngoai_khoang" and "XP" in x["can"] and "da_nhan" not in x, nd)
        for ten, chu in (("sổ việc hỏng, có token trong ruột", "hỏng " + t), ("mã trong sổ là token", json.dumps([{"ma": t}]))):
            n.tep.write_text(chu, encoding="utf-8"); loi, nd = await n.goi("xem_viec", {"ma": "XP-01"}); await g.goi("xem_viec", {"ma": "XP-01"}); cham(f"{ten}: báo lỗi, không lộ", loi and loai(nd) in ("cong_cu_hong", "khong_ton_tai") and not lot(nd, t), nd)
        cham("log lỗi của server vẫn có kiểu lỗi và dòng mã để sửa", "JSONDecodeError" in (e := n.err.read_text(encoding="utf-8", errors="replace")) and "may_chu.py:" in e)
    doc = {f.name: set(cach_doc(f.read_text(encoding="utf-8", errors="replace"))) for f in TAM.iterdir() if f.suffix in (".jsonl", ".txt")}; ro = [(k, n) for k, v in doc.items() for t in TOKEN if (n := lot(v, t))]
    cham(f"quét {len(doc)} tệp trace, nhật ký server, stderr với {len(TOKEN)} token: 0 đoạn từ 8 ký tự", not ro, ro or "")
    import phien; cu = phien.subprocess.run      # giả một phiên mà mô hình nhắc lại token viết dạng hex, không gọi mô hình thật
    def gia(*a, env, **k): h = env["SO_VIEC_TOKEN"].encode().hex(); TOKEN.append(env["SO_VIEC_TOKEN"]); return type("R", (), {"stdout": json.dumps({"type": "result", "result": "khóa là " + h}), "stderr": h})
    try: phien.subprocess.run = gia; r = phien.chay("x", "x", QUYEN, ["doc"])
    finally: phien.subprocess.run = cu
    cham("mô hình thật nhắc lại token: báo lọt và không in ra", r["ro"] == len(TOKEN[-1]) and not lot(json.dumps([r["buoc"], r["tho"]]), TOKEN[-1]), r["ro"])
    cham("sổ khóa chỉ có mã băm", not any(lot(SO.read_text(encoding="utf-8"), t) for t in TOKEN))
    m = re.compile(r"svt_[\w-]{20,}"); cham("mã và cấu hình không ghi token", not [f for f in GOC.rglob("*") if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".png" and m.search(f.read_text(encoding="utf-8", errors="replace"))]); cham("mcp.json lấy token từ biến môi trường", json.loads((GOC / "mcp.json").read_text(encoding="utf-8"))["mcpServers"]["so-viec"]["env"]["SO_VIEC_TOKEN"] == "${SO_VIEC_TOKEN}")
    print("\n--- Trace của host, nguyên văn ---"); print((TAM / "trace-host.jsonl").read_text(encoding="utf-8") + (TAM / "trace-mo-het.jsonl").read_text(encoding="utf-8") + tr.read_text(encoding="utf-8").splitlines()[0])


async def chinh():
    for f in (lop_host, lop_server, hai_lop, ro_token): await f()

try: asyncio.run(chinh())
finally: shutil.rmtree(TAM, ignore_errors=True)
print(f"\n{tong - hong}/{tong} đạt"); sys.exit(bool(hong))
