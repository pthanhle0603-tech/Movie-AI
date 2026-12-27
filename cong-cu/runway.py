"""Lớp dùng chung: tìm dự án, đọc .env, gọi API Runway, sổ chi phí.

Nguyên tắc an toàn tiền:
- Mọi script chỉ in dự toán. Phải có --dong-y-chi <USD> mới gọi API trả phí.
- Mỗi lần gửi được ghi vào chi-phi.csv ngay khi có mã task. Chạy lại sẽ nhận
  tiếp task đang dở, không gửi lần hai.
- Lần tạo lỗi vẫn tính vào hạn mức (thà tính dư còn hơn tiêu lố).
Giá: https://docs.dev.runwayml.com/guides/pricing/ (đọc ngày 23/12/2026).
"""
import base64, csv, datetime, json, mimetypes, os, re, shutil, sys, tempfile, time
import urllib.error, urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8", errors="replace")

DU_AN = Path(__file__).resolve().parents[1]
if not (DU_AN / "tap").is_dir():          # khi skill được cài thành plugin
    DU_AN = Path.cwd()
if (DU_AN / ".cong-cu").is_dir():         # tệp tạm để trong dự án: ổ C đầy thì Windows tự dọn thư mục Temp, có thể mất tệp giữa lúc dựng
    tempfile.tempdir = str(DU_AN / ".cong-cu/tam")
    os.makedirs(tempfile.tempdir, exist_ok=True)
API = "https://api.dev.runwayml.com/v1"
USD_MOI_CREDIT = 0.01
HAN_MUC_VIDEO = 20.0
SO_LAN_TOI_DA = 3
# credit mỗi giây, số giây hợp lệ. Kling/Veo tính theo giá KHÔNG tiếng.
VIDEO = {
    "gen4_turbo": (5, range(2, 11)),
    "kling3.0_standard": (9, range(3, 16)),
    "veo3.1_fast": (10, (4, 6, 8)),
    "veo3.1": (20, (4, 6, 8)),
}
CREDIT_ANH = {"nano_banana_3": 4}         # ảnh 1K, 756x1344
COT = ["thoi_gian", "loai", "ma", "mo_hinh", "so_luong", "usd", "task_id", "trang_thai"]


def dung(msg):
    sys.exit("DỪNG: " + msg)


def thu_muc_tap(so):
    p = DU_AN / "tap" / str(so)
    if not p.is_dir():
        dung(f"không thấy {p}")
    return p


def doc_json(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        dung(f"thiếu file {p}")


def ghi_json(p, d):
    p = Path(p)
    tam = p.with_suffix(p.suffix + ".tam")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tam, p)


def doc_canh(tap):
    """Đọc canh.json. "thoai" viết dạng chuỗi được hiểu là một câu của người kể."""
    canh = doc_json(Path(tap) / "canh.json")
    for c in canh:
        if isinstance(c["thoai"], str):
            c["thoai"] = [{"ai": "ke", "loi": c["thoai"]}] if c["thoai"] else []
    f = Path(tap) / "giong/chu.json"
    CHU.clear()
    CHU.update(doc_json(f) if f.exists() else {})
    return canh


def tep_giong(c, k):
    return f"giong/{c['ma']}-{k + 1}.wav"


# Mọi clip cùng hệ màu BT.709, dải tv: đổi từ RGB bằng MAU_YUV, gắn nhãn bằng NHAN_MAU
MAU_YUV = "out_color_matrix=bt709:out_range=tv"
NHAN_MAU = "format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"


def la_man_hinh(c):
    """Cảnh màn hình do mã vẽ: không cần ảnh AI hay clip AI."""
    return c.get("nguon") == "man_hinh"


def la_ve3d(c):
    """Cảnh 3D do mã của dự án dựng: hình ở nhap/<mã>.mp4 dùng được cho cả bản đăng, không tốn tiền."""
    return c.get("nguon") == "ve3d"


def khong_ai(c):
    return la_man_hinh(c) or la_ve3d(c)


CHU = {}                             # giờ từng tiếng của tập đang mở, doc_canh() nạp từ giong/chu.json


def giay_cua(c, v):
    """Đổi mốc trong cảnh ra giây, để hiệu ứng và số đếm đi theo lời dù giọng đọc nhanh hay chậm.
    v là số giây, hoặc "c2+0.3": 0,3 giây sau khi câu 2 bắt đầu, "h1-0.2": 0,2 giây trước khi câu 1 hết,
    "c1:máy thật": lúc bắt đầu nói chữ "máy thật" trong câu 1 (h1:… là lúc nói xong chữ đó)."""
    if not isinstance(v, str):
        return v
    m = re.fullmatch(r"([ch])(\d+)(?::([^:]+?))?([+-][\d.]+)?", v.strip())
    if not m or not 1 <= int(m[2]) <= len(c["thoai"]):
        dung(f"{c['ma']}: mốc giờ '{v}' sai, viết như c1+0.5, h2-0.1 hoặc c1:máy thật")
    k = int(m[2]) - 1
    t = c["thoai"][k]
    if "luc" not in t:
        dung(f"{c['ma']}: chưa đo giờ thoại, chạy tao_giong.py trước")
    dau, cuoi = 0.0, t["giay"]
    if m[3]:
        gon = lambda s: re.sub(r"[^\w ]", "", s.lower()).split()
        can, tu = gon(m[3]), CHU.get(tep_giong(c, k)) or [[w, t["giay"] * i / len(t["loi"].split()), t["giay"] * (i + 1) / len(t["loi"].split())]
                                                          for i, w in enumerate(t["loi"].split())]
        loi = [" ".join(gon(w[0])) for w in tu]
        i = next((i for i in range(len(loi)) if loi[i:i + len(can)] == can), None)
        if i is None:
            dung(f"{c['ma']}: câu {k + 1} không có chữ '{m[3]}'")
        dau, cuoi = tu[i][1], tu[i + len(can) - 1][2]
    return max(0.0, round(t["luc"] + (cuoi if m[1] == "h" else dau) + float(m[4] or 0), 3))


def cong_cu(ten):
    p = shutil.which(ten)
    if not p:
        q = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/ffmpeg/bin" / f"{ten}.exe"
        p = str(q) if q.exists() else dung(f"chưa cài {ten}")
    return p


def khoa():
    k = os.environ.get("RUNWAYML_API_SECRET", "")
    f = DU_AN / ".env"
    if not k and f.exists():
        for d in f.read_text(encoding="utf-8-sig").splitlines():
            if d.strip().startswith("RUNWAYML_API_SECRET="):
                k = d.split("=", 1)[1].strip().strip("\"'")
    return k or dung("chưa có RUNWAYML_API_SECRET trong .env")


def data_uri(p):
    p = Path(p)
    if p.stat().st_size > 3_300_000:
        dung(f"{p.name} lớn hơn 3,3 MB, Runway không nhận qua data URI")
    loai = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{loai};base64," + base64.b64encode(p.read_bytes()).decode()


def _goi(phuong_thuc, duong, body=None):
    r = urllib.request.Request(
        API + duong, method=phuong_thuc,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + khoa(), "X-Runway-Version": "2024-11-06",
                 "Content-Type": "application/json", "User-Agent": "xuong-phim/1.0"})
    with urllib.request.urlopen(r, timeout=120) as f:
        return json.load(f)


# ---------- sổ chi phí ----------
def doc_so(f):
    f = Path(f)
    if not f.exists():
        return []
    with f.open(encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h))


def ghi_so(f, rows):
    f = Path(f)
    tam = f.with_suffix(".tam")
    with tam.open("w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, COT)
        w.writeheader()
        w.writerows(rows)
    os.replace(tam, f)


def da_chi(f, loai=None):
    return sum(float(r["usd"]) for r in doc_so(f) if loai in (None, r["loai"]))


def dang_do(f, loai, ma):
    return next((r for r in doc_so(f) if r["loai"] == loai and r["ma"] == ma
                 and r["trang_thai"] == "da_gui"), None)


def _cap_nhat(f, task_id, trang_thai):
    rows = doc_so(f)
    for r in rows:
        if r["task_id"] == task_id:
            r["trang_thai"] = trang_thai
    ghi_so(f, rows)


def tao(f, loai, ma, duong, body, so_luong, usd, dich):
    """Gửi một yêu cầu (hoặc nhận tiếp task dở), chờ xong, tải về `dich`."""
    r = dang_do(f, loai, ma)
    if r:
        tid = r["task_id"]
        print(f"  {ma}: nhận tiếp task đang dở {tid}")
    else:
        try:
            tid = _goi("POST", duong, body)["id"]
        except urllib.error.HTTPError as e:
            dung(f"Runway từ chối {ma} (HTTP {e.code}): {e.read().decode('utf-8', 'replace')[:500]}")
        except (urllib.error.URLError, TimeoutError) as e:
            dung(f"mất kết nối khi gửi {ma} ({e}). Xem trang Runway có task mới không trước khi chạy lại.")
        ghi_so(f, doc_so(f) + [dict(
            thoi_gian=datetime.datetime.now().isoformat(timespec="seconds"), loai=loai, ma=ma,
            mo_hinh=body["model"], so_luong=so_luong, usd=f"{usd:.4f}", task_id=tid,
            trang_thai="da_gui")])
    han = time.time() + 900
    while time.time() < han:
        try:
            t = _goi("GET", f"/tasks/{tid}")
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                dung(f"không đọc được task {tid} (HTTP {e.code})")
            t = {"status": "?"}
        except (urllib.error.URLError, TimeoutError):
            t = {"status": "?"}
        if t["status"] == "SUCCEEDED":
            dich = Path(dich)
            dich.parent.mkdir(parents=True, exist_ok=True)
            tam = dich.with_suffix(dich.suffix + ".tam")
            with urllib.request.urlopen(t["output"][0], timeout=300) as u, tam.open("wb") as h:
                shutil.copyfileobj(u, h)
            os.replace(tam, dich)
            _cap_nhat(f, tid, "xong")
            return True
        if t["status"] in ("FAILED", "CANCELLED"):
            _cap_nhat(f, tid, "loi")
            print(f"  {ma}: lỗi {t.get('failureCode', '')} {t.get('failure', '')}")
            return False
        time.sleep(6)
    dung(f"task {tid} chưa xong sau 15 phút. Chạy lại đúng lệnh này để nhận tiếp.")


def xin_phep(usd, dong_y):
    """In dự toán; chỉ đi tiếp nếu người dùng đã đồng ý mức đủ chi."""
    print(f"Dự toán lần chạy này: {usd:.2f} USD")
    if dong_y is None:
        print("Chưa gọi API. Muốn chạy thật: thêm --dong-y-chi <USD> sau khi người dùng đồng ý.")
        sys.exit(0)
    if usd > dong_y + 1e-9:
        dung(f"dự toán {usd:.2f} vượt mức đã đồng ý {dong_y:.2f} USD")
