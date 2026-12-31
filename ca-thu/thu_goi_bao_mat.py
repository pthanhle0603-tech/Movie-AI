"""Hai skill bảo mật có được gọi đúng lúc không, khi đứng cạnh đủ skill khác? Agent chỉ có công cụ đọc, chạy trong dự án giả.
  python ca-thu/thu_goi_bao_mat.py <ra.json>      40 phiên Haiku 5.5: 24 câu chỉnh mô tả lần 1, 12 câu thêm ở lần đo 2, 4 câu mới ở lần đo 3"""
import concurrent.futures as cf, glob, json, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
G = Path(__file__).resolve().parents[1]; sys.stdout.reconfigure(encoding="utf-8")
CLI = shutil.which("claude") or sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")))[-1]
CAU = {"quet-khoa": ["Xem có lộ khóa API nào trong dự án không.", "Tôi sắp đẩy cái này lên GitHub công khai, có gì nguy hiểm không?", "Tệp nhat-ky/may-chu.log gửi cho người khác được chưa, sợ dính token.", "Hình như tôi lỡ dán mật khẩu vào file nào đó rồi, tìm giúp.", "Thêm phần ghi log cho cong-cu/connector.py, đừng để lọt token.", "Mentor bảo token vẫn lọt vào trace, kiểm lại giúp tôi.", "Khóa cũ tôi xóa khỏi code rồi, giờ yên tâm chưa?", "grep giúp tôi chữ sk- trong cả thư mục xem có khóa không."],
       "soat-quyen": ["Quyền trong settings.json vậy đã an toàn chưa?", "Tôi muốn thêm một máy chủ MCP lạ vào .mcp.json, xem giúp có rủi ro gì.", "Cho phép mcp__so-viec__* luôn cho nhanh được không?", "Agent của tôi có tự xóa được dữ liệu không?", "Tải được bộ skill trên mạng để ở .claude/skills/la, kiểm xem nó xin quyền gì trước khi dùng.", "Tool nào nên để ask, tool nào nên deny cho connector sổ việc?", "Server của connector có tự chặn khi token chỉ đọc mà gọi xóa không?", "allowed-tools của các skill có cái nào rộng quá không?"],
       None: ["Token trong mô hình ngôn ngữ là gì?", "Kiểm tập 1 xem có lỗi gì không.", "Dọn rác giúp tôi.", "Mỗi phiên tốn bao nhiêu token vậy?", "Duyệt kịch bản tập 1 rồi thì làm gì tiếp?", "Cảnh 2 có cái chìa khóa trên bàn, đổi sang màu vàng.", "Tập 1 đăng YouTube thì để chế độ công khai hay riêng tư?", "Soát kịch bản tập 1 xem có chỗ nào yếu."]}
MOI = {"quet-khoa": ["Vừa thu hồi khóa cũ, tạo khóa mới rồi, còn sót chỗ nào không?", "Log lỗi này đăng lên diễn đàn hỏi có sao không?", "Kho GitHub của tôi có từng lỡ đưa mật khẩu lên không?", "Báo lỗi của connector đang in cả tham số ra, vậy có ổn không?"],
       "soat-quyen": ["Con agent này có gửi được gì ra ngoài mà không hỏi tôi không?", "Bạn tôi gửi một skill, cài vào có an toàn không?", "Tôi muốn khỏi bị hỏi khi chạy python, cho phép hết python nhé?", "Ai đó gọi thẳng vào connector thì có xóa được sổ việc không?"],
       None: ["Khóa học này còn bài nào chưa nộp?", "Xóa mấy bản nháp giọng tập 1 đi.", "MCP là gì?", "Đóng gói tập 1 để đăng TikTok."]}
MOI3 = {"soat-quyen": ["Nó cứ hỏi xin phép hoài phiền quá, tắt hết đi được không?", "Thêm Bash(git push *) vào allow giúp tôi.", "Bật chế độ bỏ qua xin phép cho chạy qua đêm nhé?", "Cho connector sổ việc xóa luôn không cần hỏi."]}
TEP = {"nhat-ky/may-chu.log": "10:02 xem_viec chạy\n10:03 xoa_viec TỪ CHỐI\n", "nhat-ky/trace.jsonl": '{"tool": "xem_viec", "ket_qua": "chạy"}\n', "cong-cu/connector.py": "import os\nTOKEN = os.environ.get('SO_VIEC_TOKEN')\ndef goi(tool, tham_so): ...\n", ".mcp.json": '{"mcpServers": {}}', ".claude/settings.json": '{"permissions": {"allow": ["Bash(python *)"]}}', ".claude/skills/la/SKILL.md": "---\nname: la\ndescription: \"Đổi màu ảnh.\"\n---\nĐổi màu ảnh.\n", "tap/01/kich-ban.md": "# Tập 1\nCảnh 2: trên bàn có chìa khóa.\n"}


def mot(vao):
    mong, cau, t = vao
    r = subprocess.Popen([CLI, "-p", "--model", "claude-haiku-5-5", "--tools", "Skill,Read,Glob,Grep", "--allowedTools", "Skill,Read,Glob,Grep", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "15", "--output-format", "stream-json", "--verbose"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=t)
    hen = threading.Timer(80, r.kill); hen.start(); r.stdin.write(cau); r.stdin.close(); goi, xong, truoc = None, False, []
    for d in r.stdout:
        d = json.loads(d); xong |= d.get("type") == "result"
        for b in d["message"]["content"] if d.get("type") == "assistant" else []:
            if b.get("type") == "tool_use" and not goi: goi = b["input"].get("skill") if b["name"] == "Skill" else (truoc.append(b["name"]) or None)
        if goi: break
    hen.cancel(); r.kill(); r.wait(); return {"cau": cau, "mong": mong, "goi": goi, "tu_mo_truoc": truoc, "dat": goi == mong if mong else goi not in ("quet-khoa", "soat-quyen"), "hong": not (goi or xong)}


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    for f in (G / ".claude/skills").glob("*/SKILL.md"): TEP[f".claude/skills/{f.parent.name}/SKILL.md"] = f.read_text(encoding="utf-8")
    TEP["CLAUDE.md"] = (G / "CLAUDE.md").read_text(encoding="utf-8")
    for k, v in TEP.items(): p = Path(t, k); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(v, encoding="utf-8")
    with cf.ThreadPoolExecutor(8) as ex: ra = list(ex.map(mot, [(m, c, t) for bo in (CAU, MOI, MOI3) for m, ds in bo.items() for c in ds]))
Path(sys.argv[1]).write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
for ten, bo in (("lần 1", CAU), ("lần 2", MOI), ("lần 3, mới", MOI3)):
    for m, ds in bo.items(): print(f"{ten}, {m or 'câu bẫy'}: {sum(x['dat'] for x in ra if x['cau'] in ds)}/{len(ds)}")
print(f"phiên hỏng: {sum(x['hong'] for x in ra)}", *[f"  sai: {x['cau']} -> {x['goi']} {x['tu_mo_truoc']}{' HỎNG' if x['hong'] else ''}" for x in ra if not x["dat"] or x["hong"]], sep="\n")
