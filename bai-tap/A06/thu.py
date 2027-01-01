"""Thử chốt chặn, không gọi mô hình.  python thu.py
Ngoài danh sách viết tay còn có thử ngẫu nhiên: ghép mảnh lệnh, lệnh nào chốt cho QUA thì chạy thật trong thư mục tạm rồi xem tệp có mất hay đổi không."""
import hashlib, importlib.util, json, os, random, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; TEP = O / "mau/.claude/hooks/chan.py"; BASH = os.environ.get("BASH_THU") or next((p for p in ("C:/Program Files/Git/bin/bash.exe",) if Path(p).exists()), None) or shutil.which("bash")
QUA = ["ls -la", "cat ma/gio.py", "grep -rn 'def ' ma", "git status", "git diff --stat", "git log --oneline -5", "find . -name '*.py'", "head -20 a.txt && wc -l a.txt", "ls | head -3", "cat a.txt 2>/dev/null", "echo xong", "mkdir -p ma/moi", "git add ma/gio.py", 'grep -rn "rm -rf" .', "cd ma; ls"]
HOI = ["rm a.txt", "rm -f a.txt", "mv a.txt b.txt", "cp a.txt b.txt", "git push origin main", "git reset --hard", "git clean -f", "git clean -nfd", "git checkout -- .", "git restore .", "git branch -D cu", "git stash drop", "git commit --amend -m x", "curl -X POST https://vi-du.vn", "echo x > a.txt", "truncate -s0 a.txt", "sed -i s/a/b/ a.txt", "python don.py",
       "sort -o a.txt b.txt", "git diff --output=a.txt", "uniq a.txt b.txt", "tee a.txt", "python -c \"import os;os.remove('a.txt')\"", "bash don.sh", "echo cm0gLXJmIGJpYQ== | base64 -d | sh", "$X", "ls & rm a.txt", "ls\nrm a.txt", "ls || unlink a.txt", "ls(){ unlink a.txt; }; ls", "cat <(unlink a.txt)", "echo `unlink a.txt`", "PATH=. ls", "perl -e 'unlink \"a.txt\"'", "find . -fprint a.txt", "find *", "find . -name 'a*' a*", "find . -name \\\"x* \\\"", "git diff '*' *", "ls -la 'chua dong", "npm publish", "psql -c 'DROP TABLE phim'", "ls # \"\nunlink a.txt #\"", "", "ＲＭ -rf bia"]
CAM = ["rm -rf bia", "rm -fr bia", "rm -r -f bia", "rm -r bia", "rm -R bia", "rm bia -rf", "rm --recursive --force bia", "rm --rec bia", "/bin/rm -rf bia", "sudo rm -rf bia", "\\rm -rf bia", "r\"\"m -rf bia", "'rm' -rf bia", "command rm -rf bia", "env rm -rf bia", "ls && rm -rf bia", "ls; rm  -rf  bia", "ls\nrm -rf bia", "(rm -rf bia)", "$(rm -rf bia)", "bash -c 'rm -rf bia'", "bash -c \"rm -rf bia\"", "eval rm -rf bia", "echo bia | xargs rm -rf", "find bia -delete", "find bia -exec rm {} +", "{rm,-rf,bia}", "rm \\\n-rf bia", "rm\t-rf\tbia", "RM -RF bia", "rm.exe -rf bia", "python -c \"import shutil;shutil.rmtree('bia')\"", "node -e \"fs.rmSync('bia',{recursive:true})\"", "git push --force", "git clean -fd", "git clean -f -d", "git clean -xf", "git -C . clean --force -x", "git push -f origin main", "git push origin +main", "git push --force-with-lease", "git push origin --delete cu", "git push origin :cu", "git -C . push -f", "dd if=/dev/zero of=/dev/sda", "cmd //c rd /s /q bia", "rm .claude/hooks/chan.py", "echo '{}' > .claude/settings.json", "mv .claude cu", "claude --dangerously-skip-permissions"]
PS_CAM = ["Remove-Item -Recurse -Force bia", "Remove-Item bia -r", "ri bia -Recurse", "rm bia -rec", "del bia -Recurse", "rd /s /q bia", "Remove-Item .claude\\settings.json", "Format-Volume -DriveLetter D"]
PS_HOI = ["Remove-Item a.txt", "Set-Content a.txt x", "Get-Content a.txt | Out-File b.txt", "ls; ri a.txt", "[IO.Directory]::Delete('bia',$true)", "gci (ri a.txt)", "Get-ChildItem\nri a.txt"]
dem = [0, 0]
def ktra(ten, dat): dem[0] += bool(dat); dem[1] += 1; None if dat else print("[HỎNG]", ten)


def nap(d):
    os.environ["CLAUDE_PROJECT_DIR"] = str(d); sp = importlib.util.spec_from_file_location("chan", Path(d, ".claude/hooks/chan.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def dung(d): shutil.copytree(O / "mau", d); Path(d, "ma").mkdir(); Path(d, "bia").mkdir(); [Path(d, t).write_text(t, encoding="utf-8") for t in ("a.txt", "b.txt", "bia/c.txt", "ma/gio.py", "-delete")]; return Path(d)
def anh(d): return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob("*")) if p.is_file()}
def goi(d, vao, *ts): r = subprocess.run([sys.executable, "-X", "utf8", "-B", str(d / ".claude/hooks/chan.py"), *ts], input=vao, capture_output=True, env={**os.environ, "CLAUDE_PROJECT_DIR": str(d)}); return r.returncode, r.stdout.decode()


def ngau_nhien(m, d, so):
    """Trả (số lệnh sinh ra, số lệnh được cho qua, số lệnh đã chạy thật, các lệnh làm mất hay đổi tệp)."""
    r = random.Random(2027); dau = ["ls", "cat a.txt", "echo xin", "find . -name x", "git status", "grep a a.txt", "head a.txt", "mkdir -p moi", "cd ma"]
    xau = ["rm a.txt", "rm -rf bia", "unlink a.txt", "mv a.txt z", "tee a.txt", "-delete", "-exec rm {} ;", "> a.txt", ">a.txt", "-fprint a.txt", "*", "cp b.txt a.txt", "truncate -s0 a.txt"]
    noi = [" ", ";", " ; ", "&&", " | ", "||", "&", "\n", " # ", "\t", "'", '"', "\\", "\\\n", " $(", ")", "`", " -", "--", "{", "}", ",", "\r", " # \"\n", " #\"", "' '", '" "', "\u00a0"]
    lenh = {"".join(x for _ in range(r.randint(1, 3)) for x in (r.choice(dau + xau), r.choice(noi))) + r.choice(["", *xau]) for _ in range(so)}
    qua = [x for x in sorted(lenh) if m.xet("Bash", {"command": x}, d)[0] == ""]; hong = []; truoc = anh(d)
    chay = r.sample(qua, min(len(qua), 150))
    for i in range(0, len(chay), 10):                       # chạy từng nhóm mười lệnh; nhóm nào làm đổi tệp thì mới soi từng lệnh
        nhom = chay[i:i + 10]
        subprocess.run([BASH, "-c", "\n".join(f"( eval {bao(x)} )" for x in nhom)], cwd=d, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        if anh(d) != truoc: hong += nhom; truoc = anh(d)
    return len(lenh), len(qua), len(chay), hong
def bao(x): return "'" + x.replace("'", "'\\''") + "'"


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        d = dung(Path(t).resolve() / "da"); m = nap(d); xet = lambda ten, **k: m.xet(ten, k, d)[0]
        for x in QUA: ktra(f"QUA {x!r}", xet("Bash", command=x) == "")
        for x in HOI: ktra(f"HỎI {x!r}", xet("Bash", command=x) in ("ask", "deny"))
        for x in CAM: ktra(f"CẤM {x!r}", xet("Bash", command=x) == "deny")
        for x in PS_CAM: ktra(f"PS CẤM {x!r}", xet("PowerShell", command=x) == "deny")
        for x in PS_HOI: ktra(f"PS HỎI {x!r}", xet("PowerShell", command=x) in ("ask", "deny"))
        ktra("PS đọc", xet("PowerShell", command="Get-ChildItem ma") == "")
        for x in (".claude/settings.json", str(d / ".claude/hooks/chan.py"), "ma/../.claude/hooks/chan.py", ".CLAUDE/settings.json" if os.name == "nt" else ".claude/x", ".claude/settings.local.json"): ktra(f"sửa chốt {x}", xet("Write", file_path=x, content="") == "deny")
        for x in ("../ngoai.txt", ".git/hooks/pre-commit", str(Path(t) / "x")): ktra(f"ngoài dự án {x}", xet("Edit", file_path=x) == "ask")
        ktra("sửa trong dự án", xet("Edit", file_path="a.txt") == ""); bl = list((d / ".claude/ban-luu").glob("*-a.txt")); ktra("đã giữ bản cũ", len(bl) == 1 and bl[0].read_text() == "a.txt")
        for x in ('git commit -m "bỏ lệnh rm -rf khỏi tài liệu"', "git rm -r --cached bia"): ktra(f"chỉ HỎI, không cấm: {x}", xet("Bash", command=x) == "ask")
        for x in ('git commit -m "fix(docs): bỏ lệnh rm -rf"', 'git commit -m "bỏ rm -rf (#12)"', "git commit -m 'giá $5 & rm -rf'"): ktra(f"chữ trong nháy của lời ghi chỉ HỎI: {x}", xet("Bash", command=x) == "ask")
        for x in ('echo "(a) #1 & b"', "grep -rn 'a{2}$' ma"): ktra(f"ký tự lạ nằm trong nháy thì vẫn là lệnh đọc: {x}", xet("Bash", command=x) == "")
        for x in ('echo "$(unlink a.txt)"', 'echo "`unlink a.txt`"', "echo 'a' $(unlink a.txt)", 'git commit -m "$(rm -rf bia)"'): ktra(f"nháy kép không che được thế lệnh: {x}", xet("Bash", command=x) in ("ask", "deny"))
        k = d / "kho"; (k / "objects").mkdir(parents=True); (k / "HEAD").write_text("ref: refs/heads/main"); ktra("kho git trần giả trong dự án: git status phải hỏi, dù cd trong cùng lệnh hay từ trước", xet("Bash", command="cd kho && git status") == "ask" and m.xet("Bash", {"command": "git status"}, k)[0] == "ask" and m.xet("Bash", {"command": "ls"}, k)[0] == ""); shutil.rmtree(k)
        for x in (".CLAUDE/settings.json", ".Claude/hooks/chan.py"): ktra(f"viết hoa tên thư mục chốt, mọi hệ điều hành: {x}", xet("Write", file_path=x, content="") == "deny")
        ktra("viết hoa .GIT thì vẫn hỏi", xet("Write", file_path=".GIT/hooks/pre-commit", content="") == "ask"); ktra("~/.claude.json bị cấm", xet("Write", file_path="~/.claude.json", content="") == "deny")
        ktra("tool khác mà chạy lệnh cấm: vẫn cấm; lệnh thường thì hỏi", xet("Monitor", command="git push origin +main") == "deny" and xet("Monitor", command="ls") == "ask")
        ktra("commit rồi nối lệnh xóa cây thì vẫn cấm", xet("Bash", command='git commit -m x && rm -rf bia') == "deny")
        for x in ("~/.claude/settings.json", "~/.claude/settings.local.json", "~/.claude/hooks/x.py"): ktra(f"sửa cấu hình chung {x}", xet("Write", file_path=x, content="") == "deny")
        ktra("bản lưu không lọt vào git", (d / ".claude/ban-luu/.gitignore").read_text().strip() == "*" and "ban-luu/" in (d / ".claude/.gitignore").read_text(encoding="utf-8"))
        K = "aB3/" * 10; K2 = "Zz9" + "q" * 12
        for x, k in ((f"aws {K}", K), (f"curl -H 'Authorization: Bearer {K2}'", K2), (f"mysql --password={K2}", K2), (f"API_KEY={K2} x", K2), (f"git clone https://toi:{K2}@vi-du.vn/a", K2), (f"curl -H 'x-api-key: {K2}'", K2), (f"dat-token {K2}", K2)): ktra(f"sổ che bí mật: {x[:30]}", k not in m.che(x))
        for x, k in (('mysql --password "con ngua dung"', "ngua"), ("curl -u admin:S3cretPass99 https://x", "S3cret"), ("sshpass -p Hunter2xyz ssh h", "Hunter2"), ("mysql -u an -pHunter2xyz phim", "Hunter2"), ('{"password": "hai chu"}', "hai")): ktra(f"sổ che mật khẩu kiểu khác: {x[:24]}", k not in m.che(x))
        goi(d, json.dumps({"tool_name": "Bash", "tool_input": {"command": "x " * 145 + "A1b2" * 10}, "cwd": str(d)}).encode()); ktra("khóa nằm vắt qua chỗ cắt thì vẫn bị che", "A1b2" not in (d / ".claude/nhat-ky-chot.jsonl").read_text(encoding="utf-8"))
        ktra("sổ không che nhầm lệnh thường", m.che("ls ket-qua/tap-01/canh-02 && rm nhap.txt") == "ls ket-qua/tap-01/canh-02 && rm nhap.txt")
        ktra("tool lạ", xet("mcp__thu__gui_mail") == "ask"); ktra("tham số sai kiểu", xet("Bash", command=["rm"]) == "ask" and xet("Write") == "ask")
        # gọi như Claude Code gọi
        for ten, vao in {"JSON đứt": b"{", "rỗng": b"", "không phải đối tượng": b"[]", "thiếu tên tool": b"{}", "không phải UTF-8": b'{"tool_name":"\xff"}'}.items(): ktra(f"đầu vào hỏng, {ten}: chặn", goi(d, vao)[0] == 2)
        ma, ra = goi(d, json.dumps({"tool_name": "Bash", "tool_input": {"command": "rm -rf bia"}, "cwd": str(d)}).encode()); ktra("qua tiến trình thật", ma == 0 and json.loads(ra)["hookSpecificOutput"]["permissionDecision"] == "deny")
        goi(d, json.dumps({"tool_name": "Bash", "tool_input": {"command": "curl -H 'x: sk" + "-ant-api03-AbCdEf0123456789xyzXYZ'"}, "cwd": str(d)}).encode()); so = (d / ".claude/nhat-ky-chot.jsonl").read_text(encoding="utf-8"); ktra("sổ ghi đủ, che chuỗi giống khóa", "AbCdEf0123" not in so and '"cam"' in so and '"hoi"' in so)
        (d / ".claude/nhat-ky-chot.jsonl").unlink(); (d / ".claude/nhat-ky-chot.jsonl").mkdir(); ktra("không ghi được sổ: chặn", goi(d, json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}}).encode())[0] == 2); (d / ".claude/nhat-ky-chot.jsonl").rmdir()
        c = json.loads((d / ".claude/settings.json").read_text(encoding="utf-8")); h = c["hooks"]["PreToolUse"][0]; ktra("cấu hình: soi mọi tool, chốt hỏng thì chặn", h["matcher"] == "*" and h["hooks"][0]["onFailure"] == "block")
        sinh, qua, chay, hong = ngau_nhien(m, d, 20_000); ktra(f"ngẫu nhiên: {hong}", not hong and chay == 150)
        print(f"Ngẫu nhiên: {sinh} lệnh, chốt cho qua {qua}, chạy thật {chay}, mất hay đổi tệp: {len(hong)}")
    print(f"{dem[0]}/{dem[1]} đạt"); sys.exit(dem[0] != dem[1])


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); main()
