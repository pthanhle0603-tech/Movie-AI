"""Soát tệp quyền, chỉ đọc: python soat.py <thư mục hay tệp...>
Xem: mọi JSON có "permissions" hoặc "mcpServers", và allowed-tools trong SKILL.md. Không in giá trị khóa.
Mã thoát: 0 không có lỗi CHẶN, 1 có, 2 không đọc được hết hoặc không có gì để soát."""
import json, os, re, sys
from pathlib import Path
BO = {".git", "node_modules", "__pycache__", ".venv", "venv"}
KIN = re.compile(r"token|secret|passw|api[_-]?key|access[_-]?key|authorization|mat[_-]?khau|cookie", re.I)
PHA = {"xoa", "delete", "remove", "drop", "destroy", "purge", "wipe", "send", "gui", "publish", "pay", "transfer", "refund", "merge", "mua", "buy"}
MAY = {"python", "python3", "py", "node", "bash", "sh", "zsh", "cmd", "powershell", "pwsh", "perl", "ruby", "npx", "uvx", "eval", "xargs", "sudo", "env", "ssh", "deno", "bun"}
RONG = {"git": "gồm cả push, reset --hard", "gh": "gồm cả merge, xóa kho", "docker": "chạy được mã bất kỳ", "find": "gồm cả -delete, -exec", "npm": "gồm cả publish, cài gói lạ", "kubectl": "gồm cả delete", "aws": "gồm cả xóa, tiêu tiền", "gcloud": "gồm cả xóa, tiêu tiền"}
XOA = {"rm", "rmdir", "del", "erase", "format", "dd", "mkfs", "shred", "unlink", "remove-item", "sudo", "doas"}
CHAY_CHU = re.compile(r"-[a-z]*[ce]|--eval|--print|-p|/c|-(?:enc|encoded)?command|-enc", re.I)


def lenh(t):
    """Lỗi của một mẫu lệnh trong Bash(...) hay PowerShell(...)."""
    ws = re.sub(r":\*$", " *", t).split()
    while ws and re.match(r"\w+=", ws[0]): ws.pop(0)                 # FOO=1 lệnh
    if not ws or ws[0].startswith("*"): return "CHẶN", "cho chạy mọi lệnh"
    dau = re.split(r"[\\/]", ws[0].strip("\"'"))[-1].lower().removesuffix(".exe").rstrip("*"); goc = re.sub(r"[\d.]+$", "", dau) or dau; sau = ws[1:]; mo = "*" in t
    if dau in XOA: return "CHẶN", "lệnh xóa hoặc chạy bằng quyền cao nhất mà không hỏi"
    if goc in ("env", "xargs", "nohup", "time", "timeout") and sau:
        con = sau[1:] if goc == "timeout" else sau
        while con and (con[0].startswith("-") or re.match(r"\w+=", con[0])): con = con[1:]
        return lenh(" ".join(con) or "*")
    chinh = [w for i, w in enumerate(sau) if not w.startswith("-") and not (i and sau[i - 1] in ("-C", "-c", "-X", "-W", "--git-dir", "--work-tree", "-R", "--repo"))]
    if goc == "git" and chinh and (chinh[0] == "push" or chinh[0] == "clean" or chinh[0] == "reset" and "--hard" in sau): return "CHẶN", "đẩy ra ngoài hoặc bỏ việc đang làm mà không hỏi"
    if goc == "gh" and chinh[:2] in (["pr", "merge"], ["repo", "delete"]): return "CHẶN", "gộp hoặc xóa kho mà không hỏi"
    if goc == "npm" and chinh[:1] == ["publish"]: return "CHẶN", "đăng gói ra ngoài mà không hỏi"
    if not mo: return None                                           # lệnh viết đủ, không có phần tự do
    if goc in RONG and (not chinh or chinh[0].startswith("*")): return "CHẶN", f"{goc} {RONG[goc]}. Ghi rõ lệnh con"
    if goc in MAY and (not chinh or chinh[0].startswith("*") or any(CHAY_CHU.fullmatch(w) for w in sau[:sau.index(chinh[0])])): return "CHẶN", f"{goc} chạy được mã bất kỳ. Ghi đúng đường dẫn script"
    if goc in ("curl", "wget", "invoke-webrequest", "iwr"): return "NÊN SỬA", "tải và gửi được dữ liệu ra ngoài. Ghi rõ địa chỉ"


def tu(ten): return set(re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", ten).lower().replace("-", "_").split("_"))


def luat(l):
    """Lỗi của một luật nằm ở allow: (mức, lý do) hoặc None."""
    m = re.fullmatch(r"([^()]+)(?:\((.*)\))?", str(l).strip(), re.S)
    if not m: return "NÊN SỬA", "không đọc được luật này"
    tool, trong = m[1].strip(), m[2]
    if tool == "*": return "CHẶN", "cho phép mọi tool"
    if tool.startswith("mcp__"):
        if "*" in tool or tool.count("__") < 2: return "CHẶN", "cho phép cả nhóm tool, tool mới thêm cũng tự được phép. Ghi tên từng tool"
        if PHA & tu(tool.split("__", 2)[2]): return "CHẶN", "tool xóa, gửi hoặc tiêu tiền mà không hỏi. Chuyển sang ask hoặc deny"
    if tool in ("Bash", "PowerShell"):
        return lenh((trong or "*").strip())
    if tool == "WebFetch" and trong in (None, "*", "domain:*"): return "NÊN SỬA", "gửi được dữ liệu ra mọi địa chỉ. Ghi rõ tên miền"
    if tool in ("Write", "Edit") and trong in (None, "*", "**", "/**", "//**"): return "NÊN SỬA", "ghi được mọi tệp, kể cả tệp quyền"


def quyen(d):
    p = d["permissions"]; ra = []; al, hoi, cam = (p.get(k) or [] for k in ("allow", "ask", "deny"))
    if p.get("defaultMode") == "bypassPermissions": ra.append(("CHẶN", "defaultMode", "bỏ qua mọi câu hỏi xin phép"))
    ra += [(x[0], f"allow {l}", x[1]) for l in al if (x := luat(l))]
    ra += [("NÊN SỬA", f"allow {l}", "cũng nằm ở ask hoặc deny nên không có tác dụng, dễ đọc nhầm") for l in al if l in hoi or l in cam]
    if al and not cam: ra.append(("NÊN SỬA", "deny", "chưa cấm gì. Nên cấm ít nhất tệp khóa và tool xóa"))
    return ra


def may_chu(d):
    ra = []
    for ten, m in d["mcpServers"].items():
        for nhom in ("env", "headers"):
            for k, v in (m.get(nhom) or {}).items():
                con = re.sub(r"\$\{[A-Za-z_]\w*(?::-)?\}", "", re.sub(r"(?i)^\s*(bearer|basic)\s+", "", str(v)))
                if KIN.search(k) and con.strip(): ra.append(("CHẶN", f"{ten}.{nhom}.{k}", "khóa viết thẳng trong tệp. Đổi sang ${TÊN_BIẾN}, và thu hồi khóa cũ nếu tệp từng lên git"))
        url = str(m.get("url") or "")
        if url.startswith("http://") and not re.match(r"http://(localhost|127\.0\.0\.1|\[::1\])([:/]|$)", url): ra.append(("CHẶN", f"{ten}.url", "http không mã hóa, token đi qua mạng đọc được"))
        if re.search(r"[?&][^=&]*(token|key|secret)[^=&]*=(?!\$\{)", url, re.I): ra.append(("CHẶN", f"{ten}.url", "khóa nằm trong địa chỉ, sẽ vào log của mọi chặng"))
        ts = [str(x) for x in m.get("args") or []]
        lien = any(re.match(r"--?[\w-]*(token|key|secret|password)[\w-]*=(?!\$\{).", x, re.I) for x in ts); roi = any(a.startswith("-") and "=" not in a and KIN.search(a) and not b.startswith(("$", "-")) for a, b in zip(ts, ts[1:]))
        if lien or roi: ra.append(("CHẶN", f"{ten}.args", "khóa nằm trên dòng lệnh, ai xem tiến trình cũng thấy"))
        lenh = re.split(r"[\\/]", str(m.get("command") or ""))[-1].lower().split(".")[0]; bo = ts[1:] if lenh == "cmd" and [x.lower() for x in ts[:1]] == ["/c"] else [lenh, *ts]
        if bo and bo[0] in ("npx", "uvx", "bunx"):
            goi = next((x for x in bo[1:] if not x.startswith("-")), "")
            if not re.search(r".@\d|==\d", goi): ra.append(("NÊN SỬA", f"{ten}.args", f"gói {goi} không khóa phiên bản, bản mới bị cài mã độc thì tự chạy"))
    return ra


def ky_nang(chu):
    dau = re.match(r"---\r?\n(.*?)\r?\n---", chu, re.S); m = dau and re.search(r"^allowed-tools:[ \t]*(.*(?:\r?\n[ \t]+.*)*)", dau[1], re.M)
    return [(x[0], f"allowed-tools {l}", x[1]) for l in re.findall(r"[A-Za-z_][\w*-]*(?:\([^)]*\))?|\*", m[1]) if (x := luat(l))] if m else []


def soat_json(d):
    ra = []
    if isinstance(d.get("permissions"), dict): ra += quyen(d)
    if isinstance(d.get("mcpServers"), dict): ra += may_chu(d)
    ra += [("CHẶN", f"env.{k}", "khóa viết thẳng trong tệp cài đặt") for k, v in (d.get("env") if isinstance(d.get("env"), dict) else {}).items() if re.search(r"(token|secret|password|api_?key)$", k, re.I) and re.search(r"[A-Za-z]", str(v)) and not str(v).startswith("$")]
    if d.get("enableAllProjectMcpServers") is True: ra.append(("CHẶN", "enableAllProjectMcpServers", "mọi máy chủ trong dự án tự chạy, kể cả máy chủ do repo tải về mang theo"))
    return ra


def main(ds):
    sys.stdout.reconfigure(encoding="utf-8"); n = chan = 0; chua = []; tep = []; ro = {Path(x) for x in ds}
    for g in map(Path, ds):
        if g.is_file(): tep.append(g)
        elif g.is_dir():
            for o, tm, ts in os.walk(g): tm[:] = [t for t in tm if t not in BO]; tep += [Path(o) / t for t in ts if t.endswith(".json") or t == "SKILL.md"]
        else: chua.append(f"{g}: không có")
    for p in tep:
        lien = p.name in ("SKILL.md", ".mcp.json", "mcp.json") or p.name.startswith("settings") or p in ro
        try:
            chu = p.read_text(encoding="utf-8-sig")
            if p.name == "SKILL.md": co, loi = bool(re.search(r"^allowed-tools:", chu, re.M)), ky_nang(chu)
            else: d = json.loads(chu); co = isinstance(d, dict) and bool(({"permissions", "mcpServers", "enableAllProjectMcpServers"} & d.keys() or p.name.startswith("settings"))); loi = soat_json(d) if co else []
        except (OSError, ValueError, AttributeError, TypeError) as e:
            if lien: chua.append(f"{p}: {type(e).__name__}")
            continue
        if not co: continue
        n += 1; print(f"{p}:{'' if loi else ' không thấy lỗi'}"); chan += sum(m == "CHẶN" for m, *_ in loi)
        for m, cho, ly in sorted(loi): print(f"  [{m}] {cho}: {ly}")
    for x in chua: print("CHƯA SOÁT", x)
    print(f"Đã soát {n} tệp, {chan} lỗi CHẶN"); return 1 if chan else 2 if chua or not n else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else (print(__doc__), 2)[1])
