"""Mở một phiên Claude Code MỚI để soát skill dong-goi-dang. Phiên này không phải phiên đã viết mã:
  - thư mục làm việc là bản sao chỉ có skill; không có README, bản tự soát cũ, lịch sử git hay lời nhắn của phiên viết
  - không nạp cấu hình, CLAUDE.md, trí nhớ; chỉ có Read, Grep, Glob nên không sửa được mã
  python soat_doc_lap.py <vòng> <sonnet|opus>      ghi ket-qua/soat-doc-lap/vong-<vòng>-<model>.jsonl (bản ghi) và .json (kết quả, mã băm tệp được soát)
  python soat_doc_lap.py --doi-chieu               skill đang có có đúng là bản mà vòng cuối đã soát không"""
import datetime, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path
O = Path(__file__).resolve().parent; SKILL = O.parents[1] / ".claude/skills/dong-goi-dang"; RA = O / "ket-qua/soat-doc-lap"
MAY = {"sonnet": "claude-sonnet-5-6", "opus": "claude-opus-5-6"}
CAU = (O / "de-bai-soat.md").read_text(encoding="utf-8")
chuoi = {"type": "string"}
KHUON = {"type": "object", "additionalProperties": False, "required": ["tep_da_doc", "thu_vien", "phat_hien", "ket_luan", "ly_do"], "properties": {
    "tep_da_doc": {"type": "array", "items": chuoi}, "thu_vien": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["ten", "nguon", "nhan_xet"], "properties": {"ten": chuoi, "nguon": chuoi, "nhan_xet": chuoi}}},
    "phat_hien": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["muc", "tep", "dong", "loi", "tai_hien", "cach_sua"], "properties": {"muc": {"type": "string", "enum": ["chan", "nen-sua", "nho"]}, "tep": chuoi, "dong": {"type": "integer"}, "loi": chuoi, "tai_hien": chuoi, "cach_sua": chuoi}}},
    "ket_luan": {"type": "string", "enum": ["chia-se-duoc", "sua-roi-chia-se", "khong-chia-se"]}, "ly_do": chuoi}}


def bam(goc, dau=""): return {dau + p.relative_to(goc).as_posix(): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in sorted(Path(goc).rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def doi_chieu():
    ds = {p: json.loads(p.read_text(encoding="utf-8")) for p in sorted(RA.glob("vong-*.json"))}; cuoi = max(p.stem.split("-")[1] for p in ds); nay = bam(SKILL, "dong-goi-dang/"); sai = 0
    for p, d in ds.items():
        if p.stem.split("-")[1] == cuoi: k = d["tep_duoc_soat_sha256"] == nay; sai += not k; print("KHỚP  " if k else "KHÁC  ", p.stem, d["phien_soat"], d["ket_qua"]["ket_luan"], len(nay), "tệp")
    sys.exit(bool(sai))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--doi-chieu"]: doi_chieu()
    vong, may = sys.argv[1], sys.argv[2]; RA.mkdir(parents=True, exist_ok=True)
    cli = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")))[-1]
    phien = str(uuid.uuid4()); luc = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    mt = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") or k == "CLAUDE_CONFIG_DIR"}      # không thừa hưởng gì của phiên đang mở
    with tempfile.TemporaryDirectory(prefix="soat-", dir=os.environ.get("SOAT_THU_MUC")) as t:
        shutil.copytree(SKILL, Path(t) / "dong-goi-dang", ignore=shutil.ignore_patterns("__pycache__"))
        truoc = bam(t)
        r = subprocess.run([cli, "-p", "--session-id", phien, "--model", MAY[may], "--tools", "Read,Grep,Glob", "--allowedTools", "Read,Grep,Glob", "--setting-sources", "", "--strict-mcp-config", "--json-schema", json.dumps(KHUON), "--output-format", "stream-json", "--verbose"],
            input=CAU, cwd=t, env=mt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        nguyen = bam(t) == truoc
    che = lambda s: re.sub(r"(?i)(users(?:\\+|/))[^\\/\"]+", r"\1<an>", s)                                    # che tên tài khoản máy
    dong = [json.loads(x) for x in che(r.stdout).splitlines() if x.startswith("{")]
    dau = next(x for x in dong if x["type"] == "system" and x.get("subtype") == "init"); cuoi = next((x for x in dong if x["type"] == "result"), {})
    ten = RA / f"vong-{vong}-{may}"
    ten.with_suffix(".jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in dong) + "\n", encoding="utf-8")
    kq = {"phien_soat": dau["session_id"], "model": dau["model"], "luc": luc, "cong_cu": dau["tools"], "mcp": dau.get("mcp_servers"), "tep_duoc_soat_sha256": truoc, "tep_y_nguyen_sau_khi_soat": nguyen, "ket_qua": cuoi.get("structured_output")}
    ten.with_suffix(".json").write_text(json.dumps(kq, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(kq, ensure_ascii=False, indent=1)); print(r.stderr[-500:]); sys.exit(not kq["ket_qua"])


if __name__ == "__main__": main()
