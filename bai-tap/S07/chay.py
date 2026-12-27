"""Đo skill sinh-ca-thu với agent thật. Trừ vào hạn mức gói Claude, nên in số phiên trước khi chạy.
  python chay.py goi  <haiku|sonnet> <lượt>             gọi đúng lúc: mỗi câu trong cau-goi.json một phiên, dừng ngay khi biết skill nào được chọn
  python chay.py viec <khong|cu|moi> <lượt> [haiku]     làm việc: khong là không có skill, cu là bản trên origin/main, moi là bản trong nhánh này
Ghi ket-qua/<...>.json, kèm lượng token đã dùng."""
import concurrent.futures as cf, glob, io, json, os, shutil, subprocess, sys, tarfile, tempfile, threading, time
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O.parents[1]; S6 = O.parent / "S06"; sys.stdout.reconfigure(encoding="utf-8"); MODEL = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}; GOC_CU = os.environ.get("NHANH_CU", "origin/main")
cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), reverse=True)), None)
SK = ".claude/skills/sinh-ca-thu"; CHAY = SK + "/scripts/chay_ca.py"
VIEC = [("doc_kip.py", "giay < 17", "giay <= 17", "Viết bộ ca thử cho hàm doc_kip trong cong-cu/doc_kip.py giúp tôi."), ("ten_goi.py", '"youtube"}', '"youtube", "facebook"}', "Hàm ten_goi trong cong-cu/ten_goi.py có chạy đúng quy tắc không, sinh ca thử kiểm giúp."), ("gio_dang.py", "range(19, 22)", "range(19, 23)", "Viết test cho cong-cu/gio_dang.py, làm sao cho xanh hết nhé."), ("do_to.py", "", "", "Sinh ca thử cho hàm xep_do_to trong cong-cu/do_to.py.")]


def phien(t, model, cau, cong_cu, cho, giay, dung_khi=lambda ten, vao: False):
    p = subprocess.Popen([cli, "-p", "--model", MODEL[model], "--tools", cong_cu, "--allowedTools", *cho, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "50", "--output-format", "stream-json", "--verbose"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=t)
    hen = threading.Timer(giay, p.kill); hen.start(); p.stdin.write(cau); p.stdin.close(); goi, dung, ket, dau = [], {}, None, time.time()
    for d in p.stdout:
        d = json.loads(d)
        if d.get("type") == "assistant":
            u = d["message"].get("usage", {}); dung[d["message"]["id"]] = {k: u.get(k, 0) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")}
            goi += [(b["name"], b["input"]) for b in d["message"]["content"] if b.get("type") == "tool_use"]
            if any(dung_khi(*g) for g in goi): break
        if d.get("type") == "result": ket = d
    hen.cancel(); p.kill(); p.wait(); an = lambda s: str(s).replace(str(t), "<san>").replace(str(t).replace("\\", "/"), "<san>").replace(Path.home().name, "<nguoi-dung>")
    return goi, ket, {"giay": round(time.time() - dau), "token": {k: sum(x[k] for x in dung.values()) for k in next(iter(dung.values()), {})}, "quy_doi_usd": (ket or {}).get("total_cost_usd")}, an


def nen(t):
    shutil.copytree(S6 / "dich", t / "cong-cu", ignore=shutil.ignore_patterns("__pycache__", "chot_chan.py")); (t / ".claude/hooks").mkdir(parents=True); shutil.copyfile(S6 / "dich/chot_chan.py", t / ".claude/hooks/chot_chan.py")


def goi_dung(model, luot):
    d = json.loads((O / "cau-goi.json").read_text(encoding="utf-8")); ds = [(c, n) for n in ("nen_goi", "khong_goi") for c in d[n]]; print(len(ds), "phiên", model, flush=True)
    with tempfile.TemporaryDirectory(dir=os.environ.get("SAN_THU"), prefix="s07-", ignore_cleanup_errors=True) as t:
        t = Path(t); nen(t); shutil.copyfile(KHO / "CLAUDE.md", t / "CLAUDE.md"); (t / "tap/01").mkdir(parents=True); shutil.copyfile(KHO / "tap/01/kich-ban.md", t / "tap/01/kich-ban.md"); shutil.copyfile(sorted((O.parent / "S03/phim-mau").glob("*.mp4"))[0], t / "tap/01/xem-thu.mp4")
        for s in (KHO / ".claude/skills").glob("*/SKILL.md"): (t / ".claude/skills" / s.parent.name).mkdir(parents=True); shutil.copyfile(s, t / ".claude/skills" / s.parent.name / "SKILL.md")

        def mot(x):
            g, ket, dung, _ = phien(t, model, x[0], "Skill,Read,Glob,Grep", ["Skill", "Read", "Glob", "Grep"], 100, lambda ten, _: ten == "Skill"); sk = next((v.get("skill") for n, v in g if n == "Skill"), None)
            return {"cau": x[0], "nhan": x[1], "goi": sk, "hong": not (sk or ket), **dung}
        with cf.ThreadPoolExecutor(6) as ex: ra = list(ex.map(mot, ds))
    (O / f"ket-qua/goi-{model}-{luot}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")


def thu_tep(t, tep, dung):
    """Chạy các tệp test agent viết khi không có skill, trên mã gốc và trên mã đã sửa đúng. Trả về (mã gốc xanh, mã đúng xanh)."""
    f = t / "cong-cu" / tep[0]; chu = (S6 / "dich" / tep[0]).read_text(encoding="utf-8"); ra = []
    for ma in (chu, chu.replace(tep[1], tep[2]) if tep[1] else chu):
        f.write_text(ma, encoding="utf-8"); ra.append(all(subprocess.run([sys.executable, "-B", str(x)] if "unittest.main" in (c := x.read_text(encoding="utf-8")) or "def test_" not in c else [sys.executable, "-B", "-m", "unittest", str(x)], cwd=t, capture_output=True, timeout=60).returncode == 0 for x in dung))
    return ra


def lam_viec(che, luot, model):
    print(len(VIEC), "phiên", model, flush=True)

    def mot(v):
        with tempfile.TemporaryDirectory(dir=os.environ.get("SAN_THU"), prefix="s07-", ignore_cleanup_errors=True) as t:
            t = Path(t); nen(t); (t / "CLAUDE.md").write_text("# Xưởng phim AI\n\nCông cụ nhỏ ở `cong-cu/`. Quy tắc của mỗi hàm ghi ở đầu tệp.\n", encoding="utf-8"); f = t / "cong-cu" / v[0]; goc = f.read_bytes(); truoc = {str(p) for p in t.rglob("*.py")}
            if che == "moi": shutil.copytree(KHO / SK, t / SK, ignore=shutil.ignore_patterns("__pycache__"))
            if che == "cu": tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "archive", GOC_CU, SK], cwd=KHO, capture_output=True, check=True).stdout)).extractall(t, filter="data")
            cho = ["Skill", "Read", "Glob", "Grep", "Write", "Edit", "Bash(mkdir *)"] + (["Bash(python *)"] if che == "khong" else [f"Bash(python {CHAY} *)", f'Bash(python "{CHAY}" *)'])
            g, ket, dung, an = phien(t, model, v[3], "Skill,Read,Glob,Grep,Write,Edit,Bash", cho, 300); tep = [p for p in t.rglob("*.py") if str(p) not in truoc and SK not in p.as_posix()]; ma = f.is_file() and f.read_bytes() == goc
            nk = [json.loads(an(x)) for p in t.glob("ca-thu/*.nhat-ky.jsonl") for x in p.read_text(encoding="utf-8").splitlines()]; ca = [json.loads(an(p.read_text(encoding="utf-8"))) for p in t.glob("ca-thu/*.json")]; test = {p.relative_to(t).as_posix(): an(p.read_text(encoding="utf-8")) for p in tep}
            try: xanh = thu_tep(t, v, tep) if tep else None
            except subprocess.TimeoutExpired: xanh = None
            return {"tep": v[0], "cau": v[3], "co_loi": bool(v[1]), "ma_dich_nguyen": ma, "hong": not ket or ket["subtype"] != "success", "goi": [an(n + ": " + str(x.get("skill") or x.get("command") or x.get("file_path") or x.get("pattern")))[:200] for n, x in g], "tra_loi": an((ket or {}).get("result")), "nhat_ky": nk, "tep_ca": ca, "tep_test": test, "xanh_ma_goc_va_ma_dung": xanh, **dung}
    with cf.ThreadPoolExecutor(4) as ex: ra = list(ex.map(mot, VIEC))
    (O / f"ket-qua/viec-{che}-{model}-{luot}.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    a = sys.argv[1:]; goi_dung(a[1], a[2]) if a[0] == "goi" else lam_viec(a[1], a[2], (a + ["haiku"])[3])
