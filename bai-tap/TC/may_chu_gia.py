"""API đóng thế chạy trong máy, để SDK thật gửi HTTP thật tới mà không tốn tiền. Nó KHÔNG phải mô hình: trả lời theo kịch bản.
Nó từ chối yêu cầu theo các luật ghi trong tài liệu của Anthropic (xem README), nên host gửi sai là bài thử đỏ.
Luật do tôi chép lại từ tài liệu, không phải mã của Anthropic: nó có thể dễ hơn hoặc khó hơn API thật."""
import json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
TU_CHOI_EP = ("claude-opus-5-5", "claude-sonnet-5-5", "claude-opus-5-6", "claude-sonnet-5-6", "claude-fable-5-1", "claude-fable-5-2")
CAM = {"minimum", "maximum", "multipleOf", "oneOf", "not", "nullable", "$ref", "minProperties", "maxItems", "minLength", "maxLength"}      # hai khóa cuối: API nhận nhưng không ép. Ở đây từ chối luôn, để host phải nói giới hạn đó cho mô hình


def soat_schema(n, ten):
    if isinstance(n, dict):
        if la := CAM & set(n): return f"tools.{ten}: strict không nhận {sorted(la)}"
        if n.get("type") == "object" and n.get("additionalProperties") is not False: return f"tools.{ten}: additionalProperties phải là false"
        if "anyOf" in n and {"type", "properties"} & set(n): return f"tools.{ten}: anyOf không đi cùng type"
        for k, c in n.items():
            for x in (c.values() if k == "properties" else c if isinstance(c, list) else [c] if k == "items" else []):
                if l := soat_schema(x, ten): return l


def soat(yc):
    """Trả về câu lỗi 400, hoặc None."""
    tc = yc.get("tool_choice", {"type": "auto"})["type"]
    if tc in ("any", "tool") and yc["model"] in TU_CHOI_EP: return 'tool_choice: type "tool" and "any" are not supported for this model.'
    for t in yc.get("tools", []):
        if t.get("strict") and (l := soat_schema(t["input_schema"], t["name"])): return l
    tin = yc["messages"]
    for i, m in enumerate(tin):
        khoi = m["content"] if isinstance(m["content"], list) else [{"type": "text", "text": m["content"]}]
        if not khoi: return f"messages.{i}: nội dung trống"
        if i and m["role"] == tin[i - 1]["role"] == "user" and any(k["type"] == "tool_result" for k in khoi): return f"messages.{i}: kết quả tool bị tách thành nhiều tin"      # API thật gộp hai tin user; ở đây cố ý gắt hơn, vì tài liệu gọi đó là cách làm sai
        can = [k["id"] for k in khoi if k["type"] == "tool_use"] if m["role"] == "assistant" else []
        if can:
            sau = tin[i + 1]["content"] if i + 1 < len(tin) and tin[i + 1]["role"] == "user" and isinstance(tin[i + 1]["content"], list) else []
            co = [k["tool_use_id"] for k in sau if k["type"] == "tool_result"]
            if sorted(can) != sorted(co): return f"messages.{i}: tool_use ids were found without tool_result blocks immediately after: {', '.join(set(can) ^ set(co)) or 'trùng id'}"
            if any(k["type"] != "tool_result" for k in sau[:len(co)]): return f"messages.{i + 1}: tool_result phải đứng trước chữ"
        if m["role"] == "user":
            truoc = [k["id"] for k in tin[i - 1]["content"] if k["type"] == "tool_use"] if i and isinstance(tin[i - 1]["content"], list) else []
            if la := [k["tool_use_id"] for k in khoi if k["type"] == "tool_result" and k["tool_use_id"] not in truoc]: return f"messages.{i}: tool_result không có tool_use tương ứng: {la}"


class Gia:
    """with Gia(kịch bản) as g: client = Anthropic(base_url=g.url, api_key='khong-dung'). g.nhan là các yêu cầu đã nhận, g.loi là các lỗi 400 đã trả."""
    def __init__(s, *pha): s.pha, s.nhan, s.loi = list(pha), [], []
    def __enter__(s):
        class H(BaseHTTPRequestHandler):
            def log_message(h, *a): pass
            def do_POST(h):
                yc = json.loads(h.rfile.read(int(h.headers["content-length"]))); s.nhan.append(yc); l = soat(yc)
                if l: s.loi.append(l); ma, than = 400, {"type": "error", "error": {"type": "invalid_request_error", "message": l}}
                else: sr, *khoi = s.pha.pop(0); ma, than = 200, {"id": f"msg_{len(s.nhan)}", "type": "message", "role": "assistant", "model": yc["model"], "content": khoi, "stop_reason": sr, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}
                b = json.dumps(than).encode(); h.send_response(ma); h.send_header("content-type", "application/json"); h.send_header("content-length", str(len(b))); h.end_headers(); h.wfile.write(b)
        s.may = ThreadingHTTPServer(("127.0.0.1", 0), H); s.url = f"http://127.0.0.1:{s.may.server_port}"; threading.Thread(target=s.may.serve_forever, kwargs={"poll_interval": .02}, daemon=True).start(); return s
    def __exit__(s, *a): s.may.shutdown(); s.may.server_close()
