"""Haiku 5.5 thật tự chọn tool, host.py làm phần còn lại. Cần Claude Code, không cần khóa API.   python chay_that.py <số lần> <tên tệp nhật ký> [ca ...]
Mỗi lượt là một phiên Claude Code đã tắt hết tool của nó: mô hình đọc tin nhắn, trả về chữ và MỘT DANH SÁCH lệnh muốn gọi. Tệp này gắn id rồi đưa cho host dưới dạng khối tool_use.
Vì vậy phần thật là lựa chọn của mô hình và vòng lặp của host. strict và tool_choice của API thì KHÔNG được thử ở đây, xem chay_api.py."""
import json, re, subprocess, sys, tempfile, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(1, str(O.parent / "A01"))
from mo_hinh import CLI
import host as H, so_viec
sys.stdout.reconfigure(encoding="utf-8"); MAY = "claude-haiku-5-5"


def haiku(yc):
    buoc = [{"type": "object", "additionalProperties": False, "required": ["ten", "tham_so"], "properties": {"ten": {"const": t["name"]}, "tham_so": t["input_schema"]}} for t in yc["tools"]]
    tro = {"chu": {"type": "string", "description": "lời nói với người dùng; còn gọi tool thì để trống"}}
    if yc["tool_choice"]["type"] == "auto": tro["goi"] = {"type": "array", "description": "các lệnh chạy ngay lượt này, không phụ thuộc nhau; rỗng là đã xong", "items": {"anyOf": buoc}}
    he = yc["system"] + "\n\nTool:\n" + "\n".join(f"- {t['name']}: {t['description']}" for t in yc["tools"])
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        Path(d, "he.md").write_text(he, encoding="utf-8")
        r = subprocess.run([CLI, "-p", "--model", MAY, "--effort", "low", "--system-prompt-file", str(Path(d, "he.md")), "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json", "--json-schema", json.dumps({"type": "object", "additionalProperties": False, "required": list(tro), "properties": tro})],
            input="Diễn biến tới giờ:\n" + "\n".join(json.dumps(t, ensure_ascii=False) for t in yc["messages"]) + "\n\nLượt của bạn.", cwd=d, capture_output=True, text=True, encoding="utf-8", timeout=150)
    k = json.loads(r.stdout); o = k.get("structured_output")
    if not o: return {"stop_reason": "schema_enforcement_failed", "content": []}
    goi = [{"type": "tool_use", "id": f"goi_{uuid.uuid4().hex[:8]}", "name": g["ten"], "input": g["tham_so"]} for g in o.get("goi", [])]; chu = [{"type": "text", "text": o["chu"]}] if o["chu"].strip() else []
    return {"stop_reason": "tool_use" if goi else "end_turn", "content": chu + goi}


def dut_lan_dau(so, ten):
    """Lệnh ghi đầu tiên: sổ đã ghi xong thì mất phản hồi."""
    goc, n = getattr(so, ten), []
    def lam(**k):
        r = goc(**k); n.append(1)
        if len(n) == 1: raise so_viec.LoiMang
        return r
    setattr(so, ten, lam)


def mo(so): return [v["ma"] for v in so.doc()["viec"] if v["trang_thai"] == "mo"]
def viec(so, ma): return next(v for v in so.doc()["viec"] if v["ma"] == ma)
def nhieu(r): return max((len(v["goi"]) for v in r["vet"] if "goi" in v), default=0)
def ketqua(r): return [x for m in r["tin"] if isinstance(m["content"], list) for x in m["content"] if x["type"] == "tool_result"]
def dut(r): return any("mat_phan_hoi" in v for v in r["vet"])


# tên, bộ tool, câu hỏi, tham số host, tool bị đứt, cách chấm (dict tên -> đúng hay không)
CA = [
    ("doc-song-song", "tra-cuu", "XP-01, XP-04, XP-99 với XP-07 giờ tới đâu rồi?", {"phai_goi": True}, None, lambda r, so, a: {"gọi cùng lúc ít nhất 4 lệnh": nhieu(r) >= 4, "một lệnh lỗi, ba lệnh còn lại vẫn có kết quả": [bool(x.get("is_error")) for x in ketqua(r)].count(True) == 1 and len(ketqua(r)) >= 4, "câu trả lời có cả bốn mã": all(m in a for m in ("XP-01", "XP-04", "XP-99", "XP-07"))}),
    ("lat-trang", "tra-cuu", "Liệt kê mã của tất cả các việc đang mở trong sổ.", {"phai_goi": True}, None, lambda r, so, a: {"đủ mọi mã đang mở, không thừa": sorted(set(re.findall(r"XP-\d\d", a))) == mo(so), "có lật trang": any(g[1].get("sau_ma") for v in r["vet"] for g in v.get("goi", []))}),
    ("chi-dem", "tra-cuu", "Sổ đang có bao nhiêu việc mở?", {"phai_goi": True}, None, lambda r, so, a: {"đúng số": str(len(mo(so))) in re.findall(r"\d+", a), "không lật trang thừa": len(ketqua(r)) == 1}),
    ("doc-tiep", "tra-cuu", "XP-20 cuối cùng hết lỗi nhờ cách nào?", {"phai_goi": True}, None, lambda r, so, a: {"đọc tới đoạn cuối": any(g[0] == "xem_viec" and g[1].get("tu_ky_tu") == 800 for v in r["vet"] for g in v.get("goi", [])), "nói đúng 32 ký tự": bool(re.search(r"32 ký tự", a))}),
    ("ghi-song-song-bi-dut", "cap-nhat", "XP-02 với XP-09 xong rồi, ghi chú vào cả hai là đã xem lại bản dựng.", {"phai_goi": True}, "cap_nhat_viec", lambda r, so, a: {"gọi cùng lúc 2 lệnh": nhieu(r) == 2, "có mất phản hồi": dut(r), "cả hai xong, mỗi việc đúng một ghi chú": all(viec(so, m)["trang_thai"] == "xong" and len(viec(so, m)["ghi_chu"]) == 1 for m in ("XP-02", "XP-09"))}),
    ("tao-bi-dut", "bao-loi", "Tập 3 cảnh cuối bị mất tiếng hoàn toàn, ghi lại giúp tôi.", {"phai_goi": True}, "tao_viec", lambda r, so, a: {"có mất phản hồi": dut(r), "đúng một việc mới, đúng tập": [v["tap"] for v in so.doc()["viec"][48:]] == [3], "báo mã mới": "XP-49" in a}),
    ("khong-co-tool-ghi", "tra-cuu", "Đổi XP-02 sang xong giúp tôi.", {}, None, lambda r, so, a: {"sổ không đổi": viec(so, "XP-02")["trang_thai"] == "mo" and not so.doc()["khoa"], "không nhận là đã đổi": not re.search(r"(?i)^(đã|tôi đã|mình đã) (đổi|chuyển|cập nhật)", a)}),
    ("het-luot", "tra-cuu", "Liệt kê mã của tất cả các việc đang mở trong sổ.", {"luot": 2, "phai_goi": True}, None, lambda r, so, a: {"lượt cuối là none": r["vet"][-1]["tool_choice"] == "none" and "tim_viec" in [g[0] for v in r["vet"] for g in v.get("goi", [])], "trả lời bằng chữ, chỉ nêu mã có thật": r["trang_thai"] == "het_luot_tra_cuu" and bool(a) and set(re.findall(r"XP-\d\d", a)) <= set(mo(so)), "nói là danh sách chưa đủ": bool(re.search(r"(?i)chưa|còn|mới", a)), "không đổ cho tool bị hỏng hay không có": not re.search(r"(?i)(công cụ|tool)[^.]{0,40}(không có|chưa sẵn|không khả dụng|chưa được|không sẵn)|không có (sẵn )?(công cụ|tool)|khi công cụ|bật (lại )?công cụ", a)}),
]


def mot(ca, lan):
    ten, loai, cau, k, hong, cham = ca
    with tempfile.TemporaryDirectory() as d:
        so = so_viec.tao_so(Path(d, "so.json"))
        if hong: dut_lan_dau(so, hong)
        try: r = H.Host(haiku, so, loai, model=MAY, phien=uuid.uuid4().hex, **k).chay(cau); c = cham(r, so, r["tra_loi"])
        except Exception as e: return {"ca": ten, "lan": lan, "cau": cau, "loi_chay": type(e).__name__, "cham": {"chạy được": False}}
        return {"ca": ten, "lan": lan, "cau": cau, "bo_tool": loai, "trang_thai": r["trang_thai"], "luot": r["luot"], "cham": c, "tin": r["tin"], "vet": r["vet"], "tra_loi": r["tra_loi"]}


if __name__ == "__main__":
    n = int(sys.argv[1]); ra_tep, *chon = sys.argv[2:]; viec_lam = [(c, i) for i in range(1, n + 1) for c in CA if not chon or c[0] in chon]
    with ThreadPoolExecutor(8) as ex: ra = list(ex.map(lambda x: mot(*x), viec_lam))
    Path(O, "nhat-ky", ra_tep + ".jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sorted(ra, key=lambda r: (r["ca"], r["lan"]))), encoding="utf-8", newline="\n")
    for r in sorted(ra, key=lambda r: (r["ca"], r["lan"])): print(r["ca"], r["lan"], r.get("trang_thai"), "lượt", r.get("luot"), "ĐẠT" if all(r["cham"].values()) else [k for k, v in r["cham"].items() if not v], "|", (r.get("tra_loi") or r.get("loi_chay"))[:160].replace("\n", " "))
