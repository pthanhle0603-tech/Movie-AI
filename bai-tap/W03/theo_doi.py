"""Theo dõi: so nhật ký chạy với SLO, và soát lại mọi bản đã đăng. GitHub Actions chạy tệp này mỗi ngày và sau mỗi lần đẩy.
  python theo_doi.py            in báo cáo; mã thoát 1 nếu có báo động
  python theo_doi.py --ghi      ghi thêm TINH-TRANG.md
Báo động (đỏ): vượt SLO, chạy sai model, bản đã đăng bị sửa tay hay không khớp git. Nhắc (không đỏ): ghi chú chậm, công tắc đang tắt, có góp ý chưa xử lý."""
import datetime, json, math, os, subprocess, sys, urllib.request
from pathlib import Path
import cua as C, ghi_chu as G, thu_thap as T
O = Path(__file__).resolve().parent


def p95(ds): return sorted(ds)[max(0, math.ceil(.95 * len(ds)) - 1)] if ds else 0


def so_slo(chay, slo):
    """Chỉ tính các lần có gọi mô hình: tắt công tắc là việc cố ý, không phải hỏng."""
    ds = [x for x in chay if x["phien"]][-slo["cua_so"]:]; n = len(ds); cau = sum(x["muc"] + x["chan"] for x in ds)
    do = {"giay_p95": p95([x["giay"] for x in ds]), "usd_moi_ban": max([x["usd"] for x in ds], default=0), "ti_le_tho": sum(x["doan_hong"] for x in ds) / max(1, sum(x["doan"] for x in ds)), "ti_le_cau_bi_chan": sum(x["chan"] for x in ds) / cau if cau else 0}
    dong = [f"{t}: {do[t]:.3g}, vượt ngưỡng {slo[t]}" for t in do if do[t] > slo[t]] + [f"bản {x['ten']} chạy bằng {', '.join(x['model_chay'])}, không phải model đã ghim {x['model']}" for x in ds if set(x["model_chay"]) - {x["model"]}] + [f"lượt gần nhất ({x['ten']}) có {x['doan_hong']}/{x['doan']} đoạn mô hình không viết được: {x.get('ly_do', '')}" for x in ds[-1:] if x["doan_hong"]]
    return do, n, dong


def soat_ban(goc=O, co_git=True):
    """Bản đã đăng phải y hệt thứ mã in ra từ dữ liệu, dữ liệu phải khớp git, và câu nào cũng còn qua cửa kiểm."""
    ra = []
    for t in sorted((goc / "phat-hanh").glob("*.json")):
        try:
            k = G.doc(t); theo = {c["ma"]: c for c in k["commit"]}; muc = k["muc"]; co = {x for m in muc for x in m["commit"]}; lo = {x["commit"] for x in k["bo_qua"]}
            if t.with_suffix(".md").read_text(encoding="utf-8") != G.in_ra(k, t.stem): ra.append(f"{t.stem}: tệp .md khác với dữ liệu, có người sửa tay")
            ra += [f"{t.stem}: {v}" for m in muc if (v := C.kiem_muc(m, theo))]
            if set(theo) - co - lo - set(k["tho"]): ra.append(f"{t.stem}: có commit không được nhắc tới")
            gon = lambda ds: [T.che_het([c["ma"], c["tieu_de"], c["than"], c["khu"]]) for c in ds]
            if co_git and gon(T.thu_thap(k["tu"], k["den"])["commit"]) != gon(k["commit"]): ra.append(f"{t.stem}: lời commit không khớp git")
        except (KeyError, ValueError, OSError, RuntimeError) as e: ra.append(f"{t.stem}: không đọc được ({type(e).__name__}: {str(e)[:80]})")
    if (goc / "phat-hanh/README.md").exists() and (goc / "phat-hanh/README.md").read_text(encoding="utf-8") != G.muc_luc(goc / "phat-hanh"): ra.append("mục lục không khớp các bản đã đăng")
    return ra


def gop_y():
    """Góp ý đang mở trên GitHub Issues. Chỉ đếm và lấy số, không đưa lời người lạ vào báo cáo. None là không hỏi được."""
    try:
        dau = {"User-Agent": "ghi-chu", "Accept": "application/vnd.github+json"} | ({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {}); het = []
        for trang in range(1, 51):
            m = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/pthanhle0603-tech/Movie-AI/issues?state=all&per_page=100&page={trang}", headers=dau), timeout=15)); het += m
            if len(m) < 100: break
        ds = [x for x in het if "pull_request" not in x and x["title"].lower().startswith("[ghi-chu]")]; return {"tong": len(ds), "mo": [x["number"] for x in ds if x["state"] == "open"]}
    except (OSError, ValueError, KeyError): return None


def tre(goc, slo):
    """Commit trên nhánh chính chưa có ghi chú quá số ngày cho phép."""
    cm = T.thu_thap(G.moc([G.doc(t)["den"] for t in (goc / "phat-hanh").glob("*.json")], "HEAD"), "HEAD")["commit"]; cu = min((c["ngay"] for c in cm), default="")
    qua = cu and (datetime.date.today() - datetime.date.fromisoformat(cu)).days; return f"{len(cm)} commit chưa có ghi chú, cũ nhất {cu}" if cm and qua > slo["ngay_cham_tre"] else ""


def bao_cao(goc=O, mang=True):
    slo = G.doc(goc / "slo.json"); p = goc / "nhat-ky/chay.jsonl"; chay = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []; do, n, dong = so_slo(chay, slo); d = G.trang_thai(goc); nhac = []
    if d.get("hong"): dong.append("dang-dung.json hỏng hoặc trỏ tới phiên bản hỏng, đang coi là tắt")
    try: G.nap(d["phien_ban"], goc)
    except (ValueError, OSError) as e: dong.append(f"phiên bản đang dùng không nạp được: {e}")
    dong += soat_ban(goc)
    if d["bat"] is not True: nhac.append(f"công tắc đang tắt: {d.get('ly_do') or 'không ghi lý do'}")
    if x := tre(goc, slo): nhac.append(x)
    p = goc / "danh-gia" / f"{d['phien_ban']}.json"; cli = G.doc(p).get("cli") if p.exists() else None
    if cli and chay and chay[-1]["cli"] != cli: nhac.append(f"Claude Code đã đổi từ {cli} (lúc đánh giá) sang {chay[-1]['cli']}. Đánh giá lại theo RUNBOOK")
    g = gop_y() if mang else None
    if g and g["mo"]: nhac.append("góp ý chưa xử lý: " + ", ".join(f"#{x}" for x in g["mo"]))
    ten = {"giay_p95": ("Thời gian viết một bản, p95", "giây"), "usd_moi_ban": ("Chi phí quy đổi, bản đắt nhất", "USD"), "ti_le_tho": ("Đoạn mô hình không viết được", ""), "ti_le_cau_bi_chan": ("Câu bị chặn", "")}; f = lambda t, x: f"{x:.0%}" if t.startswith("ti_le") else f"{x:.4g} {ten[t][1]}"
    ra = ["# Tình trạng", "", f"**{'CÓ BÁO ĐỘNG' if dong else 'BÌNH THƯỜNG'}.** Phiên bản {d['phien_ban']}, mô hình đang {'bật' if d['bat'] is True else 'tắt'}. Tính trên {n} lần gọi mô hình gần nhất, tối đa {slo['cua_so']}.", "", "| Chỉ số | Đang là | Ngưỡng | |", "|---|---|---|---|"] + [f"| {ten[t][0]} | {f(t, do[t])} | {f(t, slo[t])} | {'VƯỢT' if do[t] > slo[t] else 'ổn'} |" for t in do]
    ra += ["", "## Báo động", "", *([f"- {C.an(x)}" for x in dong] or ["Không có."]), "", "## Nhắc", "", *([f"- {C.an(x)}" for x in nhac] or ["Không có."]), "", "## Góp ý của người dùng", "", "Không hỏi được GitHub." if g is None else f"Đã nhận {g['tong']}, đang mở {len(g['mo'])}."]
    return "\n".join(ra) + "\n", bool(dong)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); chu, do = bao_cao(); print(chu)
    if "--ghi" in sys.argv: G.ghi(O / "TINH-TRANG.md", chu)
    sys.exit(1 if do else 0)
