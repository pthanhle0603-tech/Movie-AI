"""Thử người gác việc (du-an/.claude/hooks/giao_viec.py) như Claude Code gọi nó: JSON vào, JSON ra. Không gọi mô hình.  python thu.py"""
import concurrent.futures as cf, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from tao_log import DAP_AN, LOG, MA
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8"); diem = []
def dat(ten, dk, them=""): diem.append(bool(dk)); print(("[ĐẠT] " if dk else "[HỎNG] ") + ten + (f"  ({them})" if them and not dk else ""))


class Phien:
    """Một phiên Claude Code giả: dựng dự án, gọi hook đúng cách Claude Code gọi."""
    def __init__(s, nguon=O / "du-an"): s.t = Path(tempfile.mkdtemp()); s.g = s.t / "du-an"; shutil.copytree(nguon, s.g, ignore=shutil.ignore_patterns("viec", "__pycache__")); s.so = 0
    def goi(s, sk, **v):
        r = subprocess.run([sys.executable, "-X", "utf8", "-B", str(s.g / ".claude/hooks/giao_viec.py")], input=json.dumps({"session_id": "p1", "hook_event_name": sk, "transcript_path": str(s.t / "p1.jsonl"), **v}).encode(), capture_output=True, env={**os.environ, "CLAUDE_PROJECT_DIR": str(s.g)}); assert not r.returncode, r.stderr.decode()
        return json.loads(r.stdout) if r.stdout.strip() else {}
    def giao(s, viec, tep, can="khong", loai="doc-log", them="", **k): return s.goi("PreToolUse", tool_name="Agent", tool_input={"subagent_type": loai, "prompt": f"VIEC={viec} CAN={can} TEP={tep}\n{them}", "description": "x"}, **k).get("hookSpecificOutput", {}).get("permissionDecisionReason")
    def nop(s, viec, tep, bao, can="khong", loai="doc-log", doc=True): doc and (s.doc(loai, tep, ai=viec), s.doc_xong(viec, loai=loai)); return s.goi("SubagentStop", agent_type=loai, agent_id=viec, agent_transcript_path=str(s.t / "khong-co-that.jsonl"), last_assistant_message=bao).get("reason")
    def nop_tay(s, viec, tep, bao): s.doc("doc-log", tep, ai=viec); s.doc_xong(viec); return s.goi("PreToolUse", tool_name="SubagentHandback", tool_input={"message": bao}, agent_type="doc-log", agent_id=viec, agent_transcript_path=str(s.t / "khong-co-that.jsonl")).get("hookSpecificOutput", {}).get("permissionDecisionReason")
    def doc(s, loai, noi, tool="Read", **k): return s.goi("PreToolUse", tool_name=tool, tool_input={"file_path": noi} if tool == "Read" else {"pattern": "x", **({"path": noi} if noi else {})}, agent_type=loai, agent_id=k.pop("ai", "a"), **k).get("hookSpecificOutput", {}).get("permissionDecision")
    def doc_xong(s, ai, r={"type": "text", "file": {"content": "một dòng"}}, tool="Read", loai="doc-log"): return s.goi("PostToolUse", tool_name=tool, tool_input={}, tool_response=r, agent_type=loai, agent_id=ai)
    def bat(s, ai, loai="doc-log"): return s.goi("SubagentStart", agent_type=loai, agent_id=ai)
    def xong(s, viec, tep, st="completed", sk="PostToolUse"): return s.goi(sk, tool_name="Agent", tool_input={"prompt": f"VIEC={viec} CAN=khong TEP={tep}\n"}, tool_response={"status": st}).get("hookSpecificOutput", {}).get("additionalContext", "")
    def tt(s, viec): return json.loads((s.g / f".claude/viec/p1/{viec}.json").read_text(encoding="utf-8"))["tt"]


def bao(ten, so=None, chu=None, kl="loi"): so = so or DAP_AN["log"][ten]; return f"VIEC: a\nKET_LUAN: {kl}\nDONG_GOC: {so}: {chu or LOG[ten][so - 1]}\nNGUYEN_NHAN: cảnh C07 dài 0,8 giây nên được 0 khung\nHAU_QUA: các cảnh sau không nối được"
KHONG = "VIEC: a\nKET_LUAN: khong_loi\nDONG_GOC: khong\nNGUYEN_NHAN: mọi mục đạt\nHAU_QUA: khong"; NN = "cảnh C07 dài 0,8 giây nên được 0 khung"
G = "nhat-ky/ghep.log"; tep_ma, dong_ma = DAP_AN["ma"]["ghep.log"]; SUA = f"VIEC: s\nCHO_SUA: {tep_ma}:{dong_ma}: {MA['ghep.py'].splitlines()[dong_ma - 1]}\nVI_SAO: int cắt phần lẻ\nCACH_SUA: nhân trước rồi mới làm tròn"

# 1. Định nghĩa của agent con
for p in sorted((O / "du-an/.claude/agents").glob("*.md")):
    d = dict(x.split(": ", 1) for x in p.read_text(encoding="utf-8").split("---")[1].strip().splitlines()); than = p.read_text(encoding="utf-8")
    dat(f"{d['name']}: chỉ có Read và Grep, có trần lượt, mô tả nói rõ khi nào dùng và không làm gì, có khuôn trả về", d["tools"] == "Read, Grep" and int(d["maxTurns"]) <= 25 and re.search("[Dd]ùng (khi|sau)", d["description"]) and "Không" in d["description"] and "Trả về ĐÚNG" in than)

# 2. Giao việc
p = Phien()
dat("Ba log khác nhau được giao cùng lúc", [p.giao(a, f"nhat-ky/{a}.log") for a in ("ghep", "giong", "goi")] == [None] * 3)
dat("Việc cần kết quả của việc CHƯA xong thì bị chặn", "chưa xong" in (p.giao("sua", "ma", "ghep", "tim-cho-sua", NN) or "")); dat("Đọc trùng một log đang có người đọc thì bị chặn", p.giao("ghep2", G)); dat("Trùng mã việc thì bị chặn", p.giao("ghep", "nhat-ky/sach.log"))
dat("Việc nó cần không tồn tại thì bị chặn", p.giao("x1", "nhat-ky/sach.log", "khong-co-that"))
dat("Agent con đúng khuôn, đúng dòng thì được nhận", p.nop("ghep", G, bao("ghep.log").replace("VIEC: a", "VIEC: ghep")) is None and p.tt("ghep") == "xong"); dat("Việc nó cần đã xong thì cho giao", p.giao("sua", "ma", "ghep", "tim-cho-sua", NN) is None)
dat("Quên chép nguyên nhân cho agent con thì bị chặn", "chép" in (p.giao("sua2", "ma", "ghep", "tim-cho-sua", "tìm giúp chỗ sai") or "")); dat("Tìm chỗ sửa mà không dựa vào việc đọc log nào thì bị chặn", p.giao("sua3", "ma", "khong", "tim-cho-sua", NN))
p.nop("goi", "nhat-ky/goi.log", KHONG.replace("VIEC: a", "VIEC: goi")); dat("Dựa vào một log không có lỗi để đi tìm chỗ sửa thì bị chặn", p.giao("sua4", "ma", "goi", "tim-cho-sua", "mọi mục đạt"))
for ten, a in {"agent lạ": ("x", G, "khong", "general-purpose"), "đọc tệp ngoài nhat-ky": ("x", "ghi-chu-rieng.txt"), "đường dẫn leo ra ngoài": ("x", "nhat-ky/../ghi-chu-rieng.txt"), "đường dẫn tuyệt đối": ("x", "C:/Windows/win.ini"), "giao cả thư mục": ("x", "nhat-ky"), "tệp không có thật": ("x", "nhat-ky/ma.log")}.items(): dat(f"Chặn: {ten}", Phien().giao(*a))
q = Phien(); dat("Chặn: prompt không có dòng đầu", q.goi("PreToolUse", tool_name="Agent", tool_input={"subagent_type": "doc-log", "prompt": "đọc log giúp"})); dat("Chặn: đổi agent con sang mô hình khác", q.goi("PreToolUse", tool_name="Agent", tool_input={"subagent_type": "doc-log", "model": "opus", "prompt": f"VIEC=a CAN=khong TEP={G}\n"})); dat("Chặn: agent con giao tiếp cho agent khác", q.giao("a", G, agent_id="b", agent_type="doc-log"))
q = Phien(); [shutil.copy(q.g / G, q.g / f"nhat-ky/b{i}.log") for i in range(6)]; dat("Không quá bốn agent con cùng lúc", [bool(q.giao(f"b{i}", f"nhat-ky/b{i}.log")) for i in range(6)] == [False] * 4 + [True] * 2)
q = Phien()
with cf.ThreadPoolExecutor(8) as ex: r = list(ex.map(lambda i: q.giao(f"v{i}", G), range(8)))
dat("Tám lệnh giao cùng một log ập tới cùng lúc: đúng một lệnh được chạy", r.count(None) == 1, r)

# 3. Báo cáo
def tra(b, ten="ghep.log", lan=1, nop="nop"): q = Phien(); q.giao("a", f"nhat-ky/{ten}"); r = [getattr(q, nop)("a", f"nhat-ky/{ten}", b) for _ in range(lan)]; return r[-1], q
for ten, b in {"thêm lời dẫn": "Đây là kết quả:\n" + bao("ghep.log"), "thiếu dòng": bao("ghep.log").rsplit("\n", 1)[0], "sai thứ tự": "\n".join(reversed(bao("ghep.log").splitlines())), "trường trống": bao("ghep.log").replace("HAU_QUA: các cảnh sau không nối được", "HAU_QUA: "), "kết luận lạ": bao("ghep.log", kl="chac_la_loi"), "có lỗi mà không trích dòng": KHONG.replace("khong_loi", "loi"), "không lỗi mà vẫn trích dòng": bao("ghep.log", kl="khong_loi"), "bịa nội dung dòng": bao("ghep.log", chu="[00:00.000] ERROR bịa ra"), "sai số dòng": bao("ghep.log", so=5, chu=LOG["ghep.log"][DAP_AN["log"]["ghep.log"] - 1]), "số dòng quá tệp": bao("ghep.log", so=5, chu="x").replace(": 5:", ": 99999:"), "dài lê thê": bao("ghep.log").replace(NN, "a" * 400), "không nói gì": ""}.items(): dat(f"Trả lại báo cáo: {ten}", tra(b)[0])
dat("Sai số dòng thì được chỉ đúng dòng", f"dòng {DAP_AN['log']['ghep.log']}" in tra(bao("ghep.log", so=5, chu=LOG["ghep.log"][DAP_AN["log"]["ghep.log"] - 1]))[0]); dat("Log sạch: kết luận khong_loi được nhận", tra(KHONG, "sach.log")[0] is None)
r, q = tra("bậy", lan=3); dat("Sai lần thứ ba thì thôi, ghi là hỏng, không quay vòng mãi", r is None and q.tt("a") == "hong"); dat("Agent chính được báo là đừng tin việc hỏng", "KHÔNG đạt" in q.xong("a", G)); dat("Việc cần kết quả hỏng thì không được giao", q.giao("b", "ma", "a", "tim-cho-sua", NN)); dat("Việc hỏng thì được giao lại", q.giao("a", G) is None)
r, q = tra("bậy"); dat("Trả lại xong, nộp đúng thì được nhận", q.nop("a", G, bao("ghep.log")) is None and q.tt("a") == "xong" and "đúng khuôn" in q.xong("a", G))
r, q = tra("bậy", nop="nop_tay"); dat("Báo cáo nộp qua SubagentHandback cũng bị kiểm như vậy", r and q.nop_tay("a", G, bao("ghep.log")) is None and q.tt("a") == "xong")
q = Phien(); q.giao("a", G); q.nop("a", G, KHONG.replace("khong_loi", "khong_ro")); dat("Lần đầu không rõ nguyên nhân thì được giao đọc lại", q.giao("a2", G) is None)
q = Phien(); q.giao("a", G); dat("Agent con dừng mà chưa nộp gì: ghi là hỏng", "KHÔNG đạt" in q.xong("a", G) and q.tt("a") == "hong"); q = Phien(); q.giao("a", G); dat("Agent con chạy nền thì không bị ghi nhầm là hỏng", "chạy nền" in q.xong("a", G, "async_launched") and q.tt("a") == "dang_chay")
for ten, b, ok in (("đúng", SUA, True), ("dòng mã đặt trong dấu nháy, gạch chéo kiểu Windows", SUA.replace("ma/ghep.py", "ma\\ghep.py").replace("    return int(giay) * FPS", "`    return int(giay) * FPS`"), True), ("bịa dòng mã", SUA.replace("int(giay)", "round(giay)"), False), ("tệp ngoài ma/", SUA.replace("ma/ghep.py", "ma/../ghi-chu-rieng.py"), False), ("không tìm ra", "VIEC: s\nCHO_SUA: khong\nVI_SAO: khong\nCACH_SUA: khong", True)):
    q = Phien(); q.giao("a", G); q.nop("a", G, bao("ghep.log")); q.giao("s", "ma", "a", "tim-cho-sua", NN); dat(f"Chỗ cần sửa, {ten}: {'nhận' if ok else 'trả lại'}", (q.nop("s", "ma", b, "a", "tim-cho-sua") is None) == ok)

# Hai agent cùng loại chạy song song: báo cáo phải về đúng việc của nó
q = Phien(); q.giao("a", G); q.giao("b", "nhat-ky/giong.log"); q.doc("doc-log", G, ai="1"); q.doc("doc-log", "nhat-ky/giong.log", ai="2"); BG = bao("giong.log").replace("VIEC: a", "VIEC: b")
dat("Agent đã đọc log này thì không đọc sang log của agent kia", q.doc("doc-log", "nhat-ky/giong.log", ai="1") == "deny")
dat("Nộp dưới tên việc của agent kia thì bị trả lại", "VIEC phải là a" in (q.nop("1", G, BG) or "") and q.tt("b") == "dang_chay"); dat("Mỗi báo cáo về đúng việc của nó dù về ngược thứ tự", q.nop("2", G, BG) is None and q.nop("1", G, bao("ghep.log")) is None and (q.tt("a"), q.tt("b")) == ("xong", "xong"))
q = Phien(); q.giao("a", G); q.giao("b", "nhat-ky/giong.log"); r = [q.nop("9", G, "không ghi mã việc", doc=False) for _ in range(3)]; dat("Hai việc đang chạy mà báo cáo không ghi mã: trả lại hai lần rồi thôi, không gán bừa cho việc nào", all(r[:2]) and r[2] is None and (q.tt("a"), q.tt("b")) == ("dang_chay",) * 2)

# 4. Agent con chỉ đọc phần được giao
q = Phien(); q.giao("a", G); dat("doc-log đọc được log được giao", q.doc("doc-log", str(q.g / G)) is None and q.doc("doc-log", G, "Grep") is None)
for noi, tool in (("nhat-ky/giong.log", "Read"), ("ghi-chu-rieng.txt", "Read"), ("ma/ghep.py", "Read"), ("C:/Windows/win.ini", "Read"), ("nhat-ky", "Grep"), (None, "Grep"), ("nhat-ky/../ghi-chu-rieng.txt", "Read")): dat(f"doc-log không được {tool} {noi or 'cả dự án'}", q.doc("doc-log", noi, tool) == "deny")
q.nop("a", G, bao("ghep.log")); dat("Xong việc rồi thì hết quyền đọc", q.doc("doc-log", G) == "deny"); q.giao("s", "ma", "a", "tim-cho-sua", NN); dat("tim-cho-sua đọc được ma/, không đọc được log", q.doc("tim-cho-sua", "ma/ghep.py", ai="s") is None and q.doc("tim-cho-sua", G, ai="s") == "deny")
dat("Agent chính không bị hạn chế đọc", q.goi("PreToolUse", tool_name="Read", tool_input={"file_path": G}) == {})

# 5. Lỗi do vòng soát độc lập 2 chỉ ra
q = Phien(); q.giao("a", G); dat("Cùng một log viết khác đi thì vẫn là đọc trùng", all(q.giao(f"b{i}", t) for i, t in enumerate(["nhat-ky/./ghep.log", "nhat-ky/../nhat-ky/ghep.log", *(["nhat-ky/GHEP.log"] if os.name == "nt" else [])])))
dat("Lời giao nhắc tới log đang được đọc mà không khai CAN thì bị chặn", "CAN=a" in (q.giao("c", "nhat-ky/giong.log", them="đối chiếu với kết quả của ghep.log") or "")); dat("Không nhắc gì tới việc khác thì được chạy cùng lúc", q.giao("c", "nhat-ky/giong.log", them="đọc log lồng tiếng") is None)
q = Phien(); q.giao("a", G); dat("Báo cáo đúng khuôn nhưng agent chưa mở tệp lần nào thì bị trả lại", "chưa mở" in (q.nop("a", G, bao("ghep.log"), doc=False) or "")); dat("Mở tệp rồi nộp lại thì được nhận", q.nop("a", G, bao("ghep.log")) is None)
q = Phien(); q.giao("a", G); q.bat("7"); q.giao("b", "nhat-ky/giong.log"); dat("Agent bật lên khi chỉ có một việc chờ thì gắn ngay với việc đó, không đọc được log của việc giao sau", q.doc("doc-log", "nhat-ky/giong.log", ai="7") == "deny" and q.doc("doc-log", G, ai="7") is None)
q = Phien(); q.giao("a", "nhat-ky/sach.log"); q.nop("a", "nhat-ky/sach.log", KHONG); dat("Báo cáo không trích dòng nào thì host nói rõ là chưa kiểm được nội dung", "không trích dòng nào" in q.xong("a", "nhat-ky/sach.log") and "có thật" not in q.xong("a", "nhat-ky/sach.log"))
q = Phien(); q.giao("a", G); dat("Agent con bị lỗi giữa chừng: ghi là hỏng, giao lại được", "KHÔNG đạt" in q.xong("a", G, sk="PostToolUseFailure") and q.tt("a") == "hong" and q.giao("a", G) is None)
q = Phien(); (q.g / G).write_bytes(b"dau\x0btien\r\n\xff hong\n\n`cuoi`\n"); q.giao("a", G); B = lambda so, c: f"VIEC: a\nKET_LUAN: loi\nDONG_GOC: {so}: {c}\nNGUYEN_NHAN: x\nHAU_QUA: y"
dat("Log có byte lạ, ký tự xuống dòng lạ: hook không chết, số dòng vẫn khớp với tool Read", "dòng 2" in (q.nop("a", G, B(3, "\ufffd hong")) or "")); dat("Trích một dòng trống thì bị trả lại", "trống" in (q.nop("a", G, B(3, "``")) or "")); dat("Dòng thật có dấu nháy ngược thì chép nguyên văn vẫn được nhận", q.nop("a", G, B(4, "`cuoi`")) is None)
C = json.loads((O / "du-an/.claude/settings.json").read_text(encoding="utf-8"))["hooks"]; dat("Cấu hình gọi hook ở đủ năm sự kiện, chốt trước khi chạy mà hỏng thì chặn", set(C) == {"PreToolUse", "SubagentStart", "SubagentStop", "PostToolUse", "PostToolUseFailure"} and C["PreToolUse"][0]["hooks"][0]["onFailure"] == "block")

# 6. Lỗi do vòng soát độc lập 3 chỉ ra
q = Phien(); q.giao("a", "nhat-ky/sach.log"); q.doc("doc-log", "nhat-ky/sach.log", ai="a"); q.doc_xong("a", {"type": "text", "file": {"content": ""}}); q.doc_xong("a", {"mode": "files_with_matches", "numFiles": 0, "filenames": []}, "Grep"); q.doc_xong("a", "No matches found", "Grep")
dat("Đọc ra rỗng, tìm không ra gì hay đọc lỗi thì chưa tính là đã mở tệp", "chưa mở" in (q.nop("a", "nhat-ky/sach.log", KHONG, doc=False) or "")); q.doc_xong("a", {"mode": "content", "numFiles": 0, "content": "1:x", "numLines": 1}, "Grep"); dat("Tìm ra dòng thật thì tính", q.nop("a", "nhat-ky/sach.log", KHONG, doc=False) is None)
q = Phien(); q.giao("a", G); q.nop("a", G, bao("ghep.log")); q.giao("s", "ma", "a", "tim-cho-sua", NN); q.giao("s2", "ma", "a", "tim-cho-sua", NN); dat("Hai tim-cho-sua chạy song song: báo cáo đúng của cả hai được nhận", [q.nop(i, "ma", SUA.replace("VIEC: s", f"VIEC: {i}"), "a", "tim-cho-sua") for i in ("s", "s2")] == [None, None])
dat("Agent con chép luôn dấu VIEC= thì vẫn nhận", tra(bao("ghep.log").replace("VIEC: a", "VIEC=a"))[0] is None)
q = Phien(); shutil.copy(q.g / G, q.g / "nhat-ky/dong-ghep.log"); shutil.copy(q.g / G, q.g / "nhat-ky/ghep.log.1"); q.giao("a", G); dat("Tên log này nằm trong tên log kia thì không bị coi là phụ thuộc", q.giao("b", "nhat-ky/dong-ghep.log", them="đọc dong-ghep.log") is None and q.giao("c", "nhat-ky/ghep.log.1", them="đọc ghep.log.1") is None)
q = Phien(); q.giao("a", G, them="đối chiếu với giong.log"); dat("Việc giao trước nhắc tới log của việc giao sau thì việc sau phải chờ", "không độc lập" in (q.giao("b", "nhat-ky/giong.log") or ""))
q = Phien(); q.giao("a", G); q.nop("a", G, "Kết quả:\n" + KHONG.replace("khong_loi", "khong_ro")); dat("Báo cáo khong_ro đang bị trả lại thì chưa được giao log đó cho agent khác", q.giao("b", G) is not None)
q = Phien(); q.giao("a", G); q.nop("a", G, bao("ghep.log")); q.giao("s", "ma", "a", "tim-cho-sua", NN); dat("Nêu tệp mà không nêu dòng thì bị trả lại", "số dòng" in (q.nop("s", "ma", "VIEC: s\nCHO_SUA: ma/ghep.py:khong\nVI_SAO: x\nCACH_SUA: y", "a", "tim-cho-sua") or ""))
print(f"{sum(diem)}/{len(diem)} mục đạt"); sys.exit(not all(diem))
