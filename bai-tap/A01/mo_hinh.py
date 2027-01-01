"""Hai mô hình cho vòng lặp: Haiku 5.5 gọi qua Claude Code, và mô hình đóng thế đọc kịch bản viết sẵn để thử."""
import glob, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from tien_trinh import chay_han_gio
from vong_lap import LoiGoi
CLI = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
XONG = "ket_thuc"; HET_HAN_MUC = re.compile(r"hit your .{0,30}limit", re.I)      # hết hạn mức của gói: gọi lại ngay chỉ tốn lượt, phải chờ hàng giờ


class Haiku:
    """Mỗi lượt một phiên Claude Code, tắt hết tool và vòng lặp của nó: nó chỉ trả về một đề xuất, vòng_lap.py quyết định phần còn lại.
    Đề xuất gọi tool đổi thành stop_reason tool_use, đề xuất ket_thuc thành end_turn, và chỉ khi Claude Code báo phản hồi trọn vẹn. Mọi stop reason khác giữ nguyên tên."""
    ten = "claude-haiku-5-5"; nen = 2_500      # token vào mà Claude Code tự thêm (khuôn trả lời, lời dặn của nó), đo từ các lần chạy thật
    def __init__(s, muc="low"): s.muc, s.so = muc, 0

    def goi(s, he, tin, khai, ra, giay):
        buoc = [{"type": "object", "additionalProperties": False, "required": ["ten", "tham_so"], "properties": {"ten": {"const": k["name"]}, "tham_so": k["input_schema"]}} for k in khai]
        buoc.append({"type": "object", "additionalProperties": False, "required": ["ten"], "properties": {"ten": {"const": XONG}}})
        khuon = {"type": "object", "additionalProperties": False, "required": ["ghi_chu", "buoc"], "properties": {"ghi_chu": {"type": "string", "description": "một câu: vừa thấy gì, làm gì tiếp"}, "buoc": {"anyOf": buoc}}}
        he += f"\n\nMỗi lượt chọn đúng MỘT bước. Việc đã xong thì chọn {XONG}.\nTool:\n" + "\n".join(f"- {k['name']}: {k['description']}" for k in khai)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            tep = Path(d, "he.md"); tep.write_text(he, encoding="utf-8", newline="\n")
            try: ma, chu_ra, _ = chay_han_gio([CLI, "-p", "--model", s.ten, "--effort", s.muc, "--system-prompt-file", str(tep), "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json", "--json-schema", json.dumps(khuon)], max(giay, .1),
                vao="Diễn biến tới giờ (tin nhắn cũ trước):\n" + "\n".join(json.dumps(t, ensure_ascii=False) for t in tin) + "\n\nChọn bước tiếp theo.", cwd=d, env={**os.environ, "CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(ra)})
            except subprocess.TimeoutExpired: raise LoiGoi(f"mô hình chưa trả lời sau {giay:.1f} giây")
        try: k = json.loads(chu_ra); u = k["usage"]; dem = {"vao": sum(u.get(t) or 0 for t in ("cache_creation_input_tokens", "cache_read_input_tokens")) + u["input_tokens"], "ra": u["output_tokens"]}
        except (ValueError, KeyError, TypeError, AttributeError): raise LoiGoi(f"báo cáo của Claude Code không đọc được, mã thoát {ma}")
        cuoi = (u.get("iterations") or [{}])[-1]
        dem["vao_mot"] = sum(cuoi.get(t) or 0 for t in ("cache_creation_input_tokens", "cache_read_input_tokens", "input_tokens")) or dem["vao"]      # riêng lần gọi cuối: Claude Code có lúc tự gọi lại, dem["vao"] cộng cả các lần đó
        if k.get("api_error") == "max_output_tokens": return {"stop_reason": "max_tokens", "content": [], **dem}
        sr = k.get("stop_reason")
        if sr == "refusal": return {"stop_reason": "refusal", "content": [], "stop_details": k.get("stop_details"), **dem}
        if k.get("subtype") == "error_max_structured_output_retries": return {"stop_reason": "schema_enforcement_failed", "content": [], **dem}
        if k.get("is_error") and sr in (None, "stop_sequence", "tool_use", "end_turn"):      # lỗi API: Claude Code ghi stop_sequence cho mọi lỗi kiểu này
            so = k.get("api_error_status") or 0; vinh_vien = k.get("api_error") == "no_credential" or HET_HAN_MUC.search(str(k.get("result"))) is not None or 400 <= so < 500 and so not in (408, 409, 429)
            raise LoiGoi(f"Claude Code báo lỗi: {str(k.get('result'))[:200]}", tam_thoi=not vinh_vien, token=dem["vao"] + dem["ra"])
        if sr not in ("tool_use", "end_turn"): return {"stop_reason": sr, "content": [], **dem}
        if not (o := k.get("structured_output")): return {"stop_reason": "schema_enforcement_failed", "content": [], **dem}
        s.so += 1; chu = [{"type": "text", "text": o["ghi_chu"]}] if o["ghi_chu"].strip() else []
        if o["buoc"]["ten"] == XONG: return {"stop_reason": "end_turn", "content": chu, **dem}
        return {"stop_reason": "tool_use", "content": chu + [{"type": "tool_use", "id": f"goi_{s.so}", "name": o["buoc"]["ten"], "input": o["buoc"]["tham_so"]}], **dem}


class DongThe:
    """Trả lần lượt các phản hồi viết sẵn. Hết kịch bản mà vẫn bị gọi thì lặp lại phản hồi cuối."""
    ten = "đóng thế"
    def __init__(s, *pha): s.pha, s.so, s.nhan = list(pha), 0, []
    def goi(s, he, tin, khai, ra, giay):
        s.nhan.append({"tin": json.loads(json.dumps(tin)), "ra": ra, "giay": giay}); p = s.pha[min(s.so, len(s.pha) - 1)]; s.so += 1
        if callable(p): p = p(tin)
        if isinstance(p, Exception): raise p
        return {"vao": 100, "ra": 50, **p}


def dung_tool(ten, _id="a", **tham_so): return {"stop_reason": "tool_use", "content": [{"type": "tool_use", "id": _id, "name": ten, "input": tham_so}]}
HET = {"stop_reason": "end_turn", "content": [{"type": "text", "text": "xong"}]}
