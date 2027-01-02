"""Token của connector: cấp, soát, thu hồi. Việc ghi gì ra ngoài nằm ở vet.py.
Sổ khóa chỉ giữ mã băm SHA-256, không giữ token. Token chỉ hiện một lần lúc cấp.
  python khoa.py <sổ khóa.json> doc           cấp token chỉ đọc, hạn 30 phút"""
import hashlib, json, secrets, sys, time
from pathlib import Path

QUYEN = ("doc", "ghi", "xoa")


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
    try: k = json.loads(Path(so).read_text(encoding="utf-8")).get(bam(token)) if token else None; return frozenset(k["quyen"]) if k and time.time() < k["het_han"] else frozenset()
    except (OSError, ValueError, TypeError, AttributeError, KeyError): return frozenset()


if __name__ == "__main__": print(cap(sys.argv[1], sys.argv[2:]))
