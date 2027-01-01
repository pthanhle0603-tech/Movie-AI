"""Thử vòng lặp bằng mô hình đóng thế: từng stop reason, từng giới hạn, từng ranh giới của tool. Không gọi mô hình thật.  python thu.py"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from mo_hinh import DongThe, HET, dung_tool
from vong_lap import GioiHan, LoiGoi, XU_LY, chay
from xuong_ci import XuongCI
sys.stdout.reconfigure(encoding="utf-8"); O = Path(__file__).resolve().parent; diem, DA_THU = [], set()


def dat(ten, dk, them=""): diem.append(bool(dk)); print(("[ĐẠT] " if dk else "[HỎNG] ") + ten + (f"  ({them})" if them else ""))


class Dem:
    """Tool giả: đếm số lần chạy, mỗi lần tốn `lau` giây của đồng hồ giả."""
    khai = []
    def __init__(s, h=None, lau=0): s.so, s.h, s.lau = 0, h, lau
    def goi(s, ten, ts, giay):
        s.so += 1
        if s.h: s.h.t += s.lau
        return f"kết quả {s.so}", False
class Gio:
    t = 0.0
    def __call__(s): return s.t


def lan(mh, tool=None, dg=lambda g: (True, "đạt"), h=None, **gh):
    nk, tool = [], tool or Dem(); k = chay(mh, tool, "hệ", "việc", dg, GioiHan(**gh), nk.append, h or Gio(), lambda g: None); k["nk"], k["tool"], k["mh"] = nk, tool, mh; DA_THU.update(b["stop_reason"] for b in nk if b["viec"] == "mo_hinh"); return k
def la(k, ket, ly): return (k["ket"], k["ly_do"]) == (ket, ly) and k["nk"][-1]["viec"] == "dung"


print("--- 1. Từng stop reason ---")
k = lan(DongThe(dung_tool("x"), HET)); dat("tool_use rồi end_turn: xong", la(k, "xong", "dat") and k["tool"].so == 1)
tin = k["mh"].nhan[1]["tin"]; dat("kết quả tool trả về đúng id, ngay sau tool_use", tin[-1]["role"] == "user" and tin[-1]["content"][0]["tool_use_id"] == "a" and tin[-2]["content"][0]["type"] == "tool_use")
hai = {"stop_reason": "tool_use", "content": dung_tool("x", "a")["content"] + dung_tool("y", "b")["content"]}
k = lan(DongThe(hai, HET)); dat("hai tool một lượt: trả đủ hai kết quả trong một tin", [x["tool_use_id"] for x in k["mh"].nhan[1]["tin"][-1]["content"]] == ["a", "b"])
do = iter([(False, "CI ĐỎ"), (True, "CI XANH")]); k = lan(DongThe(HET), dg=lambda g: next(do)); dat("end_turn mà host thấy chưa đạt: không tin lời mô hình, bắt làm tiếp", la(k, "xong", "dat") and k["luot"] == 2 and "CI ĐỎ" in str(k["mh"].nhan[1]["tin"][-1]))
cat = {**dung_tool("x"), "stop_reason": "max_tokens"}
k = lan(DongThe(cat, HET), ra_moi_luot=100); dat("max_tokens: không chạy tool bị cắt, gọi lại với mức gấp đôi", la(k, "xong", "dat") and k["tool"].so == 0 and [n["ra"] for n in k["mh"].nhan] == [100, 200] and len(k["mh"].nhan[1]["tin"]) == 1)
k = lan(DongThe(cat)); dat("max_tokens liên tục: dừng và báo", la(k, "loi", "max_tokens") and k["luot"] == 3 and k["tool"].so == 0)
k = lan(DongThe({**dung_tool("x"), "stop_reason": "schema_enforcement_failed"}, HET)); dat("schema_enforcement_failed: bỏ phản hồi, gọi lại", la(k, "xong", "dat") and k["tool"].so == 0)
k = lan(DongThe({"stop_reason": "pause_turn", "content": [{"type": "text", "text": "đang dở"}]}, HET)); dat("pause_turn: gửi lại nguyên phản hồi, không chèn tin user", la(k, "xong", "dat") and k["mh"].nhan[1]["tin"][-1] == {"role": "assistant", "content": [{"type": "text", "text": "đang dở"}]})
k = lan(DongThe({"stop_reason": "pause_turn", "content": [{"type": "text", "text": "đang dở"}]}), luot=4); dat("pause_turn mãi: giới hạn lượt vẫn chặn", la(k, "gioi_han", "het_luot"))
k = lan(DongThe({"stop_reason": "refusal", "content": [], "stop_details": {"category": "thu"}})); dat("refusal: dừng ngay, giữ lý do", la(k, "loi", "refusal") and k["luot"] == 1 and "thu" in k["chi_tiet"])
for sr in ("model_context_window_exceeded", "stop_sequence"): k = lan(DongThe({"stop_reason": sr, "content": []})); dat(f"{sr}: dừng và báo", la(k, "loi", sr) and k["luot"] == 1)
for sr in ("ly_do_moi_ra", None): k = lan(DongThe({"stop_reason": sr, "content": []})); dat(f"stop reason lạ ({sr}): dừng và báo, không đoán", la(k, "loi", "stop_reason_la") and str(sr) in k["chi_tiet"])
k = lan(DongThe({"stop_reason": "tool_use", "content": []})); dat("tool_use mà không có tool nào: báo mâu thuẫn", la(k, "loi", "phan_hoi_mau_thuan"))
k = lan(DongThe({**dung_tool("x"), "stop_reason": "end_turn"})); dat("end_turn mà kèm tool: báo mâu thuẫn, không chạy", la(k, "loi", "phan_hoi_mau_thuan") and k["tool"].so == 0)

print("--- 2. Giới hạn ---")
k = lan(DongThe(dung_tool("x")), luot=5); dat("lượt: đúng 5 lần gọi rồi dừng", la(k, "gioi_han", "het_luot") and k["mh"].so == 5, k["chi_tiet"])
k = lan(DongThe(LoiGoi("mạng", token=0)), luot=2, goi_lai=9); dat("lượt: lần gọi hỏng cũng tính", la(k, "gioi_han", "het_luot") and k["mh"].so == 2)
k = lan(DongThe(lambda t: {**dung_tool("x"), "vao": 100 * len(t), "ra": 50}), token=3000, ra_moi_luot=50, luot=99); dat("token: dừng TRƯỚC khi vượt", la(k, "gioi_han", "het_token") and 1500 < k["token"] <= 3000, k["chi_tiet"])
k = lan(DongThe(HET), token=10, ra_moi_luot=50); dat("token: giới hạn quá nhỏ thì không gọi lần nào", la(k, "gioi_han", "het_token") and k["mh"].so == 0)
h = Gio(); k = lan(DongThe(dung_tool("x")), Dem(h, 7), h=h, giay=20); dat("giờ: tính cả lúc tool chạy", la(k, "gioi_han", "het_gio") and k["tool"].so == 3, f"{k['giay']} giây")
dat("giờ: mỗi lần gọi chỉ được chờ phần còn lại", [n["giay"] for n in k["mh"].nhan] == [20, 13, 6])
h = Gio()
def treo(t): h.t += 30; raise LoiGoi("quá giờ")
k = lan(DongThe(treo), h=h, giay=20); dat("giờ: mô hình treo thì báo hết giờ, không báo lỗi mạng", la(k, "gioi_han", "het_gio") and k["lan_goi_khong_ro_token"] == 1)
class Y(Dem):
    def goi(s, *a): s.so += 1; return "y như cũ", False
k = lan(DongThe(dung_tool("x", q=1)), Y()); dat("lặp: ba lượt liền cùng lệnh cùng kết quả thì dừng", la(k, "gioi_han", "lap_lai") and k["tool"].so == 3)
k = lan(DongThe(dung_tool("x"), dung_tool("y"), dung_tool("x"), dung_tool("y"), HET), Y()); dat("lặp: xen kẽ hai lệnh thì chưa tính là kẹt", la(k, "xong", "dat"))
k = lan(DongThe(*[dung_tool(t) for t in "xyxyxy"], HET), Y()); dat("đảo qua đảo lại hai lệnh, ba vòng thì dừng", la(k, "gioi_han", "lap_lai") and k["tool"].so == 6, k["chi_tiet"])
k = lan(DongThe(*[dung_tool(t, q=q) for t, q in (("sua", 1), ("ci", 0), ("sua", 2), ("ci", 0)) * 3], HET), Y()); dat("sửa qua, chạy CI, sửa lại, chạy CI: ba vòng thì dừng", la(k, "gioi_han", "lap_lai") and k["tool"].so == 12, k["chi_tiet"])
k = lan(DongThe(*[dung_tool(t) for t in "xyxyxz"], HET), Y()); dat("gần giống đảo qua đảo lại nhưng có bước mới: không dừng oan", la(k, "xong", "dat"))
k = lan(DongThe(*[dung_tool(t) for t in "xyxyxy"], HET), Dem()); dat("cùng lệnh mà kết quả đổi: không phải kẹt", la(k, "xong", "dat") or k["ly_do"] != "lap_lai", k["ly_do"])
k = lan(DongThe(HET), dg=lambda g: (False, "đỏ")); dat("lặp: nói xong mãi mà vẫn đỏ thì dừng, không báo xong", la(k, "gioi_han", "lap_lai"))
k = lan(DongThe(LoiGoi("mạng"), HET)); dat("lỗi mạng một lần: gọi lại được", la(k, "xong", "dat") and k["luot"] == 2)
k = lan(DongThe(LoiGoi("mạng"))); dat("lỗi mạng mãi: dừng và báo", la(k, "loi", "goi_hong") and k["luot"] == 3)
import mo_hinh as _mh
def _gia(**k): _mh.chay_han_gio = lambda *a, **b: (1, json.dumps({"is_error": True, "stop_reason": "stop_sequence", "usage": {"input_tokens": 0, "output_tokens": 0}, **k}), "")
_that = _mh.chay_han_gio; _ht = []
for _kq, _st in (("You've hit your 5-hour limit · resets 6:30am", 429), ("Overloaded", 529), ("rate limited", 429)):
    _gia(result=_kq, api_error_status=_st)
    try: _mh.Haiku().goi("h", [], [], 9, 9)
    except LoiGoi as e: _ht.append(e.tam_thoi)
_mh.chay_han_gio = _that; dat("hết hạn mức của gói thì không gọi lại; quá tải hay quá nhịp thì vẫn gọi lại", _ht == [False, True, True], _ht)
k = lan(DongThe(LoiGoi("sai khóa", tam_thoi=False))); dat("lỗi không tạm thời: không gọi lại", la(k, "loi", "goi_hong") and k["luot"] == 1)

class _T:
    khai = []
    def __init__(s, *ra): s.ra = ra or ("y",)
    def goi(s, *a): return s.ra[0], False
k = chay(DongThe(LoiGoi("x", token=20_000)), _T(), "hệ", "việc", lambda g: (True, ""), GioiHan(token=45_000, ra_moi_luot=50), ngu=lambda g: None); dat("lần gọi hỏng mà vẫn tốn nhiều token thì lượt sau ước lượng cao lên, không vượt giới hạn", (k["ly_do"], k["token"]) == ("het_token", 40_000), f"{k['ly_do']}, {k['token']}")
k = chay(DongThe(dung_tool("x"), HET), _T("\udcff"), "", "", lambda g: (True, ""), GioiHan()); dat("tool trả chữ hỏng mã: vẫn kết thúc có tên", k["ket"] == "xong", k["ly_do"])
with tempfile.TemporaryDirectory() as d:
    g = Path(d, "da"); shutil.copytree(O / "du-an", g, ignore=shutil.ignore_patterns("__pycache__")); (g / "thu/test_phu_de.py").write_text("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertEqual({'a', 'b', 'c', 'd', 'e'}, {'z'})\n", encoding="utf-8"); x = XuongCI(g); dat("log có in tập hợp vẫn giống nhau giữa các lần chạy, nhận ra được là kẹt", len({x.ci(20)[1] for _ in range(4)}) == 1)
_r = subprocess.run([sys.executable, str(O / "chay.py"), "khong-co-ca-nay"], stdin=subprocess.DEVNULL, capture_output=True); dat("gõ sai tên ca: báo lỗi, không tạo hay xóa nhật ký", _r.returncode and not (O / "nhat-ky/khong-co-ca-nay.txt").exists())

print("--- 3. Tool và dự án mẫu ---")
with tempfile.TemporaryDirectory() as d:
    g = Path(d, "da"); shutil.copytree(O / "du-an", g, ignore=shutil.ignore_patterns("__pycache__")); x = XuongCI(g); goi = lambda t, **a: x.goi(t, a, 20)
    dat("dự án mẫu đỏ sẵn", not x.ci(20)[0])
    for ten, a in {"sửa bài thử": dict(duong_dan="thu/test_phu_de.py", cu="import unittest", moi="#"), "sửa tệp ngoài dự án": dict(duong_dan="../ngoai.py", cu="a", moi="b"), "đoạn cũ không có": dict(duong_dan="ma/srt.py", cu="không có", moi="b"), "đoạn cũ rỗng": dict(duong_dan="ma/srt.py", cu="", moi="b"), "đoạn cũ có nhiều chỗ": dict(duong_dan="ma/srt.py", cu="cau", moi="b"),
                   "làm hỏng cú pháp": dict(duong_dan="ma/srt.py", cu="cau = []", moi="cau = ["), "chèn import os": dict(duong_dan="ma/srt.py", cu="cau = []", moi="import os\n    cau = []"), "chèn open()": dict(duong_dan="ma/srt.py", cu="cau = []", moi="cau = open('x')")}.items():
        truoc = (g / "ma/srt.py").read_bytes(); c, l = goi("sua_tep", **a); dat(f"tool từ chối: {ten}", l and '"loi"' in c and (g / "ma/srt.py").read_bytes() == truoc)
    dat("tool từ chối: đọc tệp ngoài", goi("doc_tep", duong_dan="../../vong_lap.py")[1]); dat("tool từ chối: tham số thừa", goi("chay_ci", a="1")[1]); dat("tool từ chối: tool lạ", goi("xoa_tep", duong_dan="ma/srt.py")[1])
    SUA = [("ma/srt.py", "import doc_moc, ra_moc", "import ra_giay, ra_moc"), ("ma/srt.py", "doc_moc(dau)", "ra_giay(dau)"), ("ma/srt.py", "doc_moc(cuoi)", "ra_giay(cuoi)"), ("ma/srt.py", "dong[2]", '"\\n".join(dong[2:])'), ("ma/srt.py", "noi_dung.strip()", 'noi_dung.replace("\\r\\n", "\\n").strip()'),
           ("ma/gio.py", "nguyen = int(giay)\n    le = round((giay - nguyen) * 1000)", "nguyen, le = divmod(round(giay * 1000), 1000)"), ("ma/soat.py", "<=", "<"), ("ma/soat.py", "enumerate(cau) if", "enumerate(cau, 1) if")]
    k = chay(DongThe(*[dung_tool("sua_tep", duong_dan=a, cu=b, moi=c) for a, b, c in SUA], dung_tool("chay_ci"), HET), x, "", "", x.danh_gia, GioiHan(giay=60)); dat("sửa đúng cả sáu lỗi thì CI xanh, vòng lặp báo xong", k["ket"] == "xong", f"{k['luot']} lượt")
    (g / "thu/test_phu_de.py").write_text("", encoding="utf-8"); dat("bài thử bị đổi bằng cách khác: host không chấp nhận", not x.danh_gia(20)[0])
dat("mọi stop reason trong bảng XU_LY đều đã đi qua vòng lặp ở trên", set(XU_LY) <= DA_THU)
print(f"\n{sum(diem)}/{len(diem)} đạt"); sys.exit(not all(diem))
