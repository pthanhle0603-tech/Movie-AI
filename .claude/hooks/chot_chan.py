"""Chốt chặn tự động: Claude Code gọi file này trước mỗi lệnh và mỗi lần đọc, ghi file. Khai báo ở .claude/settings.json.

Chặn hẳn: đọc hay in .env; gọi thẳng API trả tiền; sửa tay sổ duyệt (trang-thai.json), sổ chi phí (chi-phi.csv) và vua-duyet.json.
Hỏi người dùng: mọi lệnh có --dong-y-chi (tiêu tiền), dù là script nào; ghi một điểm duyệt mà tin nhắn mới nhất của người dùng không nói rõ.
Thà chặn nhầm: lệnh chỉ nhắc tên máy chủ API, hoặc vừa nhắc sổ vừa ghi một tệp khác, cũng bị chặn.
Đây là lưới đỡ cho sơ suất, không phải tường chắn: mã giấu trong một file rồi chạy file đó thì chốt không thấy.
"""
import json, re, sys
from pathlib import Path

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
GHI = Path(__file__).resolve().parents[2] / ".cong-cu/tam/vua-duyet.json"

ENV = re.compile(r"(?<![\w*])\.(?:env(?:\.\w+)?(?![\w-])|en?[*?\[])", re.I)                    # kể cả .en*
API = re.compile(r"\bapi[\w.-]*\.(?:runwayml\.com|elevenlabs\.io|openai\.com|klingai\.com)", re.I)
TIEU = re.compile(r"--dong-y-chi\b|\b(?:runway|tao_video|tao_anh|tao_giong)\b.*?\s--d(?:o[\w-]*)?(?=[\s=]|$)", re.S)        # argparse nhận cả tên viết tắt
DUYET = re.compile(r"trang_thai(?:\.py)?[\"']?([^\n;&|]*?)\bduyet\b(?!-)[\"']?\s*[\"']?(\w*)")
SO = re.compile(r"trang-thai\.json|chi-phi\.csv|vua-duyet\.json", re.I)
GHI_FILE = re.compile(r"\bsed\b[^|;]*\s(?:-\w*i|--in-place)|\bperl\s+-\w*i|\bgit\s+(?:checkout|restore)\b|\btruncate\b|\bunlink\b|os\.(?:remove|rename|replace)|(?<![2=-])>{1,2}(?!\s*(?:&|/dev/null))|\btee\b|Set-Content|Clear-Content|Add-Content|Out-File|write_text|write_bytes|ghi_json|open\([^)]*[\"'](?:[wax]|r\+)|\b(?:rm|mv|cp|del|move|Remove-Item|Move-Item|Copy-Item|Rename-Item|New-Item|Tee-Object|Export-Csv)\b|WriteAll|AppendAll|-OutFile\b|\bcurl\b.*\s(?:-\w*o|--output)\b|shutil\.", re.I)
DIEM = {"1": r"kịch bản", "2": r"\bảnh|hình|chi phí", "3": r"bản dựng|bản cuối|bản hoàn chỉnh|cả phim", "thu": r"cảnh thử|làm thử"}
CHUA = re.compile(r"\b(?:chưa|không|ko|chẳng|chả|khoan|đừng|chờ|từ chối|hủy|nếu|khi nào|sẽ|mai|lát nữa|tối nay|xong)\b(?:\s+\w+){0,6}\s+duyệt\b|\bduyệt\s+lại\b|\bduyệt\b.*\b(?:chưa|không|nếu|điều kiện)\b|^\s*trừ\b|\b(?:thì|vẫn)\s+chưa\b")


def vua_duyet(loi):
    """(các điểm, các tập) người dùng nói rõ là duyệt. Chữ chỉ điểm phải nằm sau chữ "duyệt", trong cùng vế câu.
    Câu hỏi, lời từ chối, lời hẹn và điều kiện thì không tính. Tập chỉ nhắc trong vế không duyệt thì bỏ ra.
    Nghi ngờ thì coi như chưa duyệt: người dùng chỉ bị hỏi thêm một lần."""
    loi, diem, tap, bo = loi.lower(), set(), set(), set()
    for ve in re.findall(r"[^,.;:!?\n]+\??", loi):
        m = re.search(r"\bduyệt\b(.*)", ve)
        so = {int(n) for n in re.findall(r"tập\s+(\d+)", ve)}
        if ve.endswith("?") or CHUA.search(ve): bo |= so; continue
        tap |= so
        if m: diem |= {d for d, mau in DIEM.items() if re.search(mau, m[1])}
    if bo and not tap - bo: return [], []                                       # chỉ nhắc tập trong vế không duyệt: không được hiểu thành duyệt mọi tập
    return (sorted(diem), sorted(tap - bo)) if diem else ([], [])


def xet(cong_cu, vao, duoc=((), ())):
    """Trả về None (cho qua) hoặc ("deny" | "ask", lý do)."""
    lenh = vao.get("command")
    if lenh is None:                                                              # công cụ đọc, ghi, tìm file
        duong = [str(vao.get(k) or "") for k in ("file_path", "path", "glob", "notebook_path")]
        if any(re.search(r"(^|[\\/*{,])\.(env($|[.*?\[,}])|en?[*?\[])", d, re.I) for d in duong):
            return "deny", "File .env chứa khóa bí mật, không được đọc hay ghi qua Claude. Người dùng tự mở file đó."
        if cong_cu in ("Write", "Edit", "MultiEdit", "NotebookEdit") and SO.search(duong[0] + " " + duong[3]):
            return "deny", "Sổ duyệt và sổ chi phí chỉ đổi bằng script (trang_thai.py, runway.py), không sửa tay."
        return None
    lenh = re.sub(r"\\\r?\n", " ", lenh)                                          # nối lại lệnh xuống dòng bằng dấu \
    for doan in re.split(r"&&|\|\||[;\n]|(?<![>&])&(?![>&\d])", lenh):
        if ENV.search(doan) and not re.match(r"\s*(ls|test|git\s+(check-ignore|ls-files|status))\b[^|<>$`]*$", doan):
            return "deny", "Lệnh này đụng tới .env, nơi chứa khóa bí mật. Script tự đọc khóa khi cần, không cần mở file."
        if SO.search(doan) and GHI_FILE.search(doan):
            return "deny", "Sổ duyệt và sổ chi phí chỉ đổi bằng script (trang_thai.py, runway.py), không sửa tay."
    if API.search(lenh):
        return "deny", "Không gọi thẳng API trả tiền. Dùng cong-cu/runway.py để có dự toán, hạn mức và sổ chi phí."
    if TIEU.search(lenh):
        return "ask", "Lệnh này TIÊU TIỀN THẬT qua API. Chỉ đồng ý nếu bạn đã xem dự toán và chấp nhận con số sau --dong-y-chi."
    for tap, diem in DUYET.findall(lenh):
        tap = tap.strip(" \"'")
        if diem not in duoc[0] or duoc[1] and not (tap.isdigit() and int(tap) in duoc[1]):
            return "ask", f"Lệnh này ghi là BẠN ĐÃ DUYỆT điểm {diem} của tập {tap}. Chỉ đồng ý nếu đúng là bạn duyệt."
    return None


def doc_duoc(phien):
    try:
        d = json.loads(GHI.read_text(encoding="utf-8"))
        return (d["diem"], d["tap"]) if d["phien"] == phien else ((), ())
    except (OSError, ValueError, KeyError):
        return (), ()


def nho():
    """Nhớ điểm người dùng vừa duyệt; không lưu nội dung tin nhắn. Lỗi thì quên đi (lúc ghi duyệt sẽ hỏi lại), không chặn tin nhắn."""
    try:
        v = json.load(sys.stdin)
        diem, tap = vua_duyet(v.get("prompt", ""))
        GHI.parent.mkdir(parents=True, exist_ok=True)
        GHI.write_text(json.dumps({"phien": v.get("session_id", ""), "diem": diem, "tap": tap}), encoding="utf-8")
    except Exception:
        GHI.unlink(missing_ok=True)


def main():
    v = json.load(sys.stdin)
    phien = v.get("session_id", "")
    if kq := xet(v.get("tool_name", ""), v.get("tool_input") or {}, doc_duoc(phien)):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": kq[0],
                                                 "permissionDecisionReason": "Chốt chặn xưởng phim: " + kq[1]}}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        nho() if sys.argv[1:] == ["nho"] else main()
    except Exception as e:                                                        # chốt hỏng thì chặn, không cho qua
        print(f"Chốt chặn của xưởng phim bị lỗi: {e!r}", file=sys.stderr)
        sys.exit(2)
