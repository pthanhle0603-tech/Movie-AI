"""Người gác việc giao cho agent con. Claude Code gọi tệp này ở bốn chỗ, mô hình không bỏ qua được:
  trước khi giao   việc phải ghi rõ mã việc, việc nó cần, đối tượng. Việc nó cần chưa XONG thì không cho chạy, nên chỉ việc độc lập mới chạy cùng lúc
  agent con đọc    doc-log chỉ đọc được đúng tệp được giao, tim-cho-sua chỉ đọc được ma/
  agent con dừng   báo cáo phải đúng khuôn, và dòng trích phải có thật trong tệp. Sai thì trả lại, tối đa hai lần
  việc trả về      agent chính nhận kèm một câu của host: việc này đã kiểm được hay chưa
Trạng thái từng việc nằm trong .claude/viec/<phiên>/, mỗi việc một tệp, tạo bằng mở độc quyền nên hai hook chạy cùng lúc không giẫm nhau."""
import json, os, re, sys, time
from pathlib import Path
GOC = Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve(); TOI_DA, TRA_LAI = 4, 2
KHUON = {"doc-log": ("KET_LUAN", "DONG_GOC", "NGUYEN_NHAN", "HAU_QUA"), "tim-cho-sua": ("CHO_SUA", "VI_SAO", "CACH_SUA")}
DAU = "Dòng đầu của prompt phải là: VIEC=<mã việc> CAN=<mã việc phải xong trước, cách nhau dấu phẩy, hoặc khong> TEP=<tệp hoặc thư mục>"
def dong_tep(p): return p.read_text(encoding="utf-8").splitlines()
def trong(p, cha): return p == cha or cha in p.parents


def doc_dau(prompt):
    m = re.match(r"\s*VIEC=([\w-]{1,40}) CAN=([\w,-]{1,200}) TEP=(\S{1,200})[ \t]*(?:\n|$)", prompt or ""); return m and {"viec": m[1], "can": [] if m[2] == "khong" else [x for x in m[2].split(",") if x], "tep": m[3]}


def xet_giao(v, so):
    """Trả lý do từ chối, hoặc None. so: {mã việc: trạng thái} của phiên này."""
    loai, d = v.get("subagent_type"), doc_dau(v.get("prompt"))
    if loai not in KHUON: return f"không có agent con tên {loai}; chỉ có {', '.join(KHUON)}", d
    if not d: return DAU, d
    if d["viec"] in so and so[d["viec"]]["tt"] != "hong": return f"việc {d['viec']} đã giao rồi, đang ở trạng thái {so[d['viec']]['tt']}; dùng mã khác nếu là việc khác", d
    if v.get("model") not in (None, "haiku"): return "agent con chạy bằng mô hình ghi trong định nghĩa của nó, đừng đổi", d
    if (thieu := [c for c in d["can"] if so.get(c, {}).get("tt") != "xong"]): return f"việc {d['viec']} cần kết quả của {', '.join(thieu)} mà việc đó chưa xong. Chờ nó trả về rồi hãy giao, đừng giao cùng lúc", d
    p = (GOC / d["tep"]).resolve()
    if loai == "doc-log" and not (p.is_file() and trong(p, GOC / "nhat-ky")): return "doc-log nhận đúng một tệp có thật trong nhat-ky/", d
    if loai == "tim-cho-sua":
        if p != GOC / "ma": return "tim-cho-sua phải ghi TEP=ma", d
        nguon = [c for c in d["can"] if so[c]["loai"] == "doc-log" and so[c]["bao"].get("KET_LUAN") == "loi"]
        if not nguon: return "tim-cho-sua phải có CAN trỏ tới một việc doc-log đã tìm ra lỗi", d
        if not any(so[c]["bao"]["NGUYEN_NHAN"] in v["prompt"] or so[c]["bao"]["DONG_GOC"] in v["prompt"] for c in nguon): return f"prompt phải chép nguyên câu NGUYEN_NHAN hoặc DONG_GOC của {nguon[0]}, vì agent con không thấy hội thoại này", d
    dang = [x for x in so.values() if x["tt"] == "dang_chay"]
    if len(dang) >= TOI_DA: return f"đã có {len(dang)} agent con đang chạy, chờ bớt", d
    if any(x["loai"] == loai == "doc-log" and x["tep"] == d["tep"] for x in so.values() if x["tt"] != "hong"): return f"đã có việc đọc {d['tep']} rồi, dùng kết quả đó", d
    return None, d


def xet_bao(loai, tep, chu):
    """Kiểm báo cáo của agent con với tệp thật. Trả (các điều sai, {trường: giá trị})."""
    ds = [x.strip() for x in (chu or "").strip().strip("`").strip().splitlines() if x.strip()]; bao = dict(x.split(": ", 1) for x in ds if ": " in x); sai = []
    if tuple(x.split(":", 1)[0] for x in ds) != KHUON[loai]: return [f"phải đúng {len(KHUON[loai])} dòng, theo thứ tự {', '.join(KHUON[loai])}, không thêm chữ nào khác"], bao
    if len(bao) != len(ds) or not all(v.strip() for v in bao.values()): return ["có trường bỏ trống"], bao
    sai += [f"{k} dài {len(v)} ký tự, tối đa 300" for k, v in bao.items() if len(v) > 300 and k not in ("DONG_GOC", "CHO_SUA")]
    if loai == "doc-log":
        if bao["KET_LUAN"] not in ("loi", "khong_loi", "khong_ro"): sai.append("KET_LUAN chỉ nhận loi, khong_loi hoặc khong_ro")
        if (bao["KET_LUAN"] == "loi") == (bao["DONG_GOC"] == "khong"): sai.append("KET_LUAN là loi thì phải có DONG_GOC, không phải loi thì DONG_GOC ghi khong")
        goc, dich = bao["DONG_GOC"], GOC / tep
    else:
        goc, dich = bao["CHO_SUA"], None
        if goc != "khong":
            m = re.match(r"(ma/[\w/.-]+\.py):(.*)", goc, re.S); dich = m and (GOC / m[1]).resolve()
            if not (dich and dich.is_file() and trong(dich, GOC / "ma")): return [*sai, "CHO_SUA phải bắt đầu bằng một tệp có thật trong ma/"], bao
            goc = m[2].strip()
    if goc != "khong":
        m = re.match(r"(\d+)\s*:\s*(.*)", goc, re.S); dong = dong_tep(dich)
        if not m or not 1 <= int(m[1]) <= len(dong): sai.append("thiếu số dòng, hoặc số dòng nằm ngoài tệp")
        elif dong[int(m[1]) - 1].strip() != m[2].strip(): co = [i for i, x in enumerate(dong, 1) if x.strip() == m[2].strip()]; sai.append(f"dòng {m[1]} trong tệp không phải câu đã trích" + (f"; câu đó ở dòng {co[0]}" if len(co) == 1 else "; mở lại tệp và chép nguyên văn"))
    return sai, bao


class So:
    def __init__(s, phien): s.d = GOC / ".claude/viec" / re.sub(r"\W", "", phien or "khong"); s.d.mkdir(parents=True, exist_ok=True)
    def het(s): return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in s.d.glob("*.json")}
    def ghi(s, viec, dl): t = s.d / f"{viec}.{os.getpid()}.tam"; t.write_text(json.dumps(dl, ensure_ascii=False), encoding="utf-8"); os.replace(t, s.d / f"{viec}.json")
    def ghi_vet(s, **k): 
        with open(s.d / "vet.jsonl", "a", encoding="utf-8", newline="\n") as f: f.write(json.dumps({"luc": round(time.time(), 2), **k}, ensure_ascii=False) + "\n")
    def khoa(s):
        k = s.d / "khoa"
        for _ in range(200):
            try: os.close(os.open(k, os.O_CREAT | os.O_EXCL)); return k
            except OSError:
                try:
                    if time.time() - k.stat().st_mtime > 10: k.unlink()          # hook trước chết giữa chừng
                except OSError: pass
                time.sleep(.03)
        raise TimeoutError("không lấy được khóa")


def viec_cua(tep_hoi_thoai):
    """Agent con đang làm việc nào: đọc câu giao việc ở đầu hội thoại riêng của nó."""
    for x in Path(tep_hoi_thoai).read_text(encoding="utf-8").splitlines():
        x = json.loads(x)
        if x.get("type") == "user": n = x["message"]["content"]; return doc_dau(n if isinstance(n, str) else "".join(b.get("text", "") for b in n))


def tu_choi(ly): return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": ly}}


def xu_ly(v):
    sk, so, loai = v["hook_event_name"], So(v.get("session_id")), v.get("agent_type"); ts = v.get("tool_input") or {}
    if sk == "PreToolUse" and v["tool_name"] == "Agent":
        k = so.khoa()
        try:
            ly, d = ("agent con không được giao tiếp cho agent khác", None) if v.get("agent_id") else xet_giao(ts, so.het())
            if not ly: so.ghi(d["viec"], {**d, "loai": ts["subagent_type"], "tt": "dang_chay", "tra_lai": 0, "bao": {}, "tu": time.time()})
            so.ghi_vet(viec=(d or {}).get("viec"), buoc="tu_choi" if ly else "giao", loai=ts.get("subagent_type"), **({"ly_do": ly} if ly else {"can": d["can"], "prompt": ts["prompt"]}))
        finally: k.unlink()
        return tu_choi(ly) if ly else None
    if sk == "PreToolUse" and v["tool_name"] in ("Read", "Grep") and v.get("agent_id"):
        if loai not in KHUON: return tu_choi("agent con lạ")
        noi = ts.get("file_path") or ts.get("path") or str(GOC); p = (GOC / noi).resolve()
        duoc = {(GOC / x["tep"]).resolve() for x in so.het().values() if x["loai"] == loai and x["tt"] == "dang_chay"}
        ok = any(p == x or loai == "tim-cho-sua" and trong(p, x) for x in duoc); so.ghi_vet(agent=v["agent_id"], buoc="doc" if ok else "chan_doc", tool=v["tool_name"], tep=str(p.relative_to(GOC)).replace("\\", "/") if trong(p, GOC) else "ngoài dự án")
        return None if ok else tu_choi(f"việc này chỉ được đọc {', '.join(sorted(str(x.relative_to(GOC)) for x in duoc))}")
    if sk == "SubagentStart": so.ghi_vet(agent=v["agent_id"], buoc="bat_dau", loai=loai); return None
    if loai in KHUON and (sk == "SubagentStop" or sk == "PreToolUse" and v["tool_name"] == "SubagentHandback"):
        nop = sk == "PreToolUse"; d = viec_cua(v.get("agent_transcript_path") or Path(v["transcript_path"]).with_suffix("") / "subagents" / f"agent-{v['agent_id']}.jsonl"); k = so.khoa()
        try:
            x = so.het().get((d or {}).get("viec"))
            if not x or x["tt"] == "xong": return None
            chu = ts.get("message") if nop else v.get("last_assistant_message"); sai, bao = xet_bao(loai, x["tep"], chu); lai = bool(sai) and x["tra_lai"] < TRA_LAI
            x.update(bao=bao, sai=sai, chu=chu, tra_lai=x["tra_lai"] + lai, tt="xong" if not sai else "dang_chay" if lai else "hong", giay=round(time.time() - x["tu"], 1)); so.ghi(d["viec"], x)
            so.ghi_vet(viec=d["viec"], agent=v["agent_id"], buoc={"xong": "xong", "dang_chay": "tra_lai", "hong": "hong"}[x["tt"]], bao=chu, **({"sai": sai} if sai else {}))
        finally: k.unlink()
        ly = "Báo cáo chưa đạt: " + "; ".join(sai) + ". Viết lại cả báo cáo."; return None if not lai else tu_choi(ly) if nop else {"decision": "block", "reason": ly}
    if sk == "PostToolUse":
        d = doc_dau(ts.get("prompt")); x = so.het().get((d or {}).get("viec")); cho = (v.get("tool_response") or {}).get("status")
        if not x: return None
        cau = f"Host đã kiểm việc {d['viec']}: đúng khuôn, dòng trích có thật trong tệp. Host không kiểm được phần suy luận." if x["tt"] == "xong" else f"Việc {d['viec']} đang chạy nền, chưa có kết quả." if cho == "async_launched" else f"Việc {d['viec']} KHÔNG đạt kiểm tra ({'; '.join(x.get('sai') or ['agent con dừng khi chưa nộp báo cáo'])}). Đừng dùng kết quả này như sự thật."
        if x["tt"] == "dang_chay" and cho != "async_launched": x["tt"] = "hong"; so.ghi(d["viec"], x); so.ghi_vet(viec=d["viec"], buoc="hong", sai=["dừng khi chưa nộp báo cáo"])
        return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": cau}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ra = xu_ly(json.loads(sys.stdin.buffer.read().decode("utf-8")))
    if ra: print(json.dumps(ra, ensure_ascii=False))
