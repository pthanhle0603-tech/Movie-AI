"""Một phiên Claude Code mới, chỉ đọc. Worker chỉ thấy bản chép thư mục log được giao, không thấy gì khác của dự án."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parent / "A01"))
from mo_hinh import CLI
from tien_trinh import chay_han_gio
MODEL = "claude-haiku-5-5"; LUOT, GIAY, USD = 20, 240, 0.10      # trần của MỖI phiên


def goi(vai, he, tin, khuon, thu_muc=(), muc="low", goc=None, giay=GIAY, usd=USD, model=None):
    """-> {"nop": kết quả theo khuôn hoặc None, "ly_do", "token", "giay", "tool": [...]}. thu_muc rỗng thì phiên không có tool nào.
    Bài O02 dùng thêm: goc là nơi lấy log, giay và usd là phần ngân sách còn lại, và loi_api là lỗi Claude Code báo."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        phong = Path(t).resolve() / "log"; phong.mkdir()
        for h in thu_muc: shutil.copytree(Path(goc or O / "he-thong") / h, phong / h)
        (Path(t) / "he.md").write_text(he, encoding="utf-8"); tool = "Read,Grep" if thu_muc else ""
        lenh = [CLI, "-p", "--model", model or MODEL, "--effort", muc, "--system-prompt-file", str(Path(t) / "he.md"), "--tools", tool, "--strict-mcp-config", "--setting-sources", "", "--settings", json.dumps({"permissions": {"allow": ["Read(./**)"]}, "disableAllHooks": True}), "--permission-mode", "dontAsk",
                "--disable-slash-commands", "--no-session-persistence", "--max-turns", str(LUOT), "--max-budget-usd", str(usd), "--json-schema", json.dumps(khuon), "--output-format", "stream-json", "--verbose"]
        mt = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") or k == "CLAUDE_CONFIG_DIR"}; dau = time.monotonic(); ly = None
        try: _, ra, _ = chay_han_gio(lenh, giay, tin, cwd=phong, env=mt)
        except subprocess.TimeoutExpired as e: ra, ly = e.output or "", "het_gio"
        ds = []
        for x in ra.splitlines():
            try: ds.append(json.loads(x))
            except ValueError: pass      # dòng cuối bị cắt khi hết giờ
        cuoi = next((x for x in ds if x.get("type") == "result"), {}); u = cuoi.get("modelUsage") or {}
        gon = lambda s: re.sub(r"(?i)((?:[a-z]:/+|/[a-z]/|/)users/+|[a-z]--users-)[^/\" -]+", r"\1<an>", str(s).replace(str(phong), ".").replace("\\", "/").replace(phong.as_posix(), "."))
        cong_cu = [{"ten": b["name"], "vao": {k: gon(v) for k, v in b["input"].items()}} for x in ds if x.get("type") == "assistant" for b in x["message"]["content"] if b["type"] == "tool_use" and b["name"] != "StructuredOutput"]
        return {"nop": None if cuoi.get("is_error") else cuoi.get("structured_output"), "ly_do": ly or cuoi.get("subtype") or "khong_bao_ket_qua", "token": sum(m.get(k) or 0 for m in u.values() for k in ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens")), "giay": round(time.monotonic() - dau, 1), "tool": cong_cu,
                "usd": cuoi.get("total_cost_usd") or 0, "loi_api": {"ma": cuoi.get("api_error_status"), "loai": cuoi.get("api_error"), "chu": gon(cuoi.get("result") or "; ".join(map(str, cuoi.get("errors") or [])))[:200]} if cuoi.get("is_error") else None}
