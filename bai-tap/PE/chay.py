"""Gọi mô hình qua Claude Code, mỗi câu một phiên, ghi nhật ký từng lần gọi.
  python chay.py <mẫu> <bản> <mức suy nghĩ> <lượt> [--bo tinh-toan]     ví dụ: python chay.py tra-cuu 1.0.0 medium 1
  python chay.py cache                                       đo cache: phần cố định đứng trước so với câu hỏi đứng trước
Mỗi dòng nhật ký có id mẫu, bản, mã băm mẫu, mã băm prompt, mức suy nghĩ, số token và nguyên văn câu trả lời."""
import concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import mau
from kiem import SCHEMA
O = Path(__file__).resolve().parent; MODEL = "claude-haiku-5-5"
sys.stdout.reconfigure(encoding="utf-8")
CLI = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
TAI_LIEU = {k: (O.parent / "P01/dau-vao" / f).read_text(encoding="utf-8").strip() for k, f in (("tap1", "01-chao-khuya.md"), ("tap2", "02-khi-con-ve.md"))}
BO = [json.loads(x) for x in (O / "bo-cau-hoi.jsonl").read_text(encoding="utf-8").splitlines()]
CO_THE = {"tinh-toan"}                 # tuyến cần vết suy luận để người dò lại; tuyến khác ép schema thẳng
CO_BAN = {"type": "object", "additionalProperties": False, "required": ["dap_an", "so"], "properties": {"dap_an": {"type": "string"}, "so": {"type": ["number", "null"]}}}      # bản nền, không có lối thoát


def goi(p, muc, schema):
    """Một lần gọi. Chỉ gọi lại khi lệnh hỏng, không gọi lại vì trả lời sai."""
    loi = ""
    for _ in range(2):
        with tempfile.TemporaryDirectory() as d:
            he = Path(d, "he.md"); he.write_text(p["system"], encoding="utf-8", newline="\n")
            r = subprocess.run([CLI, "-p", "--model", MODEL, "--effort", muc, "--system-prompt-file", str(he), "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json", *(["--json-schema", json.dumps(schema)] if schema else [])],
                               input=p["user"], capture_output=True, text=True, encoding="utf-8", timeout=100, cwd=d)
        try:
            k = json.loads(r.stdout); assert not k.get("is_error"), k.get("result"); u = k["usage"]
            tho = json.dumps(k["structured_output"], ensure_ascii=False) if schema else k["result"]
            return {"tho": tho, "ms": k["duration_api_ms"], "tok_vao": u["input_tokens"], "tok_ghi_cache": u["cache_creation_input_tokens"], "tok_doc_cache": u["cache_read_input_tokens"], "tok_ra": u["output_tokens"], "tok_nghi": u.get("output_tokens_details", {}).get("thinking_tokens")}
        except Exception as e: loi = f"{type(e).__name__}: {e}"[:200]
    return {"loi_goi": loi}


def mot(c, ma, ban, muc, luot):
    bien = {**TAI_LIEU, "cau_hoi": c["cau_hoi"], **({"schema": json.dumps(SCHEMA, ensure_ascii=False)} if ma in CO_THE else {})}
    p = mau.dung(ma, ban, **bien)
    return {"id": c["id"], "luc": time.strftime("%Y-%m-%dT%H:%M:%S"), "mau": p["mau"], "ban": p["ban"], "bam_mau": p["bam_mau"], "bam_prompt": p["bam_prompt"], "model": MODEL, "muc": muc, "luot": luot, **goi(p, muc, None if ma in CO_THE else CO_BAN if ma == "hoi-dap" else SCHEMA)}


def ghi(ten, ds): (O / "nhat-ky").mkdir(exist_ok=True); (O / "nhat-ky" / ten).write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in ds), encoding="utf-8", newline="\n")


def do_cache():
    """Hai cách xếp cùng nội dung, 6 câu hỏi nối tiếp nhau. Dòng đánh dấu riêng để hai cách không dùng nhờ cache của nhau hay của lần chạy trước."""
    ra = []
    for cach in ("co-dinh-truoc", "cau-hoi-truoc"):
        for i, c in enumerate(BO[:6]):
            p = mau.dung("tra-cuu", "1.0.0", **TAI_LIEU, cau_hoi=c["cau_hoi"]); dau = f"<lan_do>{cach} {int(DAU)}</lan_do>\n"
            p = {**p, "system": dau + p["system"]} if cach == "co-dinh-truoc" else {**p, "system": dau + p["user"] + "\n\n" + p["system"], "user": "Trả lời câu hỏi trong thẻ cau_hoi ở trên."}
            k = goi(p, "low", SCHEMA); ra.append({"cach": cach, "thu_tu": i + 1, "id": c["id"], "mau": p["mau"], "ban": p["ban"], "bam_mau": p["bam_mau"], "bam_prompt": mau.bam(p["system"] + mau.NGAT + p["user"]), **k}); print(cach, i + 1, "đọc cache", k.get("tok_doc_cache"), "ghi", k.get("tok_ghi_cache"), flush=True)
    ghi("cache.jsonl", ra)


if __name__ == "__main__":
    assert CLI, "Không thấy Claude Code; đặt biến CLAUDE_BIN"; DAU = time.time()
    if sys.argv[1] == "cache": do_cache(); sys.exit()
    ma, ban, muc, luot = sys.argv[1:5]; bo = [c for c in BO if ma == "hoi-dap" or c["tuyen"] == ma]
    with cf.ThreadPoolExecutor(5) as ex: ra = list(ex.map(lambda c: mot(c, ma, ban, muc, int(luot)), bo))
    ghi(f"{ma}-{ban}-{muc}-{luot}.jsonl", ra); print(ma, ban, muc, luot, "xong,", sum("loi_goi" in x for x in ra), "lần gọi hỏng")
