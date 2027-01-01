"""Người gác việc giao cho agent con. Claude Code gọi tệp này ở sáu chỗ, mô hình không bỏ qua được:
  trước khi giao   việc phải ghi rõ mã việc, việc nó cần, đối tượng. Việc nó cần chưa XONG thì không cho chạy, nên chỉ việc độc lập mới chạy cùng lúc
  agent con đọc    doc-log chỉ đọc được đúng tệp được giao, tim-cho-sua chỉ đọc được ma/
  đọc xong         có nội dung thật trả về thì mới tính là đã mở; đọc lỗi hay tìm không ra gì thì không tính
  agent con bật    chỉ có một việc chưa ai nhận thì gắn luôn với việc đó; nhiều việc thì đợi tệp đầu tiên nó đọc
  agent con dừng   phải đã mở tệp được giao, báo cáo phải đúng khuôn, và dòng trích phải có thật trong tệp. Sai thì trả lại, tối đa hai lần
  việc trả về      agent chính nhận kèm một câu của host: việc này đã kiểm được hay chưa
Trạng thái từng việc nằm trong .claude/viec/<phiên>/, mỗi việc một tệp, tạo bằng mở độc quyền nên hai hook chạy cùng lúc không giẫm nhau."""
import json, os, re, sys, time
from pathlib import Path
GOC = Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve(); TOI_DA, TRA_LAI = 4, 2
KHUON = {"doc-log": ("VIEC", "KET_LUAN", "DONG_GOC", "NGUYEN_NHAN", "HAU_QUA"), "tim-cho-sua": ("VIEC", "CHO_SUA", "VI_SAO", "CACH_SUA")}
DAU = "Dòng đầu của prompt phải là: VIEC=<mã việc> CAN=<mã việc phải xong trước, cách nhau dấu phẩy, hoặc khong> TEP=<tệp hoặc thư mục>"
def dong_tep(p): return [x.rstrip("\r") for x in p.read_bytes().decode("utf-8", "replace").removesuffix("\n").split("\n")]      # đếm dòng như tool Read: chỉ \n mới xuống dòng; byte lạ không làm hook chết
def than(prompt): return (prompt or "").partition("\n")[2]      # lời giao, bỏ dòng khai
def nhac_toi(chu, tep): return re.search(rf"(?<![\w.-]){re.escape(Path(tep).name)}(?![\w-]|\.\w)", chu, re.I) is not None
def chuan(x): return os.path.normcase((GOC / x).resolve())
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
    if any(x["loai"] == loai == "doc-log" and chuan(x["tep"]) == chuan(d["tep"]) for x in so.values() if x["tt"] == "dang_chay" or x["tt"] == "xong" and x["bao"].get("KET_LUAN") != "khong_ro"): return f"đã có việc đọc {d['tep']} rồi, dùng kết quả đó", d
    nhac = [(c, x["tep"]) for c, x in so.items() if x["tt"] == "dang_chay" and c not in d["can"] and x["loai"] == "doc-log" and nhac_toi(than(v["prompt"]), x["tep"]) and chuan(x["tep"]) != chuan(d["tep"])]
    if nhac: return f"lời giao nhắc tới {nhac[0][1]}, log mà việc {nhac[0][0]} còn đang đọc. Cần kết quả của nó thì chờ xong rồi giao với CAN={nhac[0][0]}; không cần thì đừng nhắc tới", d
    nguoc = [c for c, x in so.items() if loai == "doc-log" and x["tt"] == "dang_chay" and nhac_toi(x.get("than", ""), d["tep"]) and chuan(x["tep"]) != chuan(d["tep"])]
    if nguoc: return f"việc {nguoc[0]} đang chạy có nhắc tới {d['tep']}, nên hai việc không độc lập. Chờ {nguoc[0]} xong rồi giao", d
    return None, d


def xet_bao(loai, viec, tep, chu, da_doc=True):
    """Kiểm báo cáo của agent con với tệp thật. Trả (các điều sai, {trường: giá trị})."""
    chu = re.sub(r"^(\W*)VIEC=", r"\1VIEC: ", chu or "", count=1)      # lời giao viết VIEC=, nên agent con hay chép luôn dấu =
    ds = [x.strip() for x in (chu or "").strip().strip("`").strip().splitlines() if x.strip()]; bao = dict(x.split(": ", 1) for x in ds if ": " in x); sai = []
    if tuple(x.split(":", 1)[0] for x in ds) != KHUON[loai]: return [f"phải đúng {len(KHUON[loai])} dòng, theo thứ tự {', '.join(KHUON[loai])}, không thêm chữ nào khác"], bao
    if len(bao) != len(ds) or not all(v.strip() for v in bao.values()): return ["có trường bỏ trống"], bao
    sai += [f"{k} dài {len(v)} ký tự, tối đa 300" for k, v in bao.items() if len(v) > 300 and k not in ("DONG_GOC", "CHO_SUA")]
    if not da_doc: sai.append(f"chưa mở {tep} lần nào, không thể biết trong đó có gì")
    if bao["VIEC"] != viec: sai.append(f"VIEC phải là {viec}")
    if loai == "doc-log":
        if bao["KET_LUAN"] not in ("loi", "khong_loi", "khong_ro"): sai.append("KET_LUAN chỉ nhận loi, khong_loi hoặc khong_ro")
        if (bao["KET_LUAN"] == "loi") == (bao["DONG_GOC"] == "khong"): sai.append("KET_LUAN là loi thì phải có DONG_GOC, không phải loi thì DONG_GOC ghi khong")
        goc, dich = bao["DONG_GOC"], GOC / tep
    else:
        goc, dich = bao["CHO_SUA"], None
        if goc != "khong":
            m = re.match(r"(ma/[\w/.-]+\.py):(.*)", goc.lstrip("`").replace("\\", "/", 1), re.S); dich = m and (GOC / m[1]).resolve()
            if not (dich and dich.is_file() and trong(dich, GOC / "ma")): return [*sai, "CHO_SUA phải bắt đầu bằng một tệp có thật trong ma/"], bao
            goc = m[2].strip()
            if goc == "khong": return [*sai, "CHO_SUA đã nêu tệp thì phải có số dòng và câu trích; không tìm được thì cả trường chỉ ghi khong"], bao
    if goc != "khong":
        m = re.match(r"(\d+)\s*:\s*(.*)", goc, re.S); dong = dong_tep(dich)
        if not m or not 1 <= int(m[1]) <= len(dong): sai.append("thiếu số dòng, hoặc số dòng nằm ngoài tệp")
        elif not (cau := m[2].strip(" `\t")): sai.append("dòng trích trống, không chứng minh được gì")
        elif dong[int(m[1]) - 1].strip() not in (m[2].strip(), cau): co = [i for i, x in enumerate(dong, 1) if x.strip() == cau]; sai.append(f"dòng {m[1]} trong tệp không phải câu đã trích" + (f"; câu đó ở dòng {co[0]}" if len(co) == 1 else "; mở lại tệp và chép nguyên văn"))
    return sai, bao


class So:
    def __init__(s, phien): s.d = GOC / ".claude/viec" / re.sub(r"\W", "", phien or "khong"); s.d.mkdir(parents=True, exist_ok=True)
    def het(s): return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in s.d.glob("*.json")}
    def ghi(s, viec, dl): t = s.d / f"{viec}.{os.getpid()}.tam"; t.write_text(json.dumps(dl, ensure_ascii=False), encoding="utf-8"); os.replace(t, s.d / f"{viec}.json")
    def ghi_vet(s, **k): 
        with open(s.d / "vet.jsonl", "a", encoding="utf-8", newline="\n") as f: f.write(json.dumps({"luc": round(time.time(), 2), **k}, ensure_ascii=False) + "\n")
    def da_doc(s, agent): return s.d / f"{re.sub(r'[^A-Za-z0-9]', '', agent)}.da-doc"      # theo agent chứ không theo việc: hai tim-cho-sua cùng đọc ma/ thì lúc đọc chưa biết ai làm việc nào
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


def viec_cua(het, agent, loai, chu=""):
    """Agent con này đang làm việc nào. Claude Code không cho hook biết câu giao việc, nên dựa vào: tệp nó đã đọc, rồi mã nó ghi, rồi việc duy nhất còn chạy."""
    chay = {k: x for k, x in het.items() if x["loai"] == loai and x["tt"] == "dang_chay"}
    if co := [k for k, x in chay.items() if x.get("agent") == agent]: return co[0]
    trong_ = [k for k, x in chay.items() if not x.get("agent")]; m = re.search(r"^VIEC[:=] *([\w-]+)", chu or "", re.M)
    return m[1] if m and m[1] in trong_ else trong_[0] if len(trong_) == 1 else None


def s_dem(so, agent):
    """Số lần agent con này đã nộp báo cáo không nhận ra được là của việc nào."""
    p = so.d / f"{re.sub(r'[^A-Za-z0-9]', '', agent)}.dem"; n = int(p.read_text()) + 1 if p.exists() else 1; p.write_text(str(n)); return n


def tu_choi(ly): return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": ly}}


def xu_ly(v):
    sk, so, loai = v["hook_event_name"], So(v.get("session_id")), v.get("agent_type"); ts = v.get("tool_input") or {}
    if sk == "PreToolUse" and v["tool_name"] == "Agent":
        k = so.khoa()
        try:
            ly, d = ("agent con không được giao tiếp cho agent khác", None) if v.get("agent_id") else xet_giao(ts, so.het())
            if not ly: so.ghi(d["viec"], {**d, "loai": ts["subagent_type"], "tt": "dang_chay", "tra_lai": 0, "bao": {}, "tu": time.time(), "than": than(ts["prompt"])})
            so.ghi_vet(viec=(d or {}).get("viec"), buoc="tu_choi" if ly else "giao", loai=ts.get("subagent_type"), **({"ly_do": ly} if ly else {"can": d["can"], "prompt": ts["prompt"]}))
        finally: k.unlink()
        return tu_choi(ly) if ly else None
    if sk == "PreToolUse" and v["tool_name"] in ("Read", "Grep") and v.get("agent_id"):
        if loai not in KHUON: return tu_choi("agent con lạ")
        noi = ts.get("file_path") or ts.get("path") or str(GOC); p = (GOC / noi).resolve(); k = so.khoa()
        try:                                                       # tệp đầu tiên nó đọc gắn nó với đúng một việc, từ đó chỉ đọc được phần của việc đó
            het = so.het(); hop = lambda x: p == (GOC / x["tep"]).resolve() or loai == "tim-cho-sua" and trong(p, GOC / "ma"); cua = [n for n, x in het.items() if x.get("agent") == v["agent_id"] and x["tt"] == "dang_chay"]
            co = [n for n, x in het.items() if x["loai"] == loai and x["tt"] == "dang_chay" and hop(x) and (n in cua if cua else not x.get("agent"))]
            if co and not cua and (loai == "doc-log" or len(co) == 1): het[co[0]]["agent"] = v["agent_id"]; so.ghi(co[0], het[co[0]])
        finally: k.unlink()
        so.ghi_vet(agent=v["agent_id"], buoc="doc" if co else "chan_doc", tool=v["tool_name"], tep=str(p.relative_to(GOC)).replace("\\", "/") if trong(p, GOC) else "ngoài dự án")
        return None if co else tu_choi("việc này chỉ được đọc đúng TEP ghi ở dòng đầu lời giao")
    if sk == "PostToolUse" and v["tool_name"] in ("Read", "Grep"):
        r = v.get("tool_response"); t = r.get("file") if isinstance(r, dict) else None
        co = bool((t.get("content") or "").strip()) if isinstance(t, dict) else any(r.get(k) for k in ("numFiles", "numLines", "numMatches")) if isinstance(r, dict) else bool(str(r or "").strip()) and "No matches" not in str(r) and "No files" not in str(r)
        if v.get("agent_id") and co: so.da_doc(v["agent_id"]).touch()
        return None
    if sk == "SubagentStart":
        k = so.khoa()
        try:
            cho = [(n, x) for n, x in so.het().items() if x["loai"] == loai and x["tt"] == "dang_chay" and not x.get("agent")]
            if len(cho) == 1: so.ghi(cho[0][0], {**cho[0][1], "agent": v["agent_id"]})
        finally: k.unlink()
        so.ghi_vet(agent=v["agent_id"], buoc="bat_dau", loai=loai); return None
    if loai in KHUON and (sk == "SubagentStop" or sk == "PreToolUse" and v["tool_name"] == "SubagentHandback"):
        nop = sk == "PreToolUse"; chu = ts.get("message") if nop else v.get("last_assistant_message"); k = so.khoa()
        try:
            het = so.het(); viec = viec_cua(het, v["agent_id"], loai, chu)
            if not viec:
                if any(x.get("agent") == v["agent_id"] for x in het.values()): return None      # đã nộp xong qua SubagentHandback
                dem = s_dem(so, v["agent_id"]); so.ghi_vet(agent=v["agent_id"], buoc="khong_ro_viec", bao=chu); ly = "Dòng đầu báo cáo phải là VIEC: <mã việc trong lời giao>"; return None if dem > TRA_LAI else tu_choi(ly) if nop else {"decision": "block", "reason": ly}
            x = het[viec]; sai, bao = xet_bao(loai, viec, x["tep"], chu, so.da_doc(v["agent_id"]).exists()); lai = bool(sai) and x["tra_lai"] < TRA_LAI
            x.update(agent=v["agent_id"], bao=bao, sai=sai, chu=chu, tra_lai=x["tra_lai"] + lai, tt="xong" if not sai else "dang_chay" if lai else "hong", giay=round(time.time() - x["tu"], 1)); so.ghi(viec, x)
            so.ghi_vet(viec=viec, agent=v["agent_id"], buoc={"xong": "xong", "dang_chay": "tra_lai", "hong": "hong"}[x["tt"]], bao=chu, **({"sai": sai} if sai else {}))
        finally: k.unlink()
        ly = "Báo cáo chưa đạt: " + "; ".join(sai) + ". Viết lại cả báo cáo."; return None if not lai else tu_choi(ly) if nop else {"decision": "block", "reason": ly}
    if sk in ("PostToolUse", "PostToolUseFailure"):
        d = doc_dau(ts.get("prompt")); x = so.het().get((d or {}).get("viec")); cho = r.get("status") if isinstance(r := v.get("tool_response"), dict) else None; loi = sk == "PostToolUseFailure"
        if not x: return None
        trich = x["bao"].get("DONG_GOC") or x["bao"].get("CHO_SUA")
        cau = f"Host đã kiểm việc {d['viec']}: đúng khuôn, nhưng báo cáo không trích dòng nào nên host không kiểm được nội dung." if x["tt"] == "xong" and trich == "khong" else f"Host đã kiểm việc {d['viec']}: đúng khuôn, dòng trích có thật trong tệp. Host không kiểm được phần suy luận." if x["tt"] == "xong" else f"Việc {d['viec']} đang chạy nền, chưa có kết quả." if cho == "async_launched" else f"Việc {d['viec']} KHÔNG đạt kiểm tra ({'; '.join(x.get('sai') or ['agent con dừng khi chưa nộp báo cáo'])}). Đừng dùng kết quả này như sự thật."
        if x["tt"] == "dang_chay" and cho != "async_launched": x["tt"] = "hong"; so.ghi(d["viec"], x); so.ghi_vet(viec=d["viec"], buoc="hong", sai=["agent con bị lỗi khi chạy" if loi else "dừng khi chưa nộp báo cáo"])
        return {"hookSpecificOutput": {"hookEventName": sk, "additionalContext": cau}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ra = xu_ly(json.loads(sys.stdin.buffer.read().decode("utf-8")))
    if ra: print(json.dumps(ra, ensure_ascii=False))
