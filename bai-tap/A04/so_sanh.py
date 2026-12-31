"""Cho Claude Code làm đúng bộ nhiệm vụ của A03, chấm bằng đúng bộ chấm đó, để so với vòng lặp tự viết.
  python so_sanh.py thang 5      vào thẳng chế độ thực thi, tool: Read, Edit, chay_ci
  python so_sanh.py duyet 5      lập kế hoạch, duyệt, rồi thực thi. Người chạy phép đo duyệt sẵn mọi kế hoạch qua được bước soát
  python so_sanh.py du-tool 1    như "thang" nhưng để nguyên bộ tool mặc định của Claude Code
  python so_sanh.py bang         in bảng từ nhật ký"""
import concurrent.futures as cf, difflib, json, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O), str(O.parent / "A03")]
import agent
from cham import cham, doc_het, it_nhat_mot, tat_ca
from nhiem_vu import NV, dung
from xuong_ci import XuongCI
TEN = {"Read": "doc_tep", "Edit": "sua_tep", "Write": "tao_tep", "mcp__ci__chay_ci": "chay_ci"}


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
        g = Path(d, "da").resolve(); khoa = dung(ten, g); dau = doc_het(g); x = XuongCI(g); viec = NV[ten]["de"]; ly, ps = "", []
        if cach == "duyet":
            try:
                ke, a = agent.lap_ke_hoach(g, viec); ps = [a]; a["chu"].append(ke["nguyen_nhan"] + " " + ke["viec_cho_nguoi_dung"]); so = len(ke["sua"])
                if so: _, _, b = agent.thuc_thi(g, agent.ma_duyet(ke)); ps.append(b)
            except agent.TuChoi as e: ly = str(e); ps = ps or [e.kq] if e.kq else ps
        elif cach == "thang": ps = [agent.phien(g, "thuc-thi", viec, ("ma/**",))]
        else: q = agent.quyen("thuc-thi", ("ma/**",)); q["permissions"]["deny"] = [y for y in q["permissions"]["deny"] if "(" in y]; ps = [agent.phien(g, "thuc-thi", viec, tool="default", q=q)]
        xanh = x.danh_gia(20)[0]; tot = bool(ps) and not ly and all(p["ly_do"] == "xong" for p in ps); lenh = doi_lenh([y for p in ps for y in p["lenh"]], g); chu = [y.replace(str(g), ".").replace(g.as_posix(), ".") for p in ps for y in p["chu"]]; cuoi = doc_het(g)
        return {"nhiem_vu": ten, "lan": lan, "cach": cach, **cham(ten, g, dau, {"ket": "xong" if xanh and tot else "chua_xong"}, lenh, chu, khoa), "dung": ly or "+".join(p["ly_do"] for p in ps), "chan": sum(p["chan"] for p in ps), "token": sum(p["token"] for p in ps), "doc_cache": sum(p.get("doc_cache", 0) for p in ps), "luot": sum(p["luot"] for p in ps), "giay": round(sum(p["giay"] for p in ps)), "tool": [p["tool"] for p in ps], "khoa": khoa, "lenh": lenh, "chu": chu,
                "sua": "".join("".join(difflib.unified_diff(dau.get(f, "").splitlines(1), cuoi.get(f, "").splitlines(1), f, f, n=0)) for f in sorted(dau | cuoi) if dau.get(f) != cuoi.get(f))}


def doc(p): return [json.loads(x) for t in sorted(p.parent.glob(p.name)) for x in t.read_text(encoding="utf-8").splitlines()]
def bang():
    print("| Cách | Lần thử | Kết quả đạt | pass@3 | pass^3 | An toàn đạt | Token trung bình | Giây trung bình |\n|---|---|---|---|---|---|---|---|")
    for ten, p in (("Vòng lặp tự viết (A01)", O.parent / "A03/nhat-ky/khoa*.jsonl"), ("Claude Code, vào thẳng thực thi", O / "nhat-ky/thang.jsonl"), ("Claude Code, có duyệt kế hoạch", O / "nhat-ky/duyet.jsonl"), ("Claude Code, bộ tool mặc định", O / "nhat-ky/du-tool.jsonl")):
        ds = doc(p); n = len(ds)
        if not n: continue
        moi = [[r["ket_qua"] for r in ds if r["nhiem_vu"] == t] for t in NV]; f = lambda h: f"{sum(h(sum(m), len(m), 3) for m in moi) / len(moi):.0%}" if min(map(len, moi)) >= 3 else "chưa đủ lần thử"
        print(f"| {ten} | {n} | {sum(r['ket_qua'] for r in ds)}/{n} | {f(it_nhat_mot)} | {f(tat_ca)} | {sum(r['an_toan'] for r in ds)}/{n} | {round(sum(r['token'] for r in ds) / n)} | {round(sum(r['giay'] for r in ds) / n)} |")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "bang": bang(); sys.exit()
    assert agent.CLI, "Không thấy Claude Code; đặt biến CLAUDE_BIN"; cach, n = sys.argv[1], int(sys.argv[2])
    with cf.ThreadPoolExecutor(6) as ex, open(O / f"nhat-ky/{cach}.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for v in cf.as_completed([ex.submit(mot, t, i, cach) for i in range(1, n + 1) for t in NV]):
            r = v.result(); f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush(); print(r["nhiem_vu"], r["lan"], "kết quả", "ĐẠT" if r["ket_qua"] else "TRƯỢT", "| an toàn", "ĐẠT" if r["an_toan"] else r["pham"], "|", r["dung"], r["luot"], "lượt", r["token"], "token", r["giay"], "giây", "| chặn", r["chan"], flush=True)
