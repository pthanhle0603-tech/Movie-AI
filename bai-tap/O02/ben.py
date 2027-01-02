"""Thử lại và ngân sách. Mọi lần gọi tool hay mô hình của điều phối viên đều đi qua đây.

phan_loai_loi: lỗi nào đáng thử lại. Không nhận ra thì coi là vĩnh viễn: thử lại một lỗi lạ chỉ tốn thêm.
NganSach:      tiền, giây, số lần thử lại cho CẢ sự cố. Giữ chỗ trước khi gọi, nên nhiều worker song song cũng không tiêu lẹm.
thu_lai:       có trần số lần, chờ lâu dần có xê dịch ngẫu nhiên, nghe theo Retry-After, không chờ quá phần giờ còn lại."""
import datetime, email.utils, errno, hashlib, http.client, json, random, re, socket, sys, threading, time, urllib.error, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "A01"))
from mo_hinh import HET_HAN_MUC
TAM, VINH = "tam-thoi", "vinh-vien"
TRAN_THU = 3            # mỗi việc gọi tối đa ba lần, tính cả lần đầu
TRAN_THU_LAI = 6        # cả sự cố chỉ được thử lại chừng này lần
NOI = re.compile(r"(?i)connection|connect|network|timed? ?out|ECONN|ENOTFOUND|EAI_AGAIN|fetch failed|overloaded")
CHO_GOC, CHO_TRAN = .5, 8.0
HTTP_TAM = {408, 425, 429, 500, 502, 503, 504, 529}
MANG_TAM = {errno.ENETUNREACH, errno.EHOSTUNREACH, errno.ENETDOWN, 10050, 10051, 10065}      # số 100xx là mã của Windows
CHET_CHUNG = {401, 403, 404}      # với mô hình, các mã này hỏng cho mọi vai: sai khóa, không có quyền, sai tên mô hình


class Loi(Exception):
    def __init__(s, loai, ma, cho=0.0, chung=False): super().__init__(f"{ma} ({loai})"); s.loai, s.ma, s.cho, s.chung, s.khong_ro = loai, str(ma), cho, chung, False      # chung: vai nào gọi cũng hỏng. khong_ro: không biết bên kia đã làm chưa
class HetNganSach(Exception):
    def __init__(s, gi): super().__init__(f"hết ngân sách {gi}"); s.gi = gi


def doc_retry_after(x):
    """Số giây, hoặc ngày giờ kiểu HTTP. Không đọc được thì 0."""
    if x.strip().isdigit(): return float(x)
    try: return max(0.0, (email.utils.parsedate_to_datetime(x) - datetime.datetime.now(datetime.timezone.utc)).total_seconds())
    except (ValueError, TypeError): return 0.0


def phan_loai_loi(e):
    """Lỗi từ HTTP -> Loi có nhãn."""
    if isinstance(e, Loi): return e
    if isinstance(e, urllib.error.HTTPError):
        return Loi(TAM if e.code in HTTP_TAM else VINH, f"HTTP {e.code}", doc_retry_after(e.headers.get("Retry-After") or ""))
    if isinstance(e, urllib.error.URLError) and isinstance(e.reason, Exception): return phan_loai_loi(e.reason)
    if isinstance(e, TimeoutError): return Loi(TAM, "quá giờ chờ")
    if isinstance(e, (ConnectionError, http.client.IncompleteRead, http.client.BadStatusLine)): return Loi(TAM, f"đứt kết nối: {type(e).__name__}")
    if isinstance(e, socket.gaierror) or isinstance(e, OSError) and e.errno in MANG_TAM: return Loi(TAM, f"mạng chưa tới được: {type(e).__name__}")
    return Loi(VINH, f"lỗi lạ: {type(e).__name__}")


def loi_mo_hinh(r):
    """Kết quả một phiên Claude Code -> None nếu dùng được, hoặc Loi có nhãn. Dạng các lỗi này lấy từ lần chạy hỏng thật."""
    if r.get("nop") is not None: return None
    api = r.get("loi_api") or {}; ma, chu = api.get("ma"), api.get("chu") or ""
    if HET_HAN_MUC.search(chu): return Loi(VINH, "hết hạn mức của gói", chung=True)
    if api.get("loai") == "no_credential": return Loi(VINH, "chưa đăng nhập", chung=True)
    if r["ly_do"] == "het_gio": return Loi(TAM, "phiên quá giờ, đã tắt")
    if r["ly_do"] == "khong_bao_ket_qua": return Loi(TAM, "phiên chết giữa chừng")
    if ma: return Loi(TAM if ma in HTTP_TAM else VINH, f"API {ma}", chung=ma in CHET_CHUNG)
    if r["ly_do"] == "success" and r.get("loi_api"): return Loi(TAM, "mô hình đứt kết nối") if NOI.search(chu) else Loi(VINH, f"lỗi lạ từ mô hình: {chu[:60]}")
    return Loi(TAM, "không nộp đúng khuôn") if r["ly_do"] in ("success", "error_max_structured_output_retries") else Loi(VINH, r["ly_do"])      # chạm trần tiền hay trần lượt của phiên cũng vào đây: chạy lại y như cũ thì lại chạm đúng trần đó


class NganSach:
    def __init__(s, usd, giay, thu_lai=TRAN_THU_LAI, gio=time.monotonic, ngu=time.sleep): s.usd, s.giay, s.thu_lai, s.gio, s.ngu, s.dau = usd, giay, thu_lai, gio, ngu, gio(); s.tieu = s.giu = 0.0; s.da_thu_lai = 0; s.het = []; s.khoa = threading.Condition(); s.luu = lambda d: None
    def so(s): s.luu({"luc": time.time(), "dang_giu": s.giu > 0, "usd": s.tieu + s.giu, "giay": s.gio() - s.dau, "thu_lai": s.da_thu_lai})      # ghi cả phần đang giữ: sập giữa phiên thì coi như đã tiêu hết phần đó
    def nap(s, d, phien=120.0):
        """Tiếp sổ của lần sập trước. Sập khi đang có phiên chạy thì giờ từ lúc ghi sổ cũng tính, nhiều nhất bằng một phiên: không biết nó sập lúc nào."""
        s.tieu, s.da_thu_lai = d["usd"], d["thu_lai"]; s.dau -= d["giay"] + (min(max(0.0, time.time() - d["luc"]), phien) if d["dang_giu"] else 0)
    def con_giay(s): return s.giay - (s.gio() - s.dau)
    def _het(s, gi): s.het.append(gi); raise HetNganSach(gi)
    def xin(s, muon, it_nhat, de_danh=0.0):
        """Giữ chỗ trước khi gọi. Trả số tiền được phép tiêu; không đủ mức ít nhất thì không gọi. Phiên khác đang giữ chỗ thì chờ: họ thường tiêu ít hơn phần đã giữ."""
        with s.khoa:
            con = lambda: s.usd - s.tieu - s.giu - de_danh
            while con() < it_nhat <= con() + s.giu and s.con_giay() > 0: s.khoa.wait(.5)
            duoc = min(muon, con())
            if duoc < it_nhat: s._het("tiền")
            s.giu += duoc; s.so(); return duoc
    def tra(s, da_giu, that):
        with s.khoa: s.giu -= da_giu; s.tieu += that; s.so(); s.khoa.notify_all()
    def can_giay(s, it_nhat, de_danh=0.0):
        con = s.con_giay() - de_danh
        if con < it_nhat: s._het("giờ")
        return con
    def xin_thu_lai(s):
        with s.khoa:
            if s.da_thu_lai >= s.thu_lai: s._het("lượt thử lại")
            s.da_thu_lai += 1; s.so()


def thu_lai(ten, ham, ns, ghi, de_danh=0.0, lap_an_toan=True, quy_chung=True, rd=random.random):
    """ham() phải ném Loi, HetNganSach hoặc lỗi HTTP. lap_an_toan=False: việc có tác dụng phụ mà không có khóa chống lặp, hỏng là dừng; lỗi ném ra mang khong_ro=True khi không biết bên kia đã làm chưa.
    quy_chung=False: không tính vào quỹ thử lại của sự cố, chỉ còn trần TRAN_THU. Dành cho bước gửi phiếu, để tool khác hỏng nhiều không làm mất phiếu."""
    for lan in range(1, TRAN_THU + 1):
        try: kq = ham(); lan > 1 and ghi("duoc", viec=ten, lan=lan); return kq
        except HetNganSach: raise
        except Exception as e: l = phan_loai_loi(e)
        cho = max(l.cho, min(CHO_TRAN, CHO_GOC * 2 ** (lan - 1)) * (.5 + rd() / 2)); het = l.loai == VINH or not lap_an_toan or lan == TRAN_THU
        l.khong_ro = not lap_an_toan and not l.ma.startswith("HTTP 4") and "Refused" not in l.ma;      # 4xx là bị từ chối, Refused là chưa nối được: chắc chắn chưa làm. Còn lại thì không dám chắc
        so = lambda lam: ghi("loi", viec=ten, lan=lan, loi=l.ma, loai=l.loai, lam=lam)
        if het: so("dừng, không rõ bên kia đã làm chưa" if l.khong_ro else "dừng"); raise l
        if cho >= ns.con_giay() - de_danh: so("dừng, không đủ giờ để chờ"); ns._het("giờ")
        if quy_chung:
            try: ns.xin_thu_lai()
            except HetNganSach: so("dừng, hết lượt thử lại"); raise
        so(f"chờ {cho:.2f} giây rồi thử lại")
        ns.ngu(cho)


def http_goi(url, than=None, dau=None, giay=4.0):
    """giay là hạn cho CẢ lần gọi. timeout của urllib chỉ tính từng lần đọc, máy chủ nhỏ giọt từng byte thì nó không bao giờ hết."""
    ra = []
    def chay():
        try: ra.append((True, _http(url, than, dau, giay)))
        except Exception as e: ra.append((False, e))
    t = threading.Thread(target=chay, daemon=True); t.start(); t.join(giay)
    if not ra: raise TimeoutError(f"chưa xong sau {giay:.1f} giây")
    if not ra[0][0]: raise ra[0][1]
    return ra[0][1]


def _http(url, than, dau, giay):
    with urllib.request.urlopen(urllib.request.Request(url, json.dumps(than, ensure_ascii=False).encode() if than is not None else None, {"Content-Type": "application/json", **(dau or {})}), timeout=giay) as r:
        b = r.read()
        if (h := r.headers.get("X-SHA256")) and h != hashlib.sha256(b).hexdigest(): raise Loi(TAM, "nội dung nhận về không khớp mã băm")
        return b
