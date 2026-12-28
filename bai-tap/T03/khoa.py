"""Token của connector: cấp, soát, và che khỏi mọi thứ ghi ra ngoài.
Sổ khóa chỉ giữ mã băm SHA-256, không giữ token. Token chỉ hiện một lần lúc cấp.
  python khoa.py <sổ khóa.json> doc           cấp token chỉ đọc, hạn 30 phút"""
import base64, hashlib, json, re, secrets, sys, time
from pathlib import Path

QUYEN = ("doc", "ghi", "xoa")
DAU = "[ĐÃ CHE]"
# token của connector này, và vài dạng khóa hay gặp phòng khi người dùng dán nhầm
MAU = re.compile(r"svt_[\w-]{8,}|sk-[\w-]{16,}|gh[pousr]_\w{20,}|(?<=Bearer )[\w.~+/=-]{8,}|eyJ[\w-]{8,}\.[\w-]+\.[\w-]+")
TEN_KIN = re.compile(r"token|secret|password|passwd|api_?key|authorization|mat_khau", re.I)


def bam(token): return hashlib.sha256(token.encode()).hexdigest()


def cap(so, quyen, giay=1800):
    assert set(quyen) <= set(QUYEN), "quyền lạ"
    so = Path(so); d = json.loads(so.read_text(encoding="utf-8")) if so.exists() else {}
    t = "svt_" + secrets.token_urlsafe(32); d[bam(t)] = {"quyen": sorted(quyen), "het_han": time.time() + giay}
    so.write_text(json.dumps(d), encoding="utf-8"); return t


def thu_hoi(so, token):
    so = Path(so); d = json.loads(so.read_text(encoding="utf-8")); d.pop(bam(token), None); so.write_text(json.dumps(d), encoding="utf-8")


def quyen_cua(so, token):
    """Quyền của token lúc này. Thiếu token, token lạ, hết hạn, đã thu hồi hay sổ hỏng: không có quyền nào."""
    try: k = json.loads(Path(so).read_text(encoding="utf-8")).get(bam(token)) if token else None
    except (OSError, ValueError, TypeError): return frozenset()
    return frozenset(k["quyen"]) if k and time.time() < k["het_han"] else frozenset()


def cac_dang(token):
    """Token viết thẳng, base64, và viết ngược: ba cách hay gặp để token lọt qua bộ che."""
    b = base64.b64encode(token.encode()).decode(); return token, b, b.rstrip("="), token[::-1]


def che(x, biet=()):
    """Che token trong chuỗi, dict, list. biet: các token đang dùng, che đúng từng chữ kể cả khi không khớp mẫu."""
    if isinstance(x, dict): return {che(k, biet): DAU if TEN_KIN.search(str(k)) and v not in (None, "") else che(v, biet) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [che(v, biet) for v in x]
    if not isinstance(x, str): return x
    for t in filter(None, biet):
        for d in cac_dang(t): x = x.replace(d, DAU)
    return MAU.sub(DAU, x)


if __name__ == "__main__": print(cap(sys.argv[1], sys.argv[2:]))
