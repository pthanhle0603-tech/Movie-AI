"""Chạy một tệp ca thử cho một hàm Python, đếm số lần sửa và ghi nhật ký. Không sửa tệp ca, không sửa mã đích.
  python chay_ca.py ca-thu/<tên>.json               mỗi đợt: chạy lần đầu, rồi tối đa 3 lần sửa
  python chay_ca.py ca-thu/<tên>.json --dot-moi     mở đợt mới, chỉ khi người dùng bảo làm tiếp
Mã thoát: 0 đạt, 1 chưa đạt và còn lượt sửa, 3 dừng vì hết lượt, 2 từ chối (không tính lượt)."""
import ast, concurrent.futures as cf, copy, hashlib, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
GOC = Path(__file__).resolve().parents[4]; SUA_TOI_DA = 3; NGUONG = 80; BO_QUA_TOI_DA = 5
LOAI = {"thuong": "quy tắc có tác dụng", "bien": "sát ranh giới của quy tắc", "khong_dinh": "gần giống nhưng quy tắc không được có tác dụng"}


class TuChoi(Exception): pass


# ---------- Tiến trình con: nạp mã đích, chạy các ca, in kết quả. Không cho ghi đĩa, gọi chương trình khác hay ra mạng.
CON = r'''
import json, os, sys
v = json.loads(sys.stdin.buffer.read()); sys.path.insert(0, os.path.dirname(v["tep"])); sys.dont_write_bytecode = True; ra = sys.stdout.buffer
CAM = ("subprocess.", "socket.", "os.system", "os.remove", "os.rename", "os.rmdir", "os.mkdir", "shutil.", "os.startfile", "os.putenv", "winreg.")
def gac(sk, ts):
    if sk == "open" and (isinstance(ts[1], str) and set(ts[1]) & set("wax+") or isinstance(ts[2], int) and ts[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)) or sk.startswith(CAM) and sk != "socket.gethostname": raise PermissionError("CHAN " + sk)
sys.addaudithook(gac)
import io; sys.stdin = io.TextIOWrapper(io.BytesIO(b"")); sys.stdout = io.TextIOWrapper(io.BytesIO())
kq = []
try:
    m = {"__name__": "_dich", "__file__": v["tep"]}; exec(compile(v["ma"], v["tep"], "exec"), m); f = m[v["ham"]]
except BaseException as e: ra.write(json.dumps({"hong": f"{type(e).__name__}: {e}"}).encode()); ra.flush(); os._exit(0)
for a in v["vao"]:
    try: r = f(*a); r = sorted(r) if isinstance(r, (set, frozenset)) else r; kq.append(json.loads(json.dumps(r)))
    except BaseException as e: kq.append({"loi": type(e).__name__, "_cau": str(e)[:200]})
ra.write(json.dumps({"kq": kq}).encode()); ra.flush(); os._exit(0)
'''


def goi(tep, ma, ham, vao):
    """Trả về danh sách kết quả, hoặc chuỗi nói vì sao không chạy được."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        try: r = subprocess.run([sys.executable, "-I", "-c", CON], input=json.dumps({"tep": str(tep), "ma": ma, "ham": ham, "vao": vao}).encode(), capture_output=True, timeout=10, cwd=t)
        except subprocess.TimeoutExpired: return "chạy quá 10 giây"
    try: d = json.loads(r.stdout)
    except ValueError: return "tiến trình thử bị đứt: " + r.stderr.decode("utf-8", "replace")[-200:]
    return d.get("hong") or d["kq"]


def khop(mong, that):
    """"*" khớp mọi chuỗi. {"loi": "ValueError"} là mong hàm báo lỗi loại đó."""
    if mong == "*": return isinstance(that, str)
    if isinstance(mong, dict) and set(mong) == {"loi"}: return isinstance(that, dict) and "_cau" in that and that["loi"] == mong["loi"]
    if isinstance(mong, dict): return isinstance(that, dict) and set(mong) == set(that) and all(khop(mong[k], that[k]) for k in mong)
    if isinstance(mong, list): return isinstance(that, list) and len(mong) == len(that) and all(map(khop, mong, that))
    return type(mong) is type(that) and mong == that or {type(mong), type(that)} == {int, float} and mong == that


# ---------- Làm hỏng thử: sửa mã đích từng chỗ một (trên bản sao). Bộ ca tốt phải phát hiện được.
SO = {ast.Lt: (ast.LtE, "< thành <="), ast.LtE: (ast.Lt, "<= thành <"), ast.Gt: (ast.GtE, "> thành >="), ast.GtE: (ast.Gt, ">= thành >"), ast.Eq: (ast.NotEq, "== thành !="), ast.NotEq: (ast.Eq, "!= thành =="),
      ast.In: (ast.NotIn, "in thành not in"), ast.NotIn: (ast.In, "not in thành in"), ast.Is: (ast.IsNot, "is thành is not"), ast.IsNot: (ast.Is, "is not thành is")}


def nhanh_regex(s):
    """Vị trí từng nhánh a, b, c trong (a|b|c) của biểu thức tìm chữ."""
    ngan, ra, i, trong = [[0]], [], 0, False
    while i < len(s):
        c = s[i]
        if c == "\\": i += 2; continue
        if trong: trong = c != "]" or s[i - 1] == "["
        elif c == "[": trong = True
        elif c == "(": m = re.match(r"\((\?(:|=|!|<=|<!|P<\w+>|[a-zA-Z]+:))?", s[i:]); i += len(m[0]); ngan.append([i]); continue
        elif c == "|" and ngan: ngan[-1] += [i, i + 1]
        elif c == ")" and len(ngan) > 1: d = ngan.pop() + [i]; ra += [(d[k], d[k + 1]) for k in range(0, len(d), 2)] if len(d) > 2 else []
        i += 1
    d = ngan[0] + [len(s)]; return ra + ([(d[k], d[k + 1]) for k in range(0, len(d), 2)] if len(d) > 2 else [])


def lien_quan(cay, ham):
    """Các đoạn mã mà hàm đích dùng tới, trực tiếp hay qua hàm khác."""
    co = {}
    for n in cay.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): co[n.name] = n
        elif isinstance(n, ast.Assign):
            for t in n.targets: co.update({x.id: n for x in ast.walk(t) if isinstance(x, ast.Name)})
    cho, xong = [ham], {}
    while cho:
        t = cho.pop()
        if t in co and t not in xong: xong[t] = co[t]; cho += [x.id for x in ast.walk(co[t]) if isinstance(x, ast.Name)]
    return list({id(n): n for n in xong.values()}.values())


def bien_the(ma, ham):
    """Danh sách (tên chỗ sửa, mã đã sửa)."""
    cay = ast.parse(ma); ra = []; goc = lien_quan(cay, ham)
    bo = {id(n.body[0].value) for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and isinstance(n.body[0], ast.Expr)} | {id(v) for n in ast.walk(cay) if isinstance(n, ast.JoinedStr) for v in n.values}

    def them(n, ten, sua): 
        cu = copy.copy(n.__dict__); sua(n); chu = ast.unparse(cay); n.__dict__.clear(); n.__dict__.update(cu); ra.append((f"dòng {n.lineno} cột {n.col_offset}: {ten}", chu))
    for g in goc:
        tra = {id(n.value) for n in ast.walk(g) if isinstance(n, ast.Return)}            # bỏ bớt món trong câu trả lời thì ca nào cũng bắt được, không nói lên gì
        for n in ast.walk(g):
            if id(n) in tra and isinstance(n, ast.Tuple): continue
            if isinstance(n, ast.Compare):
                for i, o in enumerate(n.ops):
                    if type(o) in SO: moi, ten = SO[type(o)]; them(n, ten, lambda n, i=i, moi=moi: n.__dict__.update(ops=n.ops[:i] + [moi()] + n.ops[i + 1:]))
            elif isinstance(n, ast.BoolOp): them(n, "and thành or" if isinstance(n.op, ast.And) else "or thành and", lambda n: n.__dict__.update(op=ast.Or() if isinstance(n.op, ast.And) else ast.And()))
            elif isinstance(n, ast.Constant) and id(n) not in bo:
                if type(n.value) in (int, float): them(n, f"số {n.value} thành {n.value + 1}", lambda n: n.__dict__.update(value=n.value + 1))
                elif type(n.value) is bool: them(n, f"{n.value} thành {not n.value}", lambda n: n.__dict__.update(value=not n.value))
                elif isinstance(n.value, str) and "|" in n.value:
                    s = n.value
                    for a, b in nhanh_regex(s):
                        moi = s[:a - 1] + s[b:] if a and s[a - 1] == "|" else s[:a] + s[b + 1:]
                        try: re.compile(s), re.compile(moi)
                        except re.error: continue
                        them(n, f"bỏ nhánh {s[a:b]!r}", lambda n, moi=moi: n.__dict__.update(value=moi))
            elif isinstance(n, (ast.Tuple, ast.List, ast.Set)) and len(n.elts) > 1 and all(isinstance(e, ast.Constant) for e in n.elts) and isinstance(getattr(n, "ctx", ast.Load()), ast.Load):
                for i, e in enumerate(n.elts): them(n, f"bỏ phần tử {e.value!r}", lambda n, i=i: n.__dict__.update(elts=n.elts[:i] + n.elts[i + 1:]))
    return list(dict(ra).items())


# ---------- Kiểm tệp ca
khoa = lambda c: json.dumps(c.get("vao"), ensure_ascii=False, sort_keys=True)          # nhận ra một ca bằng đầu vào, không bằng tên: đổi tên không thành ca khác


def chay_duoc(c, qt): return isinstance(c.get("ten"), str) and c["ten"].strip() and c.get("quy_tac") in qt and c.get("loai") in LOAI and isinstance(c.get("vao"), list) and "mong" in c


def kiem_tep(d, truoc):
    """Lỗi về cách viết bộ ca. truoc: các ca của những lần chạy trước trong cùng đợt, {đầu vào: {ten, mong}}."""
    loi = []; ca, qt = d["ca"], d["quy_tac"]
    for m, q in qt.items():
        if not (isinstance(q, dict) and q.get("noi_dung") and q.get("nguon")): loi.append(f"{m}: thiếu noi_dung hoặc nguon")
        co = {c.get("loai") for c in ca if c.get("quy_tac") == m}
        if not co & {"thuong", "bien"}: loi.append(f"{m}: chưa có ca nào mà quy tắc có tác dụng (`thuong` hoặc `bien`)")
        if "khong_dinh" not in co: loi.append(f"{m}: chưa có ca `khong_dinh`, tức đầu vào gần giống mà quy tắc này không được có tác dụng")
    if not any(c.get("loai") == "bien" for c in ca): loi.append("chưa có ca `bien` nào")
    thay = {}
    for i, c in enumerate(ca):
        if not chay_duoc(c, qt): loi.append(f"ca số {i + 1} ({c.get('ten')}): thiếu hoặc sai ten, quy_tac, loai ({', '.join(LOAI)}), vao (danh sách tham số), mong"); continue
        k = khoa(c)
        if k in thay and thay[k] != c["mong"]: loi.append(f"{c['ten']}: cùng đầu vào với ca khác mà đáp án khác")
        thay[k] = c["mong"]
        if k in truoc and truoc[k]["mong"] != c["mong"] and not c.get("vi_sao_doi"): loi.append(f"{c['ten']}: đã đổi đáp án mà không ghi `vi_sao_doi`")
    for k, v in truoc.items():
        if k not in thay and not ly_do_bo(d, v["ten"]): loi.append(f"{v['ten']}: ca có đầu vào {k[:120]} đã biến mất (bị xóa, hoặc bị đổi đầu vào). Đặt lại đúng đầu vào đó, hoặc thêm vào tệp ca: \"ca_da_bo\": {{{json.dumps(v['ten'], ensure_ascii=False)}: \"<vì sao bỏ>\"}}")
    bo = d.get("bo_qua", {})
    if len(bo) > BO_QUA_TOI_DA or not all(isinstance(v, str) and v.strip() for v in bo.values()): loi.append(f"`bo_qua` tối đa {BO_QUA_TOI_DA} chỗ, chỗ nào cũng phải ghi lý do")
    return loi


def ly_do_bo(d, ten): return str(d.get("ca_da_bo", {}).get(ten, "")).strip()


def main():
    sys.stdout.reconfigure(encoding="utf-8"); ts = sys.argv[1:]
    dot_moi = "--dot-moi" in ts; ts = [t for t in ts if t != "--dot-moi"]
    if len(ts) != 1 or not (tep := Path(ts[0])).is_file() or tep.suffix != ".json": raise TuChoi("cú pháp: chay_ca.py ca-thu/<tên>.json [--dot-moi]")
    try: d = json.loads(tep.read_text(encoding="utf-8")); duong, ham = d["dich"].split("::")
    except (ValueError, KeyError, AttributeError, TypeError) as e: raise TuChoi(f"tệp ca không đọc được ({e}). Cần JSON có `dich` dạng \"đường/dẫn.py::tên_hàm\"") from None
    if not (isinstance(d.get("ca"), list) and d["ca"] and all(isinstance(c, dict) for c in d["ca"]) and isinstance(d.get("quy_tac"), dict) and d["quy_tac"] and all(isinstance(d.get(k, {}), dict) for k in ("bo_qua", "ca_da_bo"))): raise TuChoi("tệp ca phải có `quy_tac` (đối tượng) và `ca` (danh sách đối tượng); `bo_qua`, `ca_da_bo` nếu có là đối tượng")
    dich = (GOC / duong).resolve()
    if not dich.is_file() or not dich.is_relative_to(GOC): raise TuChoi(f"không thấy mã đích {duong} trong dự án")
    ma = dich.read_text(encoding="utf-8"); bam = hashlib.sha256(ma.encode()).hexdigest()[:12]
    so = tep.with_suffix(".nhat-ky.jsonl"); cu = [json.loads(x) for x in so.read_text(encoding="utf-8").splitlines()] if so.is_file() else []
    dot = cu[-1]["dot"] if cu else 1
    if dot_moi and cu: dot += 1
    lan = [x for x in cu if x["dot"] == dot]
    if len(lan) > SUA_TOI_DA: raise TuChoi(f"đợt {dot} đã hết {SUA_TOI_DA} lần sửa. Dừng ở đây và báo người dùng phần còn vướng. Chỉ mở đợt mới khi họ bảo làm tiếp")
    if lan and lan[-1]["ma_dich"] != bam: raise TuChoi("mã đích đã bị sửa giữa chừng. Skill này chỉ viết ca thử, không sửa mã. Báo người dùng")
    bam_ca = hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:12]
    if lan and lan[-1].get("bo_ca") == bam_ca: raise TuChoi("tệp ca chưa đổi gì so với lần chạy trước nên không chạy lại, không tính lượt. Kiểm xem lần sửa vừa rồi có ghi được vào tệp không")
    truoc = {k: v for x in lan for k, v in x["dap_an"].items()}; loi = [("CÁCH VIẾT", x) for x in kiem_tep(d, truoc)]; song, tong, nghi = [], 0, []
    ca = [c for c in d["ca"] if chay_duoc(c, d["quy_tac"])]                  # lỗi cách viết vẫn báo, nhưng ca nào chạy được thì cứ chạy để khỏi phí một lượt
    if ca:
        kq = goi(dich, ma, ham, [c["vao"] for c in ca]); kq2 = goi(dich, ma, ham, [c["vao"] for c in ca])
        if isinstance(kq, str): raise TuChoi(f"không chạy được mã đích: {kq}")
        if chan := next((k["_cau"] for k in kq if isinstance(k, dict) and str(k.get("_cau", "")).startswith("CHAN")), None): raise TuChoi(f"hàm này đụng ra ngoài ({chan[5:]}: ghi đĩa, mạng hoặc chương trình khác) nên không hợp với skill này. Báo người dùng")
        if kq != kq2: loi.append(("KHÔNG ỔN ĐỊNH", "chạy hai lần ra hai kết quả khác nhau: " + ", ".join(c["ten"] for c, a, b in zip(ca, kq, kq2) if a != b)))
        for c, k in zip(ca, kq):
            dung = khop(c["mong"], k); that = json.dumps({"loi": k["loi"]} if isinstance(k, dict) and "_cau" in k else k, ensure_ascii=False)[:160]
            if c.get("nghi_loi_ma"):
                if dung: loi.append(("GHI SAI", f"{c['ten']}: ghi nghi_loi_ma nhưng mã chạy đúng đáp án"))
                else: nghi.append(f"{c['ten']} | mong {json.dumps(c['mong'], ensure_ascii=False)} | mã ra {that} | {c['nghi_loi_ma']}")
            elif not dung: loi.append(("LỆCH", f"{c['ten']} ({c['quy_tac']}) | mong {json.dumps(c['mong'], ensure_ascii=False)} | mã ra {that}"))
        bt = [b for b in bien_the(ma, ham) if b[0] not in d.get("bo_qua", {})]; tong = len(bt)

        # Phát hiện được là khi có ca đổi kết quả: ca đang khớp thành lệch, hoặc ca đang lệch ra giá trị khác. Vế sau cần thiết vì
        # chỗ làm hỏng thử có khi lại chính là cách sửa đúng lỗi của mã, lúc đó chỉ ca lệch mới nhìn thấy.
        def con_song(b): r = goi(dich, b[1], ham, [c["vao"] for c in ca]); return not isinstance(r, str) and all(khop(c["mong"], m) if khop(c["mong"], k) else m == k for c, k, m in zip(ca, kq, r))
        with cf.ThreadPoolExecutor(6) as ex: song = [b[0] for b, s in zip(bt, ex.map(con_song, bt)) if s]
        bat = 100 * (tong - len(song)) // tong if tong else 100
        if bat < NGUONG: loi.append(("CA CÒN YẾU", f"làm hỏng thử {tong} chỗ, bộ ca chỉ phát hiện {tong - len(song)} ({bat}%, cần {NGUONG}%). Chưa ca nào phát hiện: " + "; ".join(song[:25])))
    # Đáp án đổi mà không nêu lý do thì nhật ký vẫn giữ đáp án cũ, để lần sau còn bị hỏi tiếp.
    co = {khoa(c): c for c in ca}; doi = [c for k, c in co.items() if k in truoc and truoc[k]["mong"] != c["mong"]]; bo_ca = {v["ten"]: ly_do_bo(d, v["ten"]) for k, v in truoc.items() if k not in co and ly_do_bo(d, v["ten"])}
    dap_an = {**{k: v for k, v in truoc.items() if v["ten"] not in bo_ca}, **{k: {"ten": c["ten"], "mong": c["mong"]} for k, c in co.items() if c not in doi or c.get("vi_sao_doi")}}
    n = len(lan) + 1; het = n > SUA_TOI_DA
    ket = "đạt" if not loi else "dừng, hết lượt" if het else "chưa đạt"
    x = {"dot": dot, "lan_chay": n, "luc": time.strftime("%Y-%m-%d %H:%M:%S"), "ket": ket, "so_ca": len(d["ca"]), "ma_dich": bam, "bo_ca": bam_ca, "lam_hong_thu": {"tong": tong, "phat_hien": tong - len(song)}, "loi": [f"{a}: {b}" for a, b in loi], "nghi_loi_ma": nghi,
         "ca_moi": [c["ten"] for k, c in co.items() if k not in truoc] if lan else [], "doi_dap_an": [f"{c['ten']}: {c['vi_sao_doi']}" for c in doi if c.get("vi_sao_doi")], "ca_da_bo": bo_ca, "dap_an": dap_an}
    with so.open("a", encoding="utf-8", newline="\n") as f: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"ĐỢT {dot}, LẦN CHẠY {n} (đã sửa {n - 1}/{SUA_TOI_DA} lần): {len(d['ca'])} ca, làm hỏng thử phát hiện {tong - len(song)}/{tong}")
    for a, b in loi: print(f"- {a}: {b}")
    for b in nghi: print(f"- NGHI MÃ SAI: {b}")
    print("KẾT QUẢ: ĐẠT" + (f", kèm {len(nghi)} chỗ nghi mã sai cần người dùng xem" if nghi else "") if not loi else f"KẾT QUẢ: DỪNG. Đã hết {SUA_TOI_DA} lần sửa, không chạy lại. Báo người dùng phần còn vướng" if het else f"KẾT QUẢ: CHƯA ĐẠT, còn {SUA_TOI_DA + 1 - n} lần sửa")
    ma_ra = 0 if not loi else 3 if het else 1; print("MÃ THOÁT", ma_ra); return ma_ra


if __name__ == "__main__":
    try: sys.exit(main())
    except TuChoi as e: print(f"TỪ CHỐI: {e}\nMÃ THOÁT 2"); sys.exit(2)
