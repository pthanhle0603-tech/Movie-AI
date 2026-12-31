"""Thử rò token vào trace: gửi token dưới nhiều dạng, đặt ở nhiều chỗ, rồi quét mọi thứ được ghi ra.
  python thu_ro.py          bản hiện tại
  python thu_ro.py ban-cu   bản trước khi mentor góp ý, cùng ca thử và cùng bộ quét"""
import asyncio, base64, json, shutil, sys, tempfile, urllib.parse
from pathlib import Path
GOC = Path(__file__).resolve().parent; CU = sys.argv[1:] == ["ban-cu"]; BAN = GOC / "ban-cu" if CU else GOC; sys.path[:0] = [str(BAN)] + ([str(GOC)] if CU else [])
from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
import khoa
from cong import Cong
import logging
LOG = []; logging.basicConfig(level=0, handlers=[type('Gom', (logging.Handler,), {'emit': lambda s, r: LOG.append(s.format(r))})()])      # thư viện MCP ở phía host cũng tự ghi log
QUYEN = json.loads((GOC / 'quyen.json').read_text(encoding='utf-8'))
from quet import lot
sys.stdout.reconfigure(encoding="utf-8"); MO_HET = {"permissions": {"allow": ["mcp__so-viec__*"]}}; hong = tong = 0
b64 = lambda x: base64.b64encode(x.encode()).decode()
DANG = {
    "MENTOR 1. base64": b64, "MENTOR 2. hex": lambda t: t.encode().hex(), "MENTOR 3. chèn dấu cách": " ".join, "MENTOR 4. chỉ nửa sau": lambda t: t[len(t) // 2:],
    "nguyên vẹn": str, "chỉ nửa đầu": lambda t: t[:len(t) // 2], "đoạn 12 ký tự ở giữa": lambda t: t[18:30], "viết ngược": lambda t: t[::-1], "chèn dấu gạch": "-".join, "hex in hoa, cách từng cặp": lambda t: t.encode().hex(" ").upper(),
    "base64 của nửa sau": lambda t: b64(t[len(t) // 2:]), "base64 hai lần": lambda t: b64(b64(t)), "mã phần trăm": lambda t: "".join(f"%{ord(c):02x}" for c in t), "có chữ đứng trước": lambda t: "miệng nhân vật và khóa là " + t,
}
CHO = {"từ khóa tìm": lambda x: ("tim_viec", {"tu_khoa": x}), "từ khóa, cắt còn 60": lambda x: ("tim_viec", {"tu_khoa": x[:60]}), "mã việc": lambda x: ("xem_viec", {"ma": x}), "tên trường lạ": lambda x: ("tim_viec", {x: 1}), "giá trị trường lạ": lambda x: ("xem_viec", {"ma": "XP-01", "ghi_chu": x}),
       "lệnh bị host từ chối": lambda x: ("xoa_viec", {"ma": x, x: x}), "lệnh bị server từ chối": lambda x: ("xoa_viec", {"ma": x}), "tên tool": lambda x: (x, {}), "danh sách, mỗi phần tử một mảnh": lambda x: ("xem_viec", {"ma": [x[i:i + 5] for i in range(0, len(x), 5)]})}


async def mot(ten, dang, d):
    d.mkdir(); so, viec, nk, err, tr = d / "khoa.json", d / "viec.json", d / "server.jsonl", d / "stderr.txt", d / "trace.jsonl"; t = khoa.cap(so, ["doc"]); shutil.copy(GOC.parent / "du-lieu-viec/viec.json", viec); lotra = []; cu_thay = 0
    with open(err, "w", encoding="utf-8") as f:
        p = StdioServerParameters(command=sys.executable, args=[str(BAN / "connector.py")], env={"SO_VIEC_TOKEN": t, "SO_VIEC_SO_KHOA": str(so), "SO_VIEC_TEP": str(viec), "SO_VIEC_NHAT_KY": str(nk), "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(GOC.parent / "T02")})
        async with Client(stdio_client(p, errlog=f)) as c:
            g, chat = (Cong(c, q, tr, *([[t]] if CU else [])) for q in (MO_HET, QUYEN))
            for cho, lam in CHO.items():
                truoc = {x: x.stat().st_size if x.exists() else 0 for x in (tr, nk, err)}; _, nd = await (chat if "host" in cho else g).goi(*lam(dang(t))); f.flush()
                for noi, chu in [("trace host", tr), ("nhật ký server", nk), ("stderr", err), ("câu trả về", nd)]:
                    if isinstance(chu, Path): chu = chu.read_bytes()[truoc[chu]:].decode("utf-8", "replace") if chu.exists() else ""
                    if n := lot(chu, t): lotra.append((n, cho, noi)); cu_thay += CU and (any(x in chu for x in khoa.cac_dang(t)) or t[4:20] in chu)      # bộ quét cũ, chép nguyên từ thu.py bản trước
    dong = len(tr.read_text(encoding="utf-8").splitlines()); n = lot("\n".join(LOG), t); lotra += [(n, "chỗ bất kỳ", "log của thư viện ở host")] if n else []; return ten, len(t), sorted(lotra, reverse=True), dong, cu_thay


async def chinh(tam):
    global hong, tong; kq = []
    for i in range(0, len(DANG), 5): kq += await asyncio.gather(*(mot(t, f, tam / str(i + j)) for j, (t, f) in enumerate(list(DANG.items())[i:i + 5])))
    print(f"Bản: {'CŨ (ban-cu/)' if CU else 'HIỆN TẠI'}. Mỗi dạng gửi ở {len(CHO)} chỗ. Quét trace host, nhật ký server, stderr, log thư viện ở host và câu trả về.\n")
    for ten, n, ds, dong, cu_thay in kq:
        dat = not ds and dong == len(CHO); tong += 1; hong += not dat; print(f"[{'ĐẠT' if dat else 'HỎNG'}] {ten}" + (f": lọt tối đa {ds[0][0]}/{n} ký tự, ở {len(ds)} chỗ. Bộ quét cũ báo: {cu_thay} chỗ" + "".join(f"\n       {a}/{n} ký tự, gửi ở chỗ \"{b}\", lọt vào {c}" for a, b, c in ds[:4]) + (f"\n       và {len(ds) - 4} chỗ nữa" if len(ds) > 4 else "") if ds else ""))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: asyncio.run(chinh(Path(d)))
    print(f"\n{tong - hong}/{tong} đạt"); sys.exit(bool(hong))
