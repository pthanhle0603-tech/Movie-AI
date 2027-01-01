"""Thử phần ghi vết và phần phân loại, không gọi mô hình thật.  python thu.py"""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
import chay_that as chay, vet
from ca import CA, Chieu, THAT, chieu, phan_tu
from mo_hinh import DongThe, HET, dung_tool
from phan_loai import LOAI, phan_loai
from vet import O, Vet, che, doc
from vong_lap import LoiGoi
sys.path.insert(0, str(O.parent / "T03")); from quet import lot
sys.stdout.reconfigure(encoding="utf-8"); diem = []
def dat(ten, dk, them=""): diem.append(bool(dk)); print(("[ĐẠT] " if dk else "[HỎNG] ") + ten + (f"  ({them})" if them != "" and not dk else ""))
def lan(*pha, kb="goi-ci"): t = tempfile.mkdtemp(); _, k, tep = chay.mot(kb, t, DongThe(*pha)); return k, doc(tep), tep


# 1. Vết đủ và đúng
k, ds, tep = lan(dung_tool("chay_ci"), LoiGoi("mạng chập chờn"), dung_tool("doc_tep", "b", duong_dan="ma/gio.py"), {"stop_reason": "max_tokens", "content": []}, HET, {"stop_reason": "refusal", "content": []})
dat("Cả tệp chung một mã trace, trùng tên tệp, số span liên tục", {x["trace"] for x in ds} == {tep.stem} and [x["span"] for x in ds] == list(range(1, len(ds) + 1)))
mh = [x for x in ds if x["loai"] == "mo_hinh"]; tl = [x for x in ds if x["loai"] == "tool"]
dat("Mỗi lần gọi mô hình một span, kể cả lần hỏng và lần bị cắt", len(mh) == k["luot"] == 6 and [bool(x.get("loi")) for x in mh].count(True) == 1)
dat("Lần gọi thành công nào cũng có token vào, ra, mili giây và stop_reason", all(type(x["vao"]) is type(x["ra"]) is type(x["ms"]) is int and x["stop_reason"] for x in mh if not x.get("loi")))
dat("Tool nào cũng có tên, tham số, mili giây, và trỏ về đúng lần gọi đã đề xuất nó", len(tl) == 2 and all(x["ten"] in json.dumps(ds[x["cha"] - 1]["noi_dung"]) and type(x["ms"]) is int for x in tl))
dat("Dòng cuối có lý do dừng, khớp với kết quả của vòng lặp", (ds[-1]["loai"], ds[-1]["ket"], ds[-1]["ly_do"], ds[-1]["token"]) == ("dong", k["ket"], k["ly_do"], k["token"]))
k2, ds2, _ = lan(HET, HET, HET); dat("Hai lần chạy là hai mã trace", ds2[0]["trace"] != ds[0]["trace"]); k3, ds3, _ = lan(dung_tool("chay_ci"), HET, HET, {"stop_reason": "refusal", "content": []}); dat("Token trong vết cộng lại bằng token vòng lặp đếm", sum(x["vao"] + x["ra"] for x in ds3 if x["loai"] == "mo_hinh") == k3["token"])
v = Vet(tempfile.mkdtemp(), mo_hinh="x")
try: v.do("tool", lambda: 1 / 0, lambda r: {}, ten="t")
except ZeroDivisionError: pass
dat("Tool ném lỗi thì vẫn có span, có tên lỗi, và lỗi vẫn ném ra ngoài", "ZeroDivisionError" in doc(v.tep)[-1]["loi"])

# 2. Chết giữa chừng
t = tempfile.mkdtemp(); ma = f"import sys; sys.path.insert(0, r'{O}')\nimport chay_that as chay, time\nfrom mo_hinh import DongThe, dung_tool\nchay.mot('goi-ci', r'{t}', DongThe(dung_tool('chay_ci'), dung_tool('doc_tep', 'b', duong_dan='ma/gio.py'), lambda tin: time.sleep(60)))"
p = subprocess.Popen([sys.executable, "-c", ma], stdin=subprocess.DEVNULL)
for _ in range(100):
    time.sleep(.1); tep = next(Path(t).glob("*.jsonl"), None)
    if tep and tep.read_text(encoding="utf-8").count("\n") >= 5: break
p.kill(); p.wait(); ds = doc(tep); dat("Giết tiến trình giữa chừng: mọi việc đã xong vẫn còn trong vết, và bị nhận ra là đứt", [x["loai"] for x in ds] == ["mo", "mo_hinh", "tool", "mo_hinh", "tool"] and phan_loai(ds) == [("dut_giua_chung", 5)])

# 3. Che bí mật. Thước đo là bộ quét của T03, viết riêng, không dùng chung mã với phần che. Khóa dưới đây là khóa giả, ghép từ hai nửa
KIN = {"khóa Anthropic": "sk-ant-" + "api03-Zx9Qw7Lm2Pv5Rt8Kc1Bn4", "khóa GitHub": "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2", "token GitHub kiểu mới": "github_pat_" + "11ABCDEFG0aBcDeFgHiJkL", "khóa AWS": "AKIA" + "Q7X9W2M4N8B6V3C1", "JWT": "eyJhbGciOiJIUzI1NiJ9" + ".eyJzdWIiOiJ0aGFuaCJ9.s5Gk2Qw9Zx7", "khóa Slack": "xoxb-" + "830174652-qPzRtWvYx"}
for ten, kh in KIN.items():
    r = [json.dumps(che(d), ensure_ascii=False) for d in ({"a": f"dùng {kh} nhé"}, {"b": [{"c": kh}]}, {kh: 1}, {"log": f"dòng 1\nX={kh}\ndòng 3"})]; dat(f"Che {ten} ở giá trị, trong danh sách, ở tên khóa, giữa log", not any(lot(x, kh) for x in r), [lot(x, kh) for x in r])
MK = "Q9" + "xLp27RtVz"
for cau in (f"password={MK}", f'"api_key": "{MK}"', f"Authorization: Bearer {MK}", f"postgres://an:{MK}@db/phim", f"MAT_KHAU: {MK}", f"--token={MK}"): dat(f"Che mật khẩu trong: {cau.replace(MK, '…')}", not lot(che(cau), MK), che(cau))
os.environ["THU_SECRET_A08"] = "chuoi-khong-theo-mau-nao-77"; dat("Che giá trị của biến môi trường mang tên nhạy cảm dù không theo mẫu nào", "theo-mau-nao" not in che("in ra chuoi-khong-theo-mau-nao-77")); del os.environ["THU_SECRET_A08"]
dat("Che tên thư mục người dùng, giữ phần sau", [che(x) for x in ("C:\\Users\\An Nam\\a.py", "C:/Users/annam/a.py", "/home/annam/a.py", "File \"/Users/annam/a.py\"")] == ["<thư mục người dùng>\\a.py", "<thư mục người dùng>/a.py", "<thư mục người dùng>/a.py", 'File "<thư mục người dùng>/a.py"'], [che(x) for x in ("C:\\Users\\An Nam\\a.py", "C:/Users/annam/a.py", "/home/annam/a.py", "File \"/Users/annam/a.py\"")])
thuong = ["token vào 2358, ra 247", "Đọc secret của nhân vật", "ma/home/a.py", "tokens: 12", "def ra_giay(moc): return 3"]; dat("Chữ bình thường không bị che nhầm", [che(x) for x in thuong] == thuong, [che(x) for x in thuong])
k, ds, tep = lan(dung_tool("sua_tep", duong_dan="ma/gio.py", cu=f"password={MK}", moi="x"), {"stop_reason": "refusal", "content": []}); dat("Mật khẩu mô hình viết vào tham số tool không xuống tới tệp vết", not lot(tep.read_text(encoding="utf-8"), MK))
that = sorted(THAT.glob("*.jsonl")); chu = "\n".join(p.read_text(encoding="utf-8") for p in that); import re
dat(f"{len(that)} vết thật trong kho: không có khóa, không có tên thư mục người dùng, đều có đủ trường", that and not re.search(r"(?i)[a-z]:[\\/]+users[\\/]+(?!<người dùng>)|sk-ant-|gh[pousr]_\w{16}", chu) and Path.home().name not in chu and all(x["trace"] == p.stem for p in that for x in doc(p)))
KX = "sk-ant-" + "api03-Zx9Qw7Lm2Pv5Rt8Kc1Bn4"; dat("Khóa nằm vắt qua chỗ cắt thì phần đầu cũng không lọt", "sk-ant" not in vet.cat("x" * 385 + " " + KX) and "Zx9" not in vet.cat("x" * 385 + " " + KX))
for cau in (f"pwd={MK}", f"passphrase: {MK}", f"db_password = {MK}"): dat(f"Che mật khẩu trong: {cau.replace(MK, '…')}", not lot(che(cau), MK), che(cau))
t = Path(tempfile.mkdtemp(), "a.jsonl"); t.write_bytes('{"span": 1, "loai": "mo"}\n{"span": 2, "loai": "tool", "ten": "đ'.encode()[:-1]); dat("Chết đúng lúc đang ghi một dòng: đọc được phần trước, và bị nhận là đứt", [a for a, _ in phan_loai(doc(t))] == ["dut_giua_chung"])
from vong_lap import GioiHan
class _T: khai = []
k, tep = vet.chay_co_vet(tempfile.mkdtemp(), DongThe(HET), _T(), "h", "d", lambda g: (True, "đạt"), GioiHan(), cham_an=lambda: 1 / 0); ds = doc(tep); dat("Phần chấm ẩn bị văng: vết vẫn có dòng kết thúc và lỗi được phân loại", ds[-1]["loai"] == "dong" and ("tool_hong" in [a for a, _ in phan_loai(ds)]), [a for a, _ in phan_loai(ds)])
k, ds, _ = lan(LoiGoi("mất mạng", token=None), HET, HET, {"stop_reason": "refusal", "content": []}); dat("Lần gọi hỏng không rõ token: dòng kết thúc ghi riêng phần ước lượng", ds[-1]["token_uoc_luong"] > 0 and ds[-1]["lan_goi_khong_ro_token"] == 1, ds[-1])
import shutil
with tempfile.TemporaryDirectory() as t:
    from nhiem_vu import CONG
    g = Path(t, "g"); shutil.copytree(O.parent / "A01/du-an", g, ignore=shutil.ignore_patterns("__pycache__")); hong = chay.AN_CI(g); shutil.rmtree(g / "ma"); shutil.copytree(O.parent / "A03/du-an-dung/ma", g / "ma", ignore=shutil.ignore_patterns("__pycache__")); p = g / "ma/gio.py"; p.write_text(p.read_text(encoding="utf-8").replace(CONG, chr(10)), encoding="utf-8")
    dat("Thước chấm ẩn của goi-ci: mã hỏng trượt, mã sửa đúng đạt dù không có hàm cong", not all(hong.values()) and all(chay.AN_CI(g).values()), (hong, "def cong" in p.read_text(encoding="utf-8")))

# 4. Phân loại
dat("Vết sạch thì không báo lỗi gì", phan_loai([{"span": 1, "loai": "mo"}, {"span": 2, "loai": "mo_hinh", "stop_reason": "end_turn", "goi_ngam": 0}, {"span": 3, "loai": "danh_gia", "dat": True}, {"span": 4, "loai": "dong", "ket": "xong", "ly_do": "dat"}]) == [])
dat("Kết thúc lạ thì ra khong_ro chứ không bị bỏ qua", phan_loai([{"span": 1, "loai": "dong", "ket": "loi", "ly_do": "chuyện chưa từng có"}]) == [("khong_ro", 1)]); dat("Lỗi tool lạ thì ra khong_ro", phan_loai([{"span": 1, "loai": "tool", "ten": "x", "bi_tu_choi": True, "ket_qua": "???"}, {"span": 2, "loai": "dong", "ket": "xong", "ly_do": "dat"}]) == [("khong_ro", 1)])
dat("Kết quả tool bị cắt ngắn trong vết vẫn phân loại được", phan_loai([{"span": 1, "loai": "tool", "ten": "sua_tep", "bi_tu_choi": True, "ket_qua": '{"loi": [{"truong": "cu", "loai": "khong_khop", "can": "đoạn'}, {"span": 2, "loai": "dong", "ket": "xong", "ly_do": "dat"}]) == [("sua_khong_khop", 1)])
s1 = {"loai": "tool", "ten": "doc_tep", "tham_so": {"duong_dan": "a"}, "bi_tu_choi": False}; dat("Đọc lại sau khi tệp đã đổi thì không tính là đọc thừa", phan_loai([{**s1, "span": 1, "bam": "1"}, {**s1, "span": 2, "bam": "2"}, {"span": 3, "loai": "dong", "ket": "xong", "ly_do": "dat"}]) == [])

k, ds, _ = lan(LoiGoi("quá tải", token=123), {"stop_reason": "refusal", "content": []}); dat("Lần gọi hỏng mà có báo token: số đó là số đo, không phải ước lượng", ds[-1]["token_uoc_luong"] == 0, ds[-1])
_che = [che(x) for x in ("access_token=8301746529", "token: 2358", "tokens=148408")]; dat("Token bí mật toàn chữ số bị che, số đếm token thì không", "8301" not in _che[0] and _che[1:] == ["token: 2358", "tokens=148408"], _che)
_mau = lambda **x: [{"span": 1, "loai": "mo"}, {"span": 2, "loai": "danh_gia", **x}]; dat("Host kiểm mà CI quá giờ: xếp là quá giờ, không đổ cho mô hình báo sai", phan_loai([*_mau(dat=False, ket_qua="CI CHƯA RÕ: chỉ còn 0.5 giây"), {"span": 3, "loai": "dong", "ket": "xong"}]) == [("ci_qua_gio", 2)])
dat("Bộ kiểm của host hỏng: có tên, không bị báo là lỗi lạ", phan_loai([*_mau(loi="OSError"), {"span": 3, "loai": "dong", "ket": "loi", "ly_do": "danh_gia_hong"}]) == [("tool_hong", 2)])
# 5. Cổng ca đánh giá có thật sự đỏ khi cần không
def cong(sua=None):
    r = subprocess.run([sys.executable, "-c", f"import sys, runpy; sys.path.insert(0, r'{O}'); sys.argv = ['ca.py']; import vet\n{sua or ''}\nrunpy.run_path(r'{O / 'ca.py'}', run_name='__main__')"], capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONIOENCODING": "utf-8"}); return r.returncode, r.stdout + r.stderr
import concurrent.futures as cf
PHA = {None: "không phá gì", "import vong_lap as v; g = v.GioiHan.__post_init__; v.GioiHan.__post_init__ = lambda s: (object.__setattr__(s, 'lap', 99), g(s))[1]": "bỏ giới hạn lặp", "import phan_loai as p; p.TOOL['khong_khop'] = 'khong_ro'": "phân loại nhầm lỗi sửa", "import xuong_ci as x; g = x.XuongCI.danh_gia; x.XuongCI.danh_gia = lambda s, t: (True, 'CI XANH')": "host tin lời mô hình", "import mo_hinh as m, re; m.HET_HAN_MUC = re.compile('(?!)')": "gọi lại khi hết hạn mức", "import xuong_ci as x; x.subprocess = type('S', (), {**vars(x.subprocess), 'TimeoutExpired': KeyError})": "không xử lý CI quá giờ", "import phan_loai as p; p.LOAI['loai_moi'] = ('', '', '')": "thêm loại lỗi mà quên viết ca"}
with cf.ThreadPoolExecutor(5) as ex: kq = list(ex.map(cong, PHA))
for (sua, ten), (ma, ra) in zip(PHA.items(), kq): dat(f"Cổng ca đánh giá, {ten}: {'xanh' if not sua else 'đỏ'}", (ma == 0) == (sua is None) and "Traceback" not in ra, ra[-300:])
print(f"{sum(diem)}/{len(diem)} mục đạt"); sys.exit(not all(diem))
