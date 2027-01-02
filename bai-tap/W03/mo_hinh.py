"""Gọi một phiên Claude Code không có tool nào, rồi kiểm nó chạy đúng model đã ghim."""
import json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O.parent / "A01"))
from mo_hinh_cli import CLI
from tien_trinh import chay_han_gio


def ban_cli():
    """Số phiên bản Claude Code trên máy. Nó tự cập nhật nên phải ghi lại theo từng lần chạy."""
    try: return (re.match(r"[\d.]+", subprocess.run([CLI, "--version"], capture_output=True, text=True, timeout=20).stdout) or ["?"])[0]
    except (OSError, TypeError, subprocess.SubprocessError): return "?"


def goi(he, tin, khuon, model, muc, giay, usd):
    """-> {"nop", "loi", "model": [...], "token", "usd", "giay"}. Không ném lỗi: mọi trục trặc nằm ở "loi" để bên gọi chuyển sang bản thô."""
    dau = time.monotonic(); kq = {"nop": None, "loi": "", "model": [], "token": 0, "usd": 0, "giay": 0}
    if not CLI: return kq | {"loi": "máy này không có Claude Code"}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        (Path(t) / "he.md").write_text(he, encoding="utf-8")
        lenh = [CLI, "-p", "--model", model, "--effort", muc, "--system-prompt-file", str(Path(t) / "he.md"), "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--max-turns", "6", "--max-budget-usd", str(usd), "--json-schema", json.dumps(khuon), "--output-format", "json"]
        moi = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") or k == "CLAUDE_CONFIG_DIR"}
        try: _, ra, _ = chay_han_gio(lenh, giay, tin, cwd=t, env=moi)
        except subprocess.TimeoutExpired: return kq | {"loi": f"quá {giay} giây", "giay": round(time.monotonic() - dau, 1)}
        except OSError as e: return kq | {"loi": f"không mở được Claude Code: {type(e).__name__}"}
    kq["giay"] = round(time.monotonic() - dau, 1)
    try: k = json.loads(ra)
    except ValueError: return kq | {"loi": "Claude Code không trả báo cáo đọc được"}
    dung = k.get("modelUsage") or {}
    kq |= {"model": sorted(dung), "usd": k.get("total_cost_usd") or 0, "token": sum(m.get(x) or 0 for m in dung.values() for x in ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens"))}
    if k.get("is_error") or k.get("structured_output") is None: return kq | {"loi": f"mô hình không nộp được: {k.get('subtype') or '?'}"}
    if kq["model"] != [model]: return kq | {"loi": f"chạy sai model: cần {model}, máy chạy {', '.join(kq['model']) or 'không rõ'}"}
    return kq | {"nop": k["structured_output"]}
