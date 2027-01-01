"""Ghi vết một lần chạy của vòng lặp A01, không sửa vòng lặp: bọc mô hình, tool và bộ kiểm.

Mỗi lần chạy một mã trace, một tệp <trace>.jsonl, ghi ra đĩa ngay sau từng việc nên chết giữa chừng vẫn còn vết.
  mo       đầu tệp: việc gì, mô hình nào, giới hạn nào, phiên bản mã nào
  mo_hinh  một lần gọi mô hình: token vào, ra, mili giây, stop_reason, nội dung (đủ để chiếu lại)
  tool     một lần chạy tool, con của lần gọi mô hình đã đề xuất nó: tham số, lỗi hay không, mili giây, độ dài và mã băm của kết quả
  danh_gia một lần host kiểm;  cham_an: chấm bằng bài thử ẩn sau khi xong
  dong     cuối tệp: vì sao dừng, tổng lượt, token, giây. Không có dòng này nghĩa là lần chạy bị đứt
Khóa, mật khẩu và tên thư mục người dùng bị che TRƯỚC khi ghi."""
import hashlib, json, os, re, sys, time, uuid
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path[:0] = [str(O.parent / "A01"), str(O.parent / "A05")]
from vong_lap import LoiGoi, chay
CHE = [(r"sk-ant-[\w-]{8,}|gh[pousr]_\w{16,}|github_pat_\w{16,}|AKIA[0-9A-Z]{12,}|AIza[\w-]{20,}|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]*|xox[abpr]-[\w-]{10,}|-----BEGIN[^-]*PRIVATE KEY-----.*?(?:-----END[^-]*-----|$)", "<đã che khóa>"),
       (r"(?i)\b(bearer|basic)\s+[\w.~+/=-]{8,}", r"\1 <đã che>"), (rf"(?i)({(_t := r"[\w-]*(?:api[_-]?key|secret|token|passw(?:or)?d|passphrase|pwd|mat_khau)[\w-]*")}\\?[\"']?\s*[:=]\s*\\?[\"'])[^\"'\n<][^\"'\n]*", r"\1<đã che>"), (rf"(?i)({_t}\\?[\"']?\s*[:=]\s*)(?!(?<=token[:=])\d{{1,7}}\b|(?<=token[:=]\s)\d{{1,7}}\b|(?<=tokens[:=])\d{{1,7}}\b|(?<=tokens[:=]\s)\d{{1,7}}\b)[^\s\"'<\\][^\s\"'<]*", r"\1<đã che>"), (r"(?i)([a-z][a-z0-9+.-]*://[^\s:/@]+:)[^\s@/]+@", r"\1<đã che>@"),
       (r"(?i)(?:[a-z]:|/[a-z](?=/users/)|(?<![\w.]))[\\/]+(?:users|home)[\\/]+(?:[^\\/\"'<>|\n]{1,60}(?=[\\/])|[^\\/\"'\s<]+)", "<thư mục người dùng>")]
TEN_KIN = re.compile(r"(?i)key|token|secret|passw|credential")


def che(x):
    """Che mọi chữ trong một cấu trúc, kể cả tên khóa. Giá trị của biến môi trường mang tên nhạy cảm cũng bị che, dù không theo mẫu nào."""
    if isinstance(x, dict): return {che(k): che(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [che(v) for v in x]
    if not isinstance(x, str): return x
    for k, v in os.environ.items():
        if TEN_KIN.search(k) and len(v) >= 8 and not os.path.exists(v): x = x.replace(v, "<đã che khóa>")
    x = re.sub(rf"(?i)((?:users|home)[\\/]+){re.escape(Path.home().name)}(?!\w)", r"\1<người dùng>", x)
    for mau, thay in CHE: x = re.sub(mau, thay, x, flags=re.S)
    return x


def cat(x, dai=400): return che(str(x))[:dai]      # che TRƯỚC rồi mới cắt: khóa nằm vắt qua chỗ cắt thì phần đầu không còn giống khóa nữa


class Vet:
    def __init__(s, thu_muc, dong_ho=time.monotonic, **dau): s.trace, s.so, s.cha, s.h, s.do_duoc = uuid.uuid4().hex, 0, None, dong_ho, 0; s.t0 = s.h(); s.tep = Path(thu_muc) / f"{s.trace}.jsonl"; s.f = open(s.tep, "x", encoding="utf-8", newline="\n"); s.ghi("mo", luc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **dau)
    def ghi(s, loai, **d):
        s.so += 1; dong = {"trace": s.trace, "span": s.so, "loai": loai, **che(d)}; s.f.write(json.dumps(dong, ensure_ascii=False, default=str) + "\n"); s.f.flush(); return s.so
    def do(s, loai, viec, ke, **d):
        """Chạy viec(), ghi một span kể cả khi nó ném lỗi. ke(kết quả) trả các trường ghi thêm."""
        a = s.h()
        try: r = viec()
        except Exception as e:
            if type(getattr(e, "token", None)) is int: s.do_duoc += e.token      # lần gọi hỏng mà vẫn báo số token thì đó là số đo, không phải ước lượng
            s.ghi(loai, **d, tu_ms=round((a - s.t0) * 1000), ms=round((s.h() - a) * 1000), loi=cat(f"{type(e).__name__}: {e}"), **({"tam_thoi": e.tam_thoi, "token": e.token} if isinstance(e, LoiGoi) else {})); raise
        so = s.ghi(loai, **d, tu_ms=round((a - s.t0) * 1000), ms=round((s.h() - a) * 1000), **ke(r)); return r, so
    def dong(s, k): s.ghi("dong", ket=k["ket"], ly_do=k["ly_do"], chi_tiet=cat(k.get("chi_tiet"), 300), luot=k["luot"], token=k["token"], token_uoc_luong=k["token"] - s.do_duoc, lan_goi_khong_ro_token=k.get("lan_goi_khong_ro_token", 0), ms=round((s.h() - s.t0) * 1000)); s.f.close()


class MoHinh:
    def __init__(s, mh, vet): s.mh, s.v, s.ten, s.nen = mh, vet, mh.ten, getattr(mh, "nen", 0)
    def goi(s, he, tin, khai, ra, giay):
        ke = lambda p: {"stop_reason": p.get("stop_reason"), "vao": p.get("vao"), "ra": p.get("ra"), "goi_ngam": round(p["vao"] / p["vao_mot"]) - 1 if p.get("vao_mot") else 0, "noi_dung": p.get("content")} if isinstance(p, dict) else {"stop_reason": None, "vao": None, "ra": None, "goi_ngam": 0, "noi_dung": None}
        p, s.v.cha = s.v.do("mo_hinh", lambda: s.mh.goi(he, tin, khai, ra, giay), ke, ten=s.ten, so_tin=len(tin), cho_ra=ra); s.v.do_duoc += sum(p[t] for t in ("vao", "ra") if isinstance(p, dict) and type(p.get(t)) is int); return p


class Tool:
    def __init__(s, tool, vet): s.t, s.v = tool, vet
    @property
    def khai(s): return s.t.khai
    def goi(s, ten, ts, giay): return s.v.do("tool", lambda: s.t.goi(ten, ts, giay), lambda r: {"bi_tu_choi": r[1], "ket_qua": cat(r[0]), "dai": len(r[0]), "bam": hashlib.sha256(r[0].encode()).hexdigest()[:16]}, cha=s.v.cha, ten=ten, tham_so=ts)[0]


def chay_co_vet(thu_muc, mo_hinh, tool, he, de, danh_gia, gh, cham_an=None, dong_ho=time.monotonic, **dau):
    """Như chay() của A01, thêm vết. Trả (kết quả, đường dẫn tệp vết)."""
    v = Vet(thu_muc, dong_ho, mo_hinh=mo_hinh.ten, gioi_han=vars(gh), de=de, ma_vong_lap=hashlib.sha256((O.parent / "A01/vong_lap.py").read_bytes()).hexdigest()[:12], **dau)
    k = chay(MoHinh(mo_hinh, v), Tool(tool, v), he, de, lambda g: v.do("danh_gia", lambda: danh_gia(g), lambda r: {"dat": r[0], "ket_qua": cat(r[1])}, cha=v.cha)[0], gh, dong_ho=dong_ho, ngu=time.sleep if dong_ho is time.monotonic else lambda g: None)
    if cham_an:
        try: v.do("cham_an", cham_an, lambda r: {"truot": [a for a, b in r.items() if not b]})
        except Exception: pass      # span đã ghi lỗi; vẫn phải ghi được dòng kết thúc
    v.dong(k); return k, v.tep


def doc(tep):
    """Đọc một vết. Tiến trình chết đúng lúc đang ghi thì dòng cuối bị dở: bỏ dòng đó, vết thành vết đứt."""
    ds = Path(tep).read_bytes().split(b"\n"); ra = [json.loads(x) for x in ds[:-1] if x.strip()]
    try: return ra + [json.loads(ds[-1])] if ds[-1].strip() else ra
    except ValueError: return ra
