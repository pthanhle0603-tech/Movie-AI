"""Đào lỗi: mất tiến độ, mất mã, tiêu quá giới hạn chung, hai tiến trình giẫm nhau. Không gọi mô hình.
  python thu_dao_loi.py            bản đang có
  python thu_dao_loi.py 8d91207    chính các ca đó trên mã A01 và A02 ở một commit cũ (lấy bằng git archive)"""
import concurrent.futures as cf, io, json, os, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")


def con_chay(goc, d, y):
    """Trong tiến trình riêng. y: tat = chết ở mốc nào; treo = đứng yên ở mốc nào; goi = mô hình làm gì khác thường ở lần gọi thứ mấy; tong = giới hạn chung."""
    sys.path[:0] = [str(Path(goc) / "A02"), str(Path(goc) / "A01"), str(O)]
    import tach_lai as T, dong_vai
    from vong_lap import LoiGoi
    d = Path(d); dv = dong_vai.DienVien(d / "goi.txt"); d.mkdir(exist_ok=True); dem = [0]; that = dv.goi
    def goi(*a):
        dem[0] += 1; r = that(*a)
        if y.get("chet_khi_goi") == dem[0]: os._exit(137)
        if y.get("loi_khi_goi") == dem[0]: raise LoiGoi("đứt giữa chừng", token=700)
        if y.get("luoi"): return {"stop_reason": "tool_use", "vao": 100, "ra": 50, "content": [{"type": "tool_use", "id": f"g{dem[0]}", "name": "doc_tep", "input": {"duong_dan": ["ma/srt.py", "ma/vtt.py", "ma/doc.py"][dem[0] % 3]}}]}
        return r
    dv.goi = goi
    def moc(t):
        if t == y.get("tat"): os._exit(137)
        if t == y.get("treo"): (d / "dang-treo").touch(); time.sleep(y.get("lau", 3))
        if t == y.get("sua_luc"): (d / "ma-nguon/ma/bao_cao.py").open("a", encoding="utf-8").write("# người dùng thêm\n")
    kw = {"tong": y["tong"]} if "tong" in y else {}
    if hasattr(T, "chay_lenh"): sys.exit(T.chay_lenh(d, dv, moc=moc, **kw))
    try: k = T.lam(d, dv, moc=moc, **kw)
    except T.HongTrangThai as e: print("DỪNG, trạng thái không khớp:", e); k = "loi"
    sys.exit({"xong": 0, "gioi_han": 2, "loi": 3}[k])


if sys.argv[1:2] == ["con"]: con_chay(sys.argv[2], sys.argv[3], json.loads(sys.argv[4]))
ban = sys.argv[1] if len(sys.argv) > 1 else None; TAM = Path(tempfile.mkdtemp()); goc = O.parent
if ban:
    goc = TAM / "cu"; b = subprocess.run(["git", "archive", ban, "A01", "A02"], cwd=O.parent, capture_output=True, check=True).stdout; tarfile.open(fileobj=io.BytesIO(b)).extractall(goc, filter="data")


def lenh(d, y): return [sys.executable, str(O / "thu_dao_loi.py"), "con", str(goc), str(d), json.dumps(y)]
def con(d, **y): return subprocess.run(lenh(d, y), capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, stdin=subprocess.DEVNULL, timeout=60)
def td(d): return json.loads((d / "tien-do.json").read_text(encoding="utf-8")) if (d / "tien-do.json").exists() else {"token": 0, "luot": 0, "xong_toi": 0}
def dem(d): return len((d / "goi.txt").read_text(encoding="utf-8").split()) if (d / "goi.txt").exists() else 0
def ma(d): return {t.name: t.read_bytes() for t in sorted((d / "ma-nguon/ma").glob("*.py"))}
def cuoi(r): return f"mã thoát {r.returncode}: " + ((r.stdout + r.stderr).strip().splitlines() or ["im lặng"])[-1][:170]


def mat_tien_do(d): con(d, tat="da_luu_3"); (d / "tien-do.json").unlink(); truoc = ma(d); r = con(d); return r.returncode == 3 and ma(d) == truoc, cuoi(r)
def thu_muc_co_san(d):
    (d / "ma-nguon").mkdir(parents=True); t = d / "ma-nguon/cua-toi.txt"; t.write_text("quan trọng", encoding="utf-8"); r = con(d); return t.exists() and r.returncode == 3, cuoi(r) + (", tệp có sẵn ĐÃ BỊ XÓA" if not t.exists() else "")
def lap_ke_hoach_mai(d): ds = [con(d, luoi=1, tong={"token": 600000, "luot": 6}).returncode for _ in range(3)]; return dem(d) <= 6 and ds == [2, 2, 2], f"giới hạn 6 lượt, ba lần chạy đã gọi {dem(d)} lần"
def tat_luc_ke_hoach(d): con(d, tat="co_ke_hoach_chua_ghi"); a = td(d); r = con(d); return a["luot"] == 2 and a["token"] == 300 and r.returncode == 0 and td(d)["luot"] == dem(d), f"trên đĩa ghi {a['luot']} lượt, thật ra 2"
def chet_khi_cho(d): con(d, chet_khi_goi=4); r = con(d); return r.returncode == 0 and td(d)["luot"] == dem(d), f"ghi {td(d)['luot']} lượt, thật ra {dem(d)}"
def goi_hong_co_phi(d): r = con(d, loi_khi_goi=3); t = td(d); return r.returncode == 0 and t["token"] == (t["luot"] - 1) * 150 + 700, f"ghi {t['token']} token, thật ra {(dem(d) - 1) * 150 + 700}"
def hai_tien_trinh(d):
    p = subprocess.Popen(lenh(d, {"treo": "bat_dau_2", "lau": 6}), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    while not (d / "dang-treo").exists() and p.poll() is None: time.sleep(.05)
    truoc = dem(d); r = con(d); them = dem(d) - truoc; p.communicate(timeout=60); return r.returncode == 3 and them == 0 and p.returncode == 0 and td(d)["lan_chay"] == 1, f"tiến trình thứ hai gọi mô hình {them} lần, {cuoi(r)}"
def khoa_tu_nha(d): con(d, tat="bat_dau_2"); r = con(d); return r.returncode == 0, cuoi(r)
def sai_kieu(sua):
    def f(d): con(d, tat="da_luu_3"); t = td(d); (d / "tien-do.json").write_text(json.dumps(sua(t)), encoding="utf-8"); truoc = ma(d), dem(d); r = con(d); return r.returncode == 3 and "Traceback" not in r.stderr and (ma(d), dem(d)) == truoc, cuoi(r)
    return f
def sua_luc_chay(luc):
    def f(d): r = con(d, sua_luc=luc); x = [p for p in d.glob("diem-dung/[1-9]*/ma/bao_cao.py") if "người dùng thêm" in p.read_text(encoding="utf-8") and int(p.parts[-3]) <= td(d)["xong_toi"]]; con_ = "người dùng thêm" in (d / "ma-nguon/ma/bao_cao.py").read_text(encoding="utf-8"); return r.returncode == 3 and not x and con_, cuoi(r) + (f", đã nuốt vào {len(x)} điểm dừng" if x else "")
    return f
def giu_ban_do(d):
    con(d, tat="bat_dau_4"); t = d / "ma-nguon/ma/doc.py"; t.write_text(t.read_text(encoding="utf-8") + "# công sức của người dùng\n", encoding="utf-8"); r = con(d); luu = [p for p in d.rglob("*.py") if "công sức" in p.read_text(encoding="utf-8")]; return r.returncode == 0 and bool(luu), f"bản bị bỏ còn giữ ở: {', '.join(p.relative_to(d).as_posix() for p in luu) or 'không đâu cả'}"
def nhat_ky_dinh(d):
    con(d, tat="da_luu_3"); f = d / "luot.jsonl"; f.write_bytes(f.read_bytes()[:-20]); cu = f.stat().st_size; con(d); moi = f.read_bytes()[cu:].lstrip(b"\n"); dau = moi.split(b"\n")[0]
    dinh = f.read_bytes()[cu:cu + 1] != b"\n"; return not dinh, "dòng đầu của lần chạy sau " + ("dính vào dòng dở" if dinh else "đứng riêng") + f" ({len(dau)} byte)"
def khong_ghi_duoc(d): con(d, tat="da_luu_3"); (d / "tien-do.json.tam").mkdir(); r = con(d); return r.returncode == 3 and "Traceback" not in r.stderr, cuoi(r)


CA = {"--- 1. Không mất mã, không mất tiến độ ---": None, "mất tien-do.json: dừng và báo, không xóa mã đã làm để bắt đầu lại": mat_tien_do, "thư mục đã có ma-nguon của người khác: không xóa": thu_muc_co_san,
      "người dùng sửa tệp khác TRONG LÚC đang chạy một bước: không nuốt vào điểm dừng": sua_luc_chay("lam_xong_2"), "người dùng sửa giữa hai bước": sua_luc_chay("da_luu_2"), "tệp dở bị trả về điểm dừng: bản bị bỏ vẫn còn giữ": giu_ban_do, "nhật ký đứt giữa dòng lúc tắt: lần sau ghi sang dòng mới": nhat_ky_dinh,
      "--- 2. Giới hạn chung tính đủ ---": None, "lập kế hoạch không xong rồi chạy lại mãi: không được cấp thêm lượt": lap_ke_hoach_mai, "tắt lúc lập kế hoạch: phần đã tốn vẫn được ghi": tat_luc_ke_hoach, "tắt lúc đang chờ mô hình trả lời: lượt đó vẫn được tính": chet_khi_cho, "lần gọi hỏng mà đã tốn token: tính đúng số đã tốn": goi_hong_co_phi,
      "--- 3. Hai tiến trình, trạng thái hỏng ---": None, "hai tiến trình cùng một thư mục: cái sau bị từ chối, cái trước chạy trọn": hai_tien_trinh, "tiến trình giữ khóa bị tắt ngang: chạy tiếp được ngay": khoa_tu_nha,
      "tien-do.json là JSON đúng nhưng rỗng": sai_kieu(lambda t: {}), "tien-do.json có số token âm": sai_kieu(lambda t: {**t, "token": -900000}), "tien-do.json có số lượt là chữ": sai_kieu(lambda t: {**t, "luot": "8"}), "tien-do.json trỏ tới bước không có": sai_kieu(lambda t: {**t, "xong_toi": 99}), "không ghi được tiến độ xuống đĩa": khong_ghi_duoc}
diem = []
def mot(i, ham):
    try: return ham(TAM / f"c{i}")
    except Exception as e: return False, f"văng {type(e).__name__}: {str(e)[:120]}"
with cf.ThreadPoolExecutor(5) as ex: kq = {t: ex.submit(mot, i, h) for i, (t, h) in enumerate(CA.items()) if h}
for t, h in CA.items():
    if not h: print(t); continue
    dat, them = kq[t].result(); diem.append(bool(dat)); print(f"[{'ĐẠT' if dat else 'HỎNG'}] {t}  ({them.replace(repr(str(TAM))[1:-1], '<tạm>').replace(str(TAM), '<tạm>')})")
print(f"\nBản {ban or 'đang có'}: {sum(diem)}/{len(diem)} đạt"); shutil.rmtree(TAM, ignore_errors=True); sys.exit(not all(diem))
