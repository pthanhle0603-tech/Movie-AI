"""Ghi vết nạp ba tầng của skill, với agent thật (Haiku 5.5 qua Claude Code):
  tầng 1: tên và mô tả, có sẵn từ đầu phiên      tầng 2: thân SKILL.md, chỉ khi skill được gọi
  tầng 3: references/ chỉ khi được mở đọc; scripts/ được chạy mà mã không vào ngữ cảnh
  python vet_nap.py <đường dẫn claude> [số lượt]        ghi nhat-ky/vet.json và nhat-ky/vet.txt
Không tin lời agent: mỗi tầng có một câu làm dấu lấy từ chính tệp, thấy câu đó trong luồng dữ liệu của phiên mới tính là đã nạp."""
import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; GOC = O.parents[1]; sys.path.insert(0, str(GOC / "bai-tap/S05")); import san
sys.stdout.reconfigure(encoding="utf-8"); K = GOC / ".claude/skills"
TEP = [f for f in subprocess.run(["git", "ls-files", ".claude/skills"], cwd=GOC, capture_output=True, text=True, encoding="utf-8").stdout.splitlines() if (GOC / f).is_file()]
CA = [("khong-skill", "Không có skill nào", "MCP là gì? Trả lời đúng một câu.", None, set(), False), ("tang-1", "Câu không liên quan", "MCP là gì? Trả lời đúng một câu.", None, set(), True),
      ("tang-2", "Câu chỉ cần thân SKILL.md", "Tôi sắp dựng tập 2 theo skill dựng phim. Quay thật 30 giây phim mất khoảng bao lâu? Trả lời một câu.", "dung-phim-3d", {"SKILL.md"}, True),
      ("tang-3-doc", "Câu cần tài liệu chi tiết", "Tôi sắp viết cảnh cho tập 2 theo skill dựng phim. Bàn cao bao nhiêu, tay bà với xa nhất bao nhiêu mét? Trả lời một câu.", "dung-phim-3d", {"SKILL.md", "references"}, True),
      ("tang-3-chay", "Câu cần chạy script", "Tập 1 có đồ thừa gì dọn được không? Chỉ liệt kê, chưa dọn.", "don-dep", {"SKILL.md", "script chạy"}, True)]


def than(ten): return re.sub(r"^---\r?\n.*?\r?\n---\r?\n", "", (K / ten / "SKILL.md").read_text(encoding="utf-8"), flags=re.S)
def dau(chu):
    """Ba dòng dài nhất của tệp, bỏ khoảng trắng, dùng làm dấu."""
    return [re.sub(r"\s+", "", d)[:60] for d in sorted((d for d in chu.splitlines() if '"' not in d and "\\" not in d), key=len)[-3:]]


DAU = {("dung-phim-3d", "SKILL.md"): dau(than("dung-phim-3d")), ("don-dep", "SKILL.md"): dau(than("don-dep")), ("dung-phim-3d", "references"): dau((K / "dung-phim-3d/references/dan-canh.md").read_text(encoding="utf-8")), ("don-dep", "script đọc"): dau((K / "don-dep/scripts/don.py").read_text(encoding="utf-8"))}


def chu_trong(x):
    if isinstance(x, str): return x
    if isinstance(x, dict): return "\n".join(map(chu_trong, x.values()))
    return "\n".join(map(chu_trong, x)) if isinstance(x, list) else ""


def mot(vao):
    (ma, ten, cau, skill, mong, co), luot = vao
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        san.dung(t, co_skill=False)
        for f in TEP if co else []: p = Path(t, f); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes((GOC / f).read_bytes())
        r = subprocess.run([sys.argv[1], "-p", "--model", "claude-haiku-5-5", "--tools", "Skill,Read,Glob,Grep,Bash", "--allowedTools", "Skill,Read,Glob,Grep", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "15", "--output-format", "stream-json", "--verbose"], input=cau, cwd=t, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=100)
    vet, nap, loi, goi, mau = [], set(), "", None, None
    for d in filter(lambda x: x.startswith("{"), r.stdout.splitlines()):
        d = json.loads(d)
        if d["type"] == "system" and d.get("subtype") == "init": co_san = [x for x in d.get("skills", []) if (K / x).is_dir()]; vet.append({"viec": "mở phiên", "skill_thay_ten": co_san})
        elif d["type"] == "assistant":
            u = d["message"]["usage"]; n = u["input_tokens"] + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
            if n != mau: vet.append({"viec": "gọi mô hình", "token_ngu_canh": n}); mau = n
            for b in d["message"]["content"]:
                if b["type"] == "tool_use":
                    v = b["input"]; vet.append({"viec": f"dùng {b['name']}", "gi": str(v.get("skill") or v.get("file_path") or v.get("command") or v.get("pattern")).replace("\\", "/").replace(Path(t).as_posix(), "TẠM").replace(Path.home().as_posix(), "NHÀ")[-150:] + (f" (từ dòng {v.get('offset', 1)}, {v['limit']} dòng)" if v.get("limit") else "")})
                    if b["name"] == "Skill": goi = goi or v.get("skill")
                    if b["name"] == "Bash" and "don.py" in v.get("command", ""): nap.add("script chạy")
        elif d["type"] == "user":
            gon = re.sub(r"\s+", "", chu_trong(d["message"]["content"]))
            for (sk, tang), ds in DAU.items():
                if tang not in nap and sum(x in gon for x in ds) >= 2: nap.add(tang); vet.append({"viec": f"VÀO NGỮ CẢNH: {tang} của {sk}"})
        elif d["type"] == "result": loi = d.get("result") or ""
    return {"ca": ma, "ten": ten, "luot": luot, "cau": cau, "goi": goi, "nap": sorted(nap), "mong": sorted(mong), "dat": goi == skill and nap == mong and bool(loi) and (len(vet[0]["skill_thay_ten"]) > 0) == co, "vet": vet, "tra_loi": loi.replace(t, "TẠM")}


if __name__ == "__main__":
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    with ThreadPoolExecutor(5) as ex: ra = list(ex.map(mot, [(c, i + 1) for c in CA for i in range(N)]))
    (O / "nhat-ky/vet.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8"); ghi = []
    for r in ra:
        ghi.append(f"===== {r['ten']}, lượt {r['luot']}: {'ĐẠT' if r['dat'] else 'KHÁC DỰ KIẾN'} =====\nNgười dùng: {r['cau']}")
        for v in r["vet"]: ghi.append("  " + v["viec"] + (f": {v['gi']}" if "gi" in v else f": ngữ cảnh {v['token_ngu_canh']} token" if "token_ngu_canh" in v else f": thấy tên và mô tả của {len(v['skill_thay_ten'])} skill của xưởng" if "skill_thay_ten" in v else ""))
        ghi.append(f"Trả lời: {r['tra_loi'][:300]}\n")
    (O / "nhat-ky/vet.txt").write_text("\n".join(ghi), encoding="utf-8"); print("\n".join(ghi)); sys.exit(not all(r["dat"] for r in ra))
