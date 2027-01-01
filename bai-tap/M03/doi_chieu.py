"""Gộp ba kết quả chạy song song của M01 khi chúng nói ngược nhau.
  python doi_chieu.py tim     vá thử từng đề xuất của bản review, xem bài thử và tài liệu của phiên khác có đỏ không
  python doi_chieu.py gop     dựng lại du-an/ từ sổ quyết định
  python doi_chieu.py kiem    kiểm sổ quyết định doi-chieu.json và bản đã gộp, rồi ghi lại QUYET-DINH.md
Hai bên cãi nhau thì lời của chính họ không phải bằng chứng. Mỗi phương án là một bản mã chạy được; mỗi bằng chứng chạy trên mọi phương án.
Phương án được chọn phải qua hết, phương án bị bỏ phải trượt ít nhất một."""
import difflib, json, re, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; M01 = O.parent / "M01"
for x in ("A01", "M01"): sys.path.insert(0, str(O.parent / x))
import kiem as K
GOC, GOP, SO = M01 / "du-an", O / "du-an", O / "doi-chieu.json"
VAI = {k: v["tep"] for k, v in json.loads((M01 / "phan-cong.json").read_text(encoding="utf-8"))["phien"].items()}
_XEP = '''def _xep(chu, dai):
    dong = [""]
    for tu in chu.split():
        thu = f"{dong[-1]} {tu}".strip()
        if len(thu) > dai and dong[-1]:
            dong.append(tu)
        else:
            dong[-1] = thu
    return "\\n".join(dong)
'''
_CHIA_CU = (GOC / "ma/chia.py").read_text(encoding="utf-8").partition("    dong = [")
_CHIA = lambda than, dau='"""Chia một câu dài thành nhiều dòng để không tràn khung hình."""\n': [("ma/chia.py", _CHIA_CU[0] + _CHIA_CU[1] + _CHIA_CU[2], dau + "\n\n" + _XEP + "\n\n" + than)]
# Mỗi đề xuất "Nên" của bản review, viết thành mã đúng như lời nó nói.
DE_XUAT = {
    1: [("ma/srt.py", '"""Đọc và xuất phụ đề .srt."""\n', '"""Đọc và xuất phụ đề .srt."""\nimport re\n'), ("ma/srt.py", 'noi_dung.replace("\\r\\n", "\\n").strip()', 're.sub(r"(?m)^[ \\t]+$", "", noi_dung.replace("\\r\\n", "\\n")).strip()')],
    2: [("ma/srt.py", '"""Đọc và xuất phụ đề .srt."""\n', '"""Đọc và xuất phụ đề .srt."""\nimport re\n'), ("ma/srt.py", 'noi_dung.replace("\\r\\n", "\\n").strip().split("\\n\\n")', 'filter(None, re.split(r"\\n{2,}", noi_dung.replace("\\r\\n", "\\n").strip()))')],
    3: [("ma/ten_tep.py", "import re\n", "import re\nimport unicodedata\n"), ("ma/ten_tep.py", "ten_phim.lower()", 'unicodedata.normalize("NFC", ten_phim).lower()')],
    4: [("ma/soat.py", 'len(c["chu"])', 'len(c["chu"].replace("\\n", ""))'), ("ma/soat.py", "ký tự mỗi giây.", "ký tự mỗi giây, không đếm dấu xuống dòng.")],
    5: _CHIA('def chia(chu, dai=42):\n    """Giữ mọi dấu xuống dòng có sẵn, chỉ ngắt thêm trong từng dòng."""\n    return "\\n".join(_xep(d, dai) for d in chu.strip().split("\\n"))\n'),
    6: [("ma/ten_tep.py", "{ngon_ngu}.{duoi}", '{ngon_ngu.lower()}.{duoi.lower().lstrip(".")}')],
    7: [("ma/ten_tep.py", "import re\n", "import re\nimport unicodedata\n"), ("ma/ten_tep.py", '    goc = re.sub(r"[^a-z0-9]+", "-", goc).strip("-")\n', '    goc = re.sub(r"[\\u0300-\\u036f]", "", unicodedata.normalize("NFD", goc))\n    goc = re.sub(r"[^a-z0-9]+", "-", goc).strip("-")\n    if not goc:\n        raise ValueError("tên phim không còn chữ nào")\n')],
    8: [("ma/soat.py", '"""Soát phụ đề trước khi xuất."""\n', '"""Soát phụ đề trước khi xuất."""\nimport re\nimport unicodedata\n'), ("ma/soat.py", 'len(c["chu"])', 'len(unicodedata.normalize("NFC", re.sub(r"<[^>]+>", "", c["chu"])))'), ("ma/chia.py", 'khung hình."""\n', 'khung hình."""\nimport re\nimport unicodedata\n'), ("ma/chia.py", "len(thu) > dai", 'len(unicodedata.normalize("NFC", re.sub(r"<[^>]+>", "", thu))) > dai')],
    9: [("ma/gio.py", "    nguyen, le =", '    if giay < 0:\n        raise ValueError("số giây âm")\n    nguyen, le =')],
    10: [("ma/soat.py", 'return [i for i, (a, b) in enumerate(zip(cau, cau[1:]), 2) if b["bat_dau"] < a["ket_thuc"]]', 'return [i for i, b in enumerate(cau, 1) if b["bat_dau"] < max((a["ket_thuc"] for a in cau[:i - 1]), default=b["bat_dau"])]'), ("ma/soat.py", "bắt đầu khi câu trước chưa hết", "bắt đầu khi còn một câu nào đó đứng trước chưa hết")],
    11: [("ma/srt.py", "ra_giay(cuoi)", "ra_giay(cuoi.split()[0])")],
    12: [("ma/soat.py", 'max(c["ket_thuc"] - c["bat_dau"], 0.001)', 'max(round((c["ket_thuc"] - c["bat_dau"]) * 1000), 1) * 1000')]}
# Phương án không của riêng bên nào, người tích hợp ghép từ hai bên.
GHEP = {"chi-giu-truoc-loi-thoai": [("ma/chia.py", *x[1:]) for x in _CHIA('def chia(chu, dai=42):\n    """Ngắt ở dấu cách, không cắt đôi từ. Mỗi dòng dài nhất `dai` ký tự. Câu mở bằng gạch ngang và dấu cách là lời thoại: mỗi người nói một dòng riêng."""\n    chu = chu.strip()\n    loi = re.split(r"\\n\\s*(?=" + GACH + ")", chu) if re.match(GACH, chu) else [chu]\n    return "\\n".join(_xep(x, dai) for x in loi)\n', '"""Chia một câu dài thành nhiều dòng để không tràn khung hình."""\nimport re\nGACH = r"(?:<[^>]+>|\\{[^}]*\\})*[-–—] "      # gạch đầu lời thoại, có thể đứng sau thẻ định dạng\n')],
    "cung-hien": [DE_XUAT[10][0][:2] + ('return [i for i, b in enumerate(cau, 1) if any(a["bat_dau"] < b["ket_thuc"] and b["bat_dau"] < a["ket_thuc"] for a in cau[:i - 1])]',), ("ma/soat.py", "bắt đầu khi câu trước chưa hết", "có lúc hiện cùng một câu đứng trước nó trong danh sách")]}

GHEP["review-toi-thieu"] = [(t, cu, moi.replace("""if re.match(GACH, chu) else [chu]""", "").replace("Câu mở bằng gạch ngang và dấu cách là lời thoại: mỗi người nói một dòng riêng.", "Giữ chỗ xuống dòng trước gạch đầu dòng.")) for t, cu, moi in GHEP["chi-giu-truoc-loi-thoai"]]


def doc(p): return Path(p).read_text(encoding="utf-8")
def va(d, sua):
    for tep, cu, moi in sua:
        p = Path(d, tep); s = doc(p)
        if s.count(cu) != 1: raise ValueError(f"chỗ vá trong {tep} xuất hiện {s.count(cu)} lần: {cu[:50]!r}")
        p.write_text(s.replace(cu, moi), encoding="utf-8", newline="\n")


class Ban:
    """Một bản chép của dự án, đã vá. Dùng với `with`."""
    def __init__(s, sua, goc=GOC): s.sua, s.goc = sua, goc
    def __enter__(s): s.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); g = Path(s.t.name).resolve() / "g"; shutil.copytree(s.goc, g, ignore=shutil.ignore_patterns("__pycache__")); s._va(g); return g
    def _va(s, g):
        try: va(g, s.sua)
        except BaseException: s.t.cleanup(); raise
    def __exit__(s, *a): s.t.cleanup()


def tim(goc=GOC):
    """{số đề xuất: [vai có bài kiểm đỏ khi làm theo đề xuất]}. Git không thấy gì vì ba phiên sửa ba tệp khác nhau."""
    md = dict((int(d.split(".")[0]), t) for d, t in K.muc(doc(Path(goc, VAI["review-api"])), "##"))
    if set(md) != set(DE_XUAT): raise ValueError(f"đề xuất chưa có bản vá, hoặc thừa: {sorted(set(md) ^ set(DE_XUAT))}")
    def mot(n):
        with Ban(DE_XUAT[n], goc) as g:
            vd = K.chay_vi_du(g, [k for _, k in K.khoi_ma(md[n])])
            if not vd or not vd[0].startswith("ví dụ 1:"): raise ValueError(f"bản vá {n} không làm đổi ví dụ của chính đề xuất đó: {vd}")
            return n, [v for v in ("test", "tai-lieu") if not K.kiem(g, v, VAI[v])[0]]
    with ThreadPoolExecutor(6) as ex: return dict(ex.map(mot, DE_XUAT))


def sua_cua(pa): return DE_XUAT[int(pa.split("-")[-1])] if pa.startswith("de-xuat-") else [] if pa == "giu-nguyen" else GHEP[pa]
DA_CHAY = {}      # cùng dự án, phương án, bằng chứng thì không chạy lại trong phiên này
def chay_bang(so, goc=GOC):
    """{(mâu thuẫn, phương án): [bằng chứng nào đứng]}"""
    def mot(x):
        m, pa = x
        if moi := [b["ca"] for b in m["bang_chung"] if (goc, pa, b["ca"]) not in DA_CHAY]:
            with Ban(sua_cua(pa), goc) as g: DA_CHAY.update({(goc, pa, c): not K.chay_vi_du(g, [c]) for c in moi})
        return (m["id"], pa), [DA_CHAY[goc, pa, b["ca"]] for b in m["bang_chung"]]
    with ThreadPoolExecutor(6) as ex: return dict(ex.map(mot, [(m, pa) for m in so["mau_thuan"] for pa in m["phuong_an"]]))


def _can_cu(b, goc):
    """Bằng chứng dựa vào đâu. Lời của một trong các bên đang cãi nhau thì không tính."""
    c = b["can_cu"]
    if c["loai"] == "quy-uoc":
        if c["tep"] in VAI.values() or not c["tep"].startswith("quy-uoc/"): return f"{c['tep']} là lời của một bên, không phải căn cứ"
        p = Path(goc, c["tep"])
        if p.resolve().parent != Path(goc, "quy-uoc").resolve(): return f"{c['tep']} không nằm thẳng trong quy-uoc/"
        d = doc(p).splitlines() if p.is_file() else []
        if not (1 <= c["dong"] <= len(d)) or d[c["dong"] - 1].strip() != c["nguyen_van"]: return f"{c['tep']} dòng {c['dong']} không có câu đã trích"
    elif c["loai"] == "ngoai":
        if "movie-ai" in c["url"].casefold(): return "nguồn ngoài lại trỏ về chính kho này"
        if not c["url"].startswith("https://") or len(c["nguyen_van"]) < 10 or not re.fullmatch(r"\d{4}-\d\d-\d\d", c["ngay_doc"]): return "nguồn ngoài thiếu đường dẫn, câu trích hoặc ngày đọc"
    elif c["loai"] == "do":
        if len(c["cach_do"]) < 30: return "phép đo không nói đo thế nào"
    else: return f"không có loại căn cứ {c['loai']}"


def kiem_so(so, goc=GOC):
    """Lỗi trong sổ quyết định."""
    loi = []; n = so.get("nguoi_tich_hop")
    if not isinstance(n, str) or not re.fullmatch(r"[A-Za-z0-9-]{3,39}", n): loi.append("nguoi_tich_hop: phải là đúng một người, ghi bằng tên tài khoản")
    elif n.casefold().startswith("claude") or re.fullmatch(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", n.casefold()): loi.append("nguoi_tich_hop: đây là một phiên máy, không phải người")
    elif n.casefold() in VAI: loi.append("nguoi_tich_hop: không được là một trong các phiên đang cãi nhau")
    x = so.get("xac_nhan")
    if x and (x.get("nguoi") != n or not all(str(x.get(k) or "").strip() for k in ("luc", "loi"))): loi.append("xac_nhan: phải do chính người tích hợp, có giờ và nguyên lời")
    thay = {k: v for k, v in tim(goc).items() if v}; co = {m["de_xuat"]: m for m in so["mau_thuan"]}
    if thieu := sorted(set(thay) - set(co)): loi.append(f"có mâu thuẫn mà chưa quyết: đề xuất {', '.join(map(str, thieu))}")
    if thua := sorted(set(co) - set(thay)): loi.append(f"quyết chỗ không có mâu thuẫn: đề xuất {', '.join(map(str, thua))}")
    if len(co) != len(so["mau_thuan"]): loi.append("một mâu thuẫn bị quyết hai lần")
    bang = chay_bang(so, goc)
    for m in so["mau_thuan"]:
        i = m["id"]; pa = m["phuong_an"]; chon = m["chon"]
        if thieu := {"review-api", *thay.get(m["de_xuat"], [])} - {b["ben"] for b in m["hai_ben"]}: loi.append(f"{i}: sổ bỏ sót một bên máy đã tìm ra: {', '.join(sorted(thieu))}")      # thêm bên đọc tay thì được: lời văn trái nhau mà ví dụ vẫn xanh
        for b in m["hai_ben"]:
            d = doc(Path(goc, VAI[b["ben"]])).splitlines()
            if not 1 <= b["dong"] <= len(d) or d[b["dong"] - 1].strip() != b["nguyen_van"]: loi.append(f"{i}: {VAI[b['ben']]} dòng {b['dong']} không có câu đã trích")
        if not {"giu-nguyen", f"de-xuat-{m['de_xuat']}"} <= set(pa) or chon not in pa: loi.append(f"{i}: phải xét phương án của cả hai bên, và chọn một trong số đó"); continue
        if len(m["ly_do"].strip()) < 40: loi.append(f"{i}: chưa ghi lý do")
        if thieu := [p for p in pa if p != chon and len(str(m["vi_sao_bo"].get(p, "")).strip()) < 20]: loi.append(f"{i}: chưa nói vì sao bỏ {', '.join(thieu)}")
        loi += [f"{i}, bằng chứng {j}: {e}" for j, b in enumerate(m["bang_chung"], 1) if (e := _can_cu(b, goc))]
        loi += [f"{i}, bằng chứng {j}: không gọi {m['ham']}" for j, b in enumerate(m["bang_chung"], 1) if not K.goi_ham(b["ca"], *m["ham"].split("."))]
        if hong := [str(j) for j, x in enumerate(bang[i, chon], 1) if not x]: loi.append(f"{i}: phương án được chọn trượt bằng chứng {', '.join(hong)}")
        loi += [f"{i}: bỏ {p} mà không bằng chứng nào loại được nó" for p in pa if p != chon and all(bang[i, p])]
    return loi, bang


def sua_gop(so, doi=None): return [x for m in so["mau_thuan"] for x in sua_cua((doi or {}).get(m["id"], m["chon"]))]
def dung_gop(so, g):
    """Từ bản đã vá mã: sửa bài thử và tài liệu theo sổ, bỏ các mục review đã quyết rồi đánh số lại."""
    va(g, [x for m in so["mau_thuan"] for x in m["sua_theo"]]); p = Path(g, VAI["review-api"]); dau, *muc = re.split(r"(?m)^(?=## \d+\. )", doc(p)); xong = {m["de_xuat"] for m in so["mau_thuan"]}
    con = [x for x in muc if int(x[3:].split(".")[0]) not in xong]; p.write_text(dau + "".join(re.sub(r"^## \d+", f"## {i}", x) for i, x in enumerate(con, 1)), encoding="utf-8", newline="\n")
def tep(d): return {p.relative_to(d).as_posix(): p.read_bytes().replace(b"\r\n", b"\n") for p in sorted(Path(d).rglob("*")) if p.is_file() and "__pycache__" not in p.parts}
def kiem_gop(so, goc=GOC, gop=GOP):
    """Bản gộp có đúng là các quyết định trong sổ, không hơn không kém, và ba bài kiểm của ba phiên có cùng đạt không."""
    loi = []; g = tep(gop)
    if la := [x[0] for m in so["mau_thuan"] for x in m["sua_theo"] if x[0] not in (VAI["test"], VAI["tai-lieu"])]: return [f"sua_theo: chỉ được sửa bài thử và tài liệu, không sửa {', '.join(la)}"]
    with Ban(sua_gop(so), goc) as d: dung_gop(so, d); dung = tep(d)
    for t in sorted(set(dung) | set(g)):
        if dung.get(t) != g.get(t): loi.append(f"{t}: bản gộp khác với quyết định trong sổ")
    loi += [chu for v, t in VAI.items() for dat, chu in [K.kiem(gop, v, t)] if not dat]
    def mot(x):
        m, p = x
        with Ban(sua_gop(so, {m["id"]: p}), goc) as d:
            shutil.copyfile(Path(gop, VAI["test"]), d / VAI["test"]); return [] if K.kiem_test(d, VAI["test"]) else [f"{m['id']}: quay lại {p} mà bài thử sau gộp vẫn xanh, quyết định chưa được khóa"]
    with ThreadPoolExecutor(6) as ex: return loi + sum(ex.map(mot, [(m, p) for m in so["mau_thuan"] for p in m["phuong_an"] if p != m["chon"]]), [])


def trang(so, bang, goc=GOC, gop=GOP):
    kho = "https://github.com/pthanhle0603-tech/Movie-AI"; x = so.get("xac_nhan"); ten = so["ten_phuong_an"]
    ra = ["# Quyết định khi gộp\n", "Sinh bằng `python doi_chieu.py kiem` từ [doi-chieu.json](doi-chieu.json), không sửa tay.\n", f"**Người chịu trách nhiệm tích hợp:** {so['nguoi_tich_hop']}. " + (f"Đã xác nhận lúc {x['luc']}: \"{x['loi']}\"" if x else "**Chưa xác nhận.** Các quyết định dưới đây là đề xuất.") + "\n"]
    for m in so["mau_thuan"]:
        ra += [f"## {m['ten']}\n", "| Bên | Nói gì | Ở đâu |", "|---|---|---|"] + [f"| {b['ben']} | {b['noi']} | [{VAI[b['ben']]}, dòng {b['dong']}]({kho}/blob/m01/{b['ben']}/bai-tap/M01/du-an/{VAI[b['ben']]}?plain=1#L{b['dong']}) |" for b in m["hai_ben"]]
        ra += ["", f"**Chọn: {ten[m['chon']]}.** {m['ly_do']}\n", "| Bằng chứng | Căn cứ | " + " | ".join(ten[p] for p in m["phuong_an"]) + " |", "|---|---|" + "---|" * len(m["phuong_an"])]
        for j, b in enumerate(m["bang_chung"]):
            c = b["can_cu"]; cc = f"[{c['tep']}, dòng {c['dong']}](../M01/du-an/{c['tep']}): \"{c['nguyen_van'].lstrip('- ')}\"" if c["loai"] == "quy-uoc" else f"[{c['ten']}]({c['url']}): \"{c['nguyen_van']}\"" if c["loai"] == "ngoai" else f"Đo: {c['cach_do']}"
            ra.append(f"| {j + 1}. {b['noi']} | {cc} | " + " | ".join("đạt" if bang[m["id"], p][j] else "**trượt**" for p in m["phuong_an"]) + " |")
        ra += ["", *(f"- Bỏ \"{ten[p]}\": {v}" for p, v in m["vi_sao_bo"].items()), *([f"- Còn để ngỏ: {m['con_ngo']}"] if m.get("con_ngo") else []), "", "<details><summary>Mã bằng chứng</summary>\n", *(f"```python\n{b['ca'].rstrip()}\n\n```\n" for b in m["bang_chung"]), "</details>\n"]
    ra += ["## Chưa quyết ở đây\n", so["chua_quyet"] + "\n", "## Tệp thay đổi khi gộp\n"]
    a, b = tep(goc), tep(gop)
    for t in sorted(set(a) | set(b)):
        if a.get(t) != b.get(t) and t != VAI["review-api"]: ra += ["```diff", *(l for l in difflib.unified_diff(a.get(t, b"").decode().splitlines(), b.get(t, b"").decode().splitlines(), t, t, lineterm="", n=1)), "```\n"]
    return "\n".join(ra) + f"\n`{VAI['review-api']}` bỏ {len(so['mau_thuan'])} mục đã xử lý ở trên, các mục còn lại giữ nguyên lời và đánh số lại.\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["tim"]: [print(f"đề xuất {n:2}:", "trái với " + ", ".join(v) if v else "không ai trái") for n, v in tim().items()]; sys.exit()
    if sys.argv[1:] == ["gop"]:
        so = json.loads(doc(SO))
        with Ban(sua_gop(so)) as g: dung_gop(so, g); shutil.rmtree(GOP, ignore_errors=True); shutil.copytree(g, GOP, ignore=shutil.ignore_patterns("__pycache__"))
        sys.exit()
    if sys.argv[1:] != ["kiem"]: sys.exit(__doc__)
    so = json.loads(doc(SO)); loi, bang = kiem_so(so); loi += kiem_gop(so)
    if loi: print("CHƯA ĐẠT:", *loi, sep="\n- "); sys.exit(1)
    (O / "QUYET-DINH.md").write_text(trang(so, bang), encoding="utf-8", newline="\n"); print(f"ĐẠT: {len(so['mau_thuan'])} mâu thuẫn, mỗi cái có quyết định, bằng chứng, lý do; ba bài kiểm cùng đạt trên bản gộp." + ("" if so.get("xac_nhan") else "\nCHỜ: người tích hợp chưa xác nhận."))
