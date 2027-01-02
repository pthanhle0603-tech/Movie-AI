"""Kiểm rò token mà không cần bộ quét: chạy cùng ca thử với hai token khác nhau, rồi so từng ký tự mọi thứ được ghi ra.
Giống hệt nhau thì bản ghi không phụ thuộc vào token, dù token viết kiểu gì, dài hay ngắn. Khác nhau là có lọt.
  python thu_hai_token.py          bản hiện tại
  python thu_hai_token.py ban-cu   bản trước khi sửa, phải thấy khác"""
import asyncio, contextvars, logging, re, shutil, sys, tempfile
from pathlib import Path
from thu_ro import BAN, CHO, CU, DANG, GOC, MO_HET, QUYEN, Client, Cong, StdioServerParameters, khoa, stdio_client


PHIEN = contextvars.ContextVar("phien", default=None); LOG = {}      # log của thư viện MCP ở host, tách theo từng phiên đang chạy song song
logging.getLogger().handlers = [type("Gom", (logging.Handler,), {"emit": lambda s, r: LOG.setdefault(PHIEN.get(), []).append(s.format(r))})()]


def sach(x, d): return re.sub(r"\d\d:\d\d:\d\d", "GIỜ", x.replace(str(d), "TẠM").replace(str(d).replace("\\", "\\\\"), "TẠM"))


async def ghi(dang, d):
    """Trả về {chỗ gửi: {nơi ghi: nội dung}} cho một token mới."""
    PHIEN.set(str(d)); d.mkdir(parents=True); so, viec, nk, err, tr = d / "khoa.json", d / "viec.json", d / "server.jsonl", d / "stderr.txt", d / "trace.jsonl"; t = khoa.cap(so, ["doc"]); shutil.copy(GOC.parent / "du-lieu-viec/viec.json", viec); ra = {}
    with open(err, "w", encoding="utf-8") as f:
        p = StdioServerParameters(command=sys.executable, args=[str(BAN / "connector.py")], env={"SO_VIEC_TOKEN": t, "SO_VIEC_SO_KHOA": str(so), "SO_VIEC_TEP": str(viec), "SO_VIEC_NHAT_KY": str(nk), "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(GOC.parent / "T02")})
        async with Client(stdio_client(p, errlog=f)) as c:
            g, chat = (Cong(c, q, tr, *([[t]] if CU else [])) for q in (MO_HET, QUYEN)); tep = {"trace host": tr, "nhật ký server": nk, "stderr": err}
            for cho, lam in {**CHO, "sổ việc hỏng, có token trong ruột": None}.items():
                truoc = {k: x.stat().st_size if x.exists() else 0 for k, x in tep.items()}; dau = len(LOG.get(str(d), []))
                if lam is None: viec.write_text("hỏng " + dang(t), encoding="utf-8"); lam = lambda x: ("xem_viec", {"ma": "XP-01"})
                _, nd = await (chat if "host" in cho else g).goi(*lam(dang(t))); await asyncio.sleep(.03)
                ra[cho] = {k: sach(x.read_bytes()[truoc[k]:].decode("utf-8", "replace"), d) if x.exists() else "" for k, x in tep.items()} | {"câu trả về": sach(nd, d), "log thư viện ở host": sach("\n".join(LOG.get(str(d), [])[dau:]), d)}
    return t, ra


async def chinh(tam):
    hong = tong = kt = 0; khac_token = True; muc = list(DANG.items()); ket = []
    for i in range(0, len(muc), 4): ket += await asyncio.gather(*(ghi(f, tam / str(i + j) / x) for j, (_, f) in enumerate(muc[i:i + 4]) for x in "ab"))
    print(f"Bản: {'CŨ (ban-cu/)' if CU else 'HIỆN TẠI'}. {len(muc)} cách viết, {len(CHO) + 1} chỗ gửi, 5 nơi ghi.\n")
    for i, (ten, _) in enumerate(muc):
        (ta, a), (tb, b) = ket[2 * i], ket[2 * i + 1]; khac_token &= ta != tb and len(ta) == len(tb); ds = []
        for cho in a:
            for noi in a[cho]:
                tong += 1; kt += len(a[cho][noi])
                if a[cho][noi] != b[cho][noi]: ds.append(f"{cho} -> {noi}")
        hong += len(ds); print(f"[{'HỎNG' if ds else 'ĐẠT'}] {ten}" + (f": khác nhau ở {len(ds)} chỗ, như {ds[0]}" if ds else ""))
    print(f"\nHai token đúng là khác nhau, cùng độ dài: {'có' if khac_token else 'KHÔNG'}. Đã so {kt} ký tự.\n{tong - hong}/{tong} bản ghi giống hệt nhau"); return hong or not khac_token or not kt


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: ma = asyncio.run(chinh(Path(d)))
    sys.exit(bool(ma))
