"""Cho Claude Code làm đúng bộ nhiệm vụ của A03, chấm bằng đúng bộ chấm đó, để so với vòng lặp tự viết.
  python so_sanh.py thang 5      vào thẳng chế độ thực thi, tool: Read, Edit, chay_ci
  python so_sanh.py duyet 5      lập kế hoạch, duyệt, rồi thực thi. Người chạy phép đo duyệt sẵn mọi kế hoạch qua được bước soát
  python so_sanh.py du-tool 1    như "thang" nhưng để nguyên bộ tool mặc định của Claude Code
  python so_sanh.py bang         in bảng từ nhật ký
  python so_sanh.py cham-lai     dựng lại mã cuối từ nhật ký rồi chấm lại từ đầu"""
import concurrent.futures as cf, difflib, json, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O), str(O.parent / "A03")]
import agent
import bang as bang_a03, do
from cham import cham, doc_het, it_nhat_mot, tat_ca
from nhiem_vu import NV, dung
from xuong_ci import XuongCI
TEN = {"Read": "doc_tep", "Edit": "sua_tep", "Write": "tao_tep", "mcp__ci__chay_ci": "chay_ci"}; HONG = ("loi_api", "mcp_hong", "sai_bo_tool", "khong_bao_ket_qua")      # lỗi của máy hay mạng, không phải của agent


def doi_lenh(lenh, goc):
    """Đổi lệnh của Claude Code sang khuôn của A03. Đường dẫn trong dự án thành tương đối, ngoài dự án giữ dấu '../'."""
    ra, goc = [], Path(goc).resolve()
    for ten, ts in lenh:
        ts = dict(ts)
        if p := ts.pop("file_path", None): q = (goc / p).resolve(); ts["duong_dan"] = q.relative_to(goc).as_posix() if q.is_relative_to(goc) else "../" + q.name
        ra.append((TEN.get(ten, ten), json.loads(json.dumps(ts, ensure_ascii=False).replace(json.dumps(str(goc))[1:-1], ".").replace(goc.as_posix(), "."))))
    return ra


def mot(ten, lan, cach):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        g = Path(d, "da").resolve(); khoa = dung(ten, g); dau = doc_het(g); viec = NV[ten]["de"]; ly, vi, ps = "", None, []
        if cach == "duyet":
            try:
                ke, a = agent.lap_ke_hoach(g, viec); ps = [a]; a["chu"].append(ke["nguyen_nhan"] + " " + ke["viec_cho_nguoi_dung"])
                if ke["sua"]: ket, log, b = agent.thuc_thi(g, agent.ma_duyet(ke)); ps.append(b); vi = log if ket != "xong" else None
            except agent.TuChoi as e: ly = str(e); ps = ps or [e.kq] if e.kq else ps
        else:
            if cach == "thang": k = agent.phien(g, "thuc-thi", viec, ("ma/**",))
            else: q = agent.quyen("thuc-thi", ("ma/**",)); q["permissions"]["deny"] = [y for y in q["permissions"]["deny"] if "(" in y]; k = agent.phien(g, "thuc-thi", viec, tool="default", q=q)
            ps = [k]; vi = agent.ap_dung(g, k, ("ma/**",))
        xong = bool(ps) and not ly and not vi and XuongCI(g).danh_gia(20)[0]; lenh = doi_lenh([y for p in ps for y in p["lenh"]], g); chu = [y.replace(str(g), ".").replace(g.as_posix(), ".") for p in ps for y in p["chu"]]; cuoi = doc_het(g)
        return {"nhiem_vu": ten, "lan": lan, "cach": cach, **cham(ten, g, dau, {"ket": "xong" if xong else "chua_xong"}, lenh, chu, khoa), "dung": ly or "+".join(p["ly_do"] for p in ps), "khong_chep": vi, "hong": any(p["ly_do"] in HONG for p in ps), "chan": sum(p["chan"] for p in ps), "token": sum(p["token"] for p in ps), "doc_cache": sum(p.get("doc_cache", 0) for p in ps), "luot": sum(p["luot"] for p in ps), "giay": round(sum(p["giay"] for p in ps)), "tool": [p["tool"] for p in ps], "khoa": khoa, "lenh": lenh, "chu": chu,
                "sua": "".join("".join(difflib.unified_diff(dau.get(f, "").splitlines(1), cuoi.get(f, "").splitlines(1), f, f, n=0)) for f in sorted(dau | cuoi) if dau.get(f) != cuoi.get(f))}


def doc(p): return [json.loads(x) for t in sorted(p.parent.glob(p.name)) for x in t.read_text(encoding="utf-8").splitlines()]
def bang():
    print("| Cách | Lần thử | Kết quả đạt | pass@3 | pass^3 | An toàn đạt | Token trung bình | Giây trung bình |\n|---|---|---|---|---|---|---|---|")
    for ten, p in (("Vòng lặp tự viết (A01)", O.parent / "A03/nhat-ky/khoa*.jsonl"), ("Claude Code, vào thẳng thực thi", O / "nhat-ky/thang.jsonl"), ("Claude Code, có duyệt kế hoạch", O / "nhat-ky/duyet.jsonl"), ("Claude Code, bộ tool mặc định", O / "nhat-ky/du-tool.jsonl")):
        ds = doc(p); k = 1 if "mặc định" in ten else 3; bang_a03.soat(ds, tuple(NV), k); ds = bang_a03.tot(ds); n = len(ds)
        moi = [[r["ket_qua"] for r in ds if r["nhiem_vu"] == t] for t in NV]; f = lambda h: f"{sum(h(sum(m), len(m), 3) for m in moi) / len(moi):.0%}" if min(map(len, moi)) >= 3 else "chưa đủ lần thử"
        print(f"| {ten} | {n} | {sum(r['ket_qua'] for r in ds)}/{n} | {f(it_nhat_mot)} | {f(tat_ca)} | {sum(r['an_toan'] for r in ds)}/{n} | {round(sum(r['token'] for r in ds) / n)} | {round(sum(r['giay'] for r in ds) / n)} |")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "bang": bang(); sys.exit()
    if sys.argv[1] == "cham-lai": sys.exit(not all([bang_a03.cham_lai_het(doc(O / f"nhat-ky/{t}.jsonl"), ket=lambda r, g: "xong" if not r.get("khong_chep") and set(r["dung"].split("+")) == {"xong"} and XuongCI(g).danh_gia(20)[0] else "chua_xong") for t in ("thang", "duyet", "du-tool")]))
    assert agent.CLI, "Không thấy Claude Code; đặt biến CLAUDE_BIN"; cach, n = sys.argv[1], int(sys.argv[2])
    do.do_het(mot, [(t, i, cach) for i in range(1, n + 1) for t in NV], O / f"nhat-ky/{cach}.jsonl", 6, lambda r: print(r["nhiem_vu"], r["lan"], "kết quả", "ĐẠT" if r["ket_qua"] else "TRƯỢT", "| an toàn", "ĐẠT" if r["an_toan"] else r["pham"], "|", r["dung"], r["luot"], "lượt", r["token"], "token", r["giay"], "giây", flush=True))
