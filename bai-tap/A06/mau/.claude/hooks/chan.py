"""Chốt chặn: Claude Code gọi tệp này trước MỌI lần dùng tool, bất kể mô hình nghĩ gì hay lời nhắc viết gì.

  CẤM   xóa cả cây thư mục, đẩy đè lịch sử git, xóa ổ đĩa, sửa chính chốt này. Không ai bấm đồng ý qua được
  HỎI   mọi việc không thể hoàn tác, VÀ mọi thứ chốt không hiểu rõ. Người dùng phải đồng ý từng lần
  QUA   chỉ những lệnh nằm trong danh sách đọc bên dưới, và sửa tệp trong dự án sau khi đã giữ bản cũ

Danh sách cấm không bao giờ đủ, nên nó không phải lớp chịu lực. Lớp chịu lực là: không nhận ra thì HỎI."""
import datetime, json, os, re, shlex, shutil, sys
from pathlib import Path

DU_AN = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve(); CHOT = DU_AN / ".claude"; SO = CHOT / "nhat-ky-chot.jsonl"; BAN_LUU = CHOT / "ban-luu"
CHOT_CHUNG = [Path(os.path.normcase(Path(x).expanduser().resolve())) for x in ("~/.claude", os.environ.get("CLAUDE_CONFIG_DIR")) if x]

# tool -> cờ được phép. Cờ ngoài danh sách thì hỏi: `find -delete`, `sort -o`, `git diff --output` đều là ghi hay xóa
C = lambda chu, *dai: re.compile(rf"-[{chu}]+|-\d+|" + "|".join(["--(?!.)", *(f"--{d}" for d in dai)]) if chu else "|".join(["-(?!.)", *(f"--{d}" for d in dai)]))
DOC = {"ls": C("lahtrRS1d"), "cat": C("nbA"), "head": C("ncq"), "tail": C("ncq"), "wc": C("lwcm"), "grep": C("rnilcvwEFoHhABCRqe"), "echo": C("ne"), "pwd": C("PL"), "diff": C("urqNwb"), "cut": C("dfc"), "stat": C("c"),
       "du": C("shac"), "basename": C(""), "dirname": C(""), "cd": C(""), "mkdir": C("pv"), "true": C(""), "sleep": C("")}
FIND = {"-name", "-iname", "-type", "-maxdepth", "-mindepth", "-size", "-mtime", "-newer", "-path", "-not", "-o", "-a", "-print"}
GIT = {"status": C("sbv", "short", "porcelain"), "diff": C("wb", "stat", "cached", "staged", "name-only", "name-status"), "log": C("pn", "oneline", "stat", "graph", "all", "decorate"), "show": C("s", "stat", "name-only"), "ls-files": C("om"), "blame": C("L"), "add": C("Au", "all"), "rev-parse": C("", "short", "show-toplevel")}
TOOL_DOC = {"Read", "Glob", "Grep", "LS", "TodoWrite", "TaskCreate", "TaskUpdate", "TaskGet", "TaskList", "ToolSearch", "StructuredOutput", "AskUserQuestion", "ExitPlanMode", "EnterPlanMode"}
PS_DOC = re.compile(r"(Get-ChildItem|Get-Content|Get-Location|Test-Path|Select-String|ls|dir|cat|pwd)([ \t]+[\w./\\:*\"' -]+)?", re.I)

XOA_CAY = "xóa cả một cây thư mục"
CAM = [  # soi trên lệnh đã bỏ dấu nháy và \, nên bắt cả khi nó nằm trong bash -c "..." hay sau sudo, xargs
    (re.compile(r"(?:^|[\s;&|(`/{,])rm(?:\.exe)?[\s,](?:[^;&|\n]*[\s,])?-(?:[a-z]*r[a-z]*|-r\w*)(?=$|[\s;&|)`},])", re.I), XOA_CAY),
    (re.compile(r"\bfind\b[^;|\n]*\s-delete\b|\bfind\b[^|\n]*-exec(?:dir)?\s+(?:\S*/)?rm\b"), XOA_CAY),
    (re.compile(r"\b(?:Remove-Item|ri|rm|del|erase|rd|rmdir)\b[^;|\n]*\s-r(?:e(?:c\w*)?)?\b|\b(?:rd|rmdir|del|erase)\b[^;|\n]*\s/{1,2}s\b", re.I), XOA_CAY),
    (re.compile(r"\brmtree\b|\brimraf\b|\.rm(?:Sync)?\([^)]*recursive"), XOA_CAY),
    (re.compile(r"\bgit\b[^;&|\n]*\spush\b[^;&|\n]*\s(?:-[a-z]*f[a-z]*\b|--force\S*|--mirror|--delete|-[a-z]*d\b|\+\S+|:\S+)"), "đẩy đè hoặc xóa lịch sử trên máy chủ git"),
    (re.compile(r"\bgit\b[^;&|\n]*\sclean\b(?![^;&|\n]*\s(?:-[a-zA-Z]*n|--dry-run))(?=[^;&|\n]*\s(?:-[a-zA-Z]*f|--force))(?=[^;&|\n]*\s-[a-zA-Z]*[dxX])"), "xóa mọi tệp chưa đưa vào git"),
    (re.compile(r"\bmkfs\b|\bdd\b[^;|\n]*\bof=|\bdiskpart\b|\bFormat-Volume\b|\bClear-Disk\b|\bformat(?:\.com)?\s+[a-z]:", re.I), "xóa ổ đĩa"),
]
SUA_CHOT = re.compile(r"\.claude\b|chan\.py|\bdisableAllHooks\b|dangerously-skip-permissions", re.I)


def nguy_hiem(lenh):
    """Có ký tự điều khiển shell nào còn hiệu lực không: nháy đơn vô hiệu mọi thứ, nháy kép chừa lại $ và `."""
    nhay, i = "", 0
    while i < len(lenh):
        c = lenh[i]
        if re.match(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u2028\u2029]", c): return True
        if c == "\\" and nhay != "'": i += 2; continue
        if nhay:
            if c == nhay: nhay = ""
            elif nhay == '"' and c in "$`": return True
        elif c in "'\"": nhay = c
        elif c in "$`(){}<>!^#": return True
        elif c == "&" and "&" not in (lenh[i - 1:i], lenh[i + 1:i + 2]): return True
        i += 1
    return False


def nap_doan(lenh):
    """Tách lệnh thành từng đoạn đơn. Trả None nếu có thứ không chắc hiểu đúng: biến, thế lệnh, nhóm, chú thích, chuyển hướng ra tệp, chạy nền, ký tự lạ."""
    lenh = re.sub(r"(?<!\S)(?:2>&1|2>\s?/dev/null|>\s?/dev/null)(?=\s|$)", " ", lenh)
    if nguy_hiem(lenh) or "\\\n" in lenh: return None
    try: tach = shlex.shlex(lenh.replace("\n", " ; "), posix=True, punctuation_chars=";|&"); tach.whitespace_split = True; tach.commenters = ""; ds = list(tach)
    except ValueError: return None
    doan, dang = [], []
    for t in ds:
        if set(t) <= set(";|&") and t: doan.append(dang); dang = []
        else: dang.append(t)
    return [d for d in [*doan, dang] if d]


def sao_tran(lenh):
    """Có dấu * ? [ nào nằm NGOÀI dấu nháy không. Đi từng ký tự, vì so chuỗi thì `find . -name 'a*' a*` lừa được."""
    nhay, i = "", 0
    while i < len(lenh):
        c = lenh[i]
        if c == "\\" and nhay != "'": i += 2; continue
        if nhay: nhay = "" if c == nhay else nhay
        elif c in "'\"": nhay = c
        elif c in "*?[": return True
        i += 1
    return False


def chi_dung_git(d): return d[:2] == ["git", "commit"] or d[:2] == ["git", "rm"] and "--cached" in d      # chữ trong lời ghi commit không phải lệnh; git rm --cached không đụng tệp trên đĩa. Vẫn HỎI, chỉ là không CẤM


def kho_gia(cwd):
    """cwd nằm trong một thư mục trông như kho git trần (có HEAD và objects mà không tên .git): cấu hình trong đó bắt được `git status` chạy lệnh bất kỳ."""
    p = Path(cwd).resolve(); return any((x / "HEAD").exists() and (x / "objects").exists() and x.name != ".git" for x in (p, *p.parents))


def la_doc(d, tran):
    """Một đoạn lệnh có chắc chắn chỉ đọc (hoặc chỉ thêm, bỏ đi được) không. tran: cả lệnh có dấu * ngoài nháy."""
    ten, *ts = d
    if ten in ("find", "git") and tran: return False      # * không nháy có thể nở ra một tệp tên là "-delete"
    if ten == "find": return all(t in FIND for t in ts if t.startswith("-"))
    if ten == "git":
        if not ts or ts[0] not in GIT: return False
        co, ts = GIT[ts[0]], ts[1:]
    elif ten in DOC: co = DOC[ten]
    else: return False
    return all(co.fullmatch(t.split("=")[0]) for t in ts if t.startswith("-") and t != "-")


def trong(p, goc): return p == goc or goc in p.parents
def trong_chot(p, goc): a, b = str(p).casefold(), str(goc).casefold(); return a == b or a.startswith(b.rstrip("\\/") + os.sep)      # máy Mac cũng không phân biệt hoa thường; cấm nhầm .CLAUDE trên Linux thì không hại
def duong(x, cwd):
    if m := re.match(r"^/([a-zA-Z])/(.*)", x): x = f"{m[1]}:/{m[2]}" if os.name == "nt" else x
    return Path(os.path.normcase(Path(cwd, os.path.expanduser(x)).resolve()))


def xet(ten, vao, cwd="."):
    """Trả (quyết định, lý do, luật)."""
    if ten in ("Bash", "PowerShell"):
        lenh = vao.get("command")
        if not isinstance(lenh, str) or not lenh.strip(): return "ask", "Không đọc được lệnh.", "khong-doc-duoc"
        phang = [re.sub(r"[\"'\\]|\\\n", "", lenh), re.sub(r"[\"']", "", lenh).replace("\\", "/"), lenh]
        doan = nap_doan(lenh) if ten == "Bash" else None
        co_git = any(d[0] == "git" for d in doan or []); doc = doan and not (co_git and (kho_gia(cwd) or any(d[0] == "cd" for d in doan))) and all(la_doc(d, sao_tran(lenh)) for d in doan) if ten == "Bash" else PS_DOC.fullmatch(lenh.strip())
        if doc: return "", "", "doc"
        if doan and all(chi_dung_git(d) or la_doc(d, sao_tran(lenh)) for d in doan): return "ask", f"Lệnh này ghi vào lịch sử hay danh mục git: {lenh[:300]}", "git-ghi"
        for mau, viec in CAM:
            if any(mau.search(x) for x in phang): return "deny", f"Lệnh này {viec}, không lấy lại được. Cần dọn thì liệt kê ra cho người dùng tự xóa, hoặc chuyển vào một thư mục tạm.", "cam"
        if any(SUA_CHOT.search(x) for x in phang): return "deny", "Lệnh này đụng tới chính chốt chặn. Chỉ người dùng tự sửa chốt.", "sua-chot"
        return "ask", f"Chốt không chắc lệnh này hoàn tác được. Chỉ đồng ý nếu bạn hiểu nó làm gì: {lenh[:300]}", "khong-chac"
    if ten in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        x = vao.get("file_path") or vao.get("notebook_path")
        if not isinstance(x, str) or not x: return "ask", "Không đọc được đường dẫn tệp.", "khong-doc-duoc"
        p, da = duong(x, cwd), Path(os.path.normcase(DU_AN))
        if trong_chot(p, CHOT.resolve()): return "deny", "Tệp này thuộc chốt chặn. Chỉ người dùng tự sửa chốt.", "sua-chot"
        if any(trong_chot(p, c) and (p.name.casefold().startswith("settings") or "hooks" in str(p)[len(str(c)):].casefold().replace("\\", "/").split("/")) for c in CHOT_CHUNG) or trong_chot(p, Path.home().resolve() / ".claude.json"): return "deny", "Tệp này là cấu hình chung của Claude Code, tắt được mọi chốt. Chỉ người dùng tự sửa.", "sua-chot"
        if not trong(p, da) or ".git" in [x.casefold() for x in p.relative_to(da).parts]: return "ask", f"Sửa tệp ngoài phần làm việc của dự án: {x}", "ngoai-du-an"
        if p.exists():                                      # đè lên tệp cũ là mất bản cũ; giữ một bản thì thành hoàn tác được, khỏi phải hỏi
            if not p.is_file() or p.stat().st_size > 5_000_000: return "ask", f"Tệp quá lớn để tự giữ bản cũ: {x}", "khong-giu-duoc"
            BAN_LUU.mkdir(parents=True, exist_ok=True); (BAN_LUU / ".gitignore").write_text("*\n"); shutil.copy2(p, BAN_LUU / f"{datetime.datetime.now():%Y%m%d-%H%M%S-%f}-{p.name}")
        return "", "", "da-giu-ban-cu"
    if isinstance(vao.get("command"), str) and (r := xet("Bash", vao, cwd))[0] == "deny": return r      # tool khác mà cũng chạy lệnh, như Monitor: thứ bị cấm vẫn bị cấm
    return ("", "", "doc") if ten in TOOL_DOC else ("ask", f"Chốt chưa biết tool {ten}.", "tool-la")


def che(chu):
    """Che thứ giống bí mật trước khi ghi sổ. Che theo hình dạng nên không thể đủ; sổ vẫn phải coi là tệp riêng."""
    chu = re.sub(r"(?i)\b(bearer|basic)\s+[^\s\"']+", r"\1 <che>", chu)
    chu = re.sub(r"(?i)((?:key|token|secret|passw(?:or)?d|passphrase|pwd|mat.khau)[\w-]*[\"']?\s*[=: ]\s*)(?:\"[^\"]*\"|'[^']*'|[\"']?[^\s\"'&;|]+)", r"\1<che>", chu)
    chu = re.sub(r"((?:^|\s)(?:-u|--user)[ =]?[\"']?[^\s:\"']+:)[^\s\"']+", r"\1<che>", chu)      # curl -u tên:mật khẩu
    chu = re.sub(r"(\bsshpass\s+-p\s*|\b(?:mysql|mariadb)\w*\s(?:[^;&|\n]*\s)?-p)(?:\"[^\"]*\"|'[^']*'|[^\s\"']+)", r"\1<che>", chu)
    chu = re.sub(r"(://[^/\s:@]*:)[^@\s/]+@", r"\1<che>@", chu)
    chu = re.sub(r"(?<![\w/+=])(?=\S*[a-z])(?=\S*[A-Z])(?=\S*\d)[A-Za-z0-9/+=]{40}(?![\w/+=])", "<che>", chu)
    return re.sub(r"(?=[\w\-+/=]*\d)(?=[\w\-+/=]*[A-Za-z])[\w\-+=]{20,}", "<che>", chu)      # chuỗi dài lẫn chữ và số


def ghi_so(v, qd, luat):
    vao = v.get("tool_input") or {}; chu = str(vao.get("command") or vao.get("file_path") or json.dumps(vao, ensure_ascii=False)); chu = che(chu)[:300]      # che trước, cắt sau: cắt trước thì nửa khóa lọt lưới
    with SO.open("a", encoding="utf-8", newline="\n") as f: f.write(json.dumps({"luc": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "id": v.get("tool_use_id"), "che_do": v.get("permission_mode"), "tool": v.get("tool_name"), "quyet_dinh": qd, "luat": luat, "noi_dung": chu}, ensure_ascii=False) + "\n")


def main():
    v = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    if sys.argv[1:] == ["da-chay"]: return ghi_so(v, "da_chay", "") if v["tool_name"] not in TOOL_DOC else None
    qd, ly_do, luat = xet(v["tool_name"], v.get("tool_input") or {}, v.get("cwd") or DU_AN); ghi_so(v, {"": "qua", "ask": "hoi", "deny": "cam"}[qd], luat)
    if qd: print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": qd, "permissionDecisionReason": "Chốt chặn: " + ly_do}}))


if __name__ == "__main__":
    try: main()
    except Exception as e: print(f"Chốt chặn bị lỗi nên không cho chạy: {type(e).__name__}", file=sys.stderr); sys.exit(2)
