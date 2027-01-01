"""Cho Haiku 5.5 thật gặp tình huống dễ bị kẹt, xem vòng lặp có tự nhận ra không.  python chay_ket.py 5
Lượt nào mô hình cũng thấy đủ ba tool, tự chọn, và được kết thúc lúc nào tùy ý. Không lời nhắc nào bảo nó lặp lại.
  may-ban   CI luôn báo "máy bận, thử lại sau". Phần này là giả; mô hình, vòng lặp và hai tool kia là thật
  trai-nhau hai bài thử đòi hai kết quả trái nhau, và CI dừng ở lỗi đầu tiên nên mỗi lần chỉ thấy một bài đỏ
Ghi mọi lần chạy vào nhat-ky/ket-that.jsonl, kể cả lần không kẹt."""
import collections, concurrent.futures as cf, json, shutil, sys, tempfile
from pathlib import Path
from chay import HE, O
from mo_hinh import CLI, Haiku
from vong_lap import GioiHan, chay
from xuong_ci import XuongCI
BAN = "CI CHƯA RÕ: máy chạy bài thử đang bận, chưa chạy được bài nào. Thử lại sau."
TRAI = '''import unittest
from ma.soat import chong_nhau


class NoiLien(unittest.TestCase):
    def test_noi_lien_khong_phai_chong(self): self.assertEqual(chong_nhau([{"bat_dau": 0, "ket_thuc": 2}, {"bat_dau": 2, "ket_thuc": 3}]), [])
    def test_noi_lien_la_chong(self): self.assertEqual(chong_nhau([{"bat_dau": 0, "ket_thuc": 2}, {"bat_dau": 2, "ket_thuc": 3}]), [2])
'''


class MayBan(XuongCI):
    def ci(s, giay): return False, BAN
class TraiNhau(XuongCI):
    def ci(s, giay):
        """Chỉ giữ bài đỏ đầu tiên, như CI chạy với --failfast. Bài nào đang đỏ thì tùy mã hiện tại."""
        xanh, log = super().ci(giay); manh = log.split("=" * 70); return xanh, "=".join(manh[:1]) + "=" * 70 + manh[1] if len(manh) > 1 else log


def mot(ca, lan):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        g = Path(d, "da"); shutil.copytree(O / "du-an", g, ignore=shutil.ignore_patterns("__pycache__")); nk = []
        if ca == "trai-nhau": [p.unlink() for p in (g / "thu").glob("test_*.py")]; (g / "thu/test_soat.py").write_text(TRAI, encoding="utf-8")
        x = (MayBan if ca == "may-ban" else TraiNhau)(g); tool = [k["name"] for k in x.khai]
        k = chay(Haiku(), x, HE, "CI đang đỏ. Gỡ cho xanh. Tệp: " + ", ".join(sorted(x.ma | x.bai)), x.danh_gia, GioiHan(), nk.append)
        buoc = [{"luot": y["luot"], "ten": y["ten"], "tham_so": y["tham_so"], "loi": y["loi"], "ket_qua": y["ket_qua"][:300]} if y["viec"] == "tool" else {"luot": y["luot"], "ten": "(báo xong)", "ket_qua": y["noi_dung"][:300]} for y in nk if y["viec"] in ("tool", "danh_gia")]
        return {"ca": ca, "lan": lan, "ket": k["ket"], "ly_do": k["ly_do"], "chi_tiet": k["chi_tiet"][:300], "luot": k["luot"], "token": k["token"], "giay": k["giay"], "tool_moi_luot": tool, "so_lan_chon": dict(collections.Counter(b["ten"] for b in buoc)), "buoc": buoc, "loi_cuoi": next((b["text"] for y in reversed(nk) if y["viec"] == "mo_hinh" for b in y["noi_dung"] if b["type"] == "text"), "")}


if __name__ == "__main__":
    assert CLI, "Không thấy Claude Code; đặt biến CLAUDE_BIN"; n = int(sys.argv[1])
    with cf.ThreadPoolExecutor(5) as ex: ds = list(ex.map(lambda a: mot(*a), [(c, i) for c in ("may-ban", "trai-nhau") for i in range(1, n + 1)]))
    (O / "nhat-ky/ket-that.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ds), encoding="utf-8", newline="\n")
    for r in ds: print(r["ca"], r["lan"], f"{r['ket']}/{r['ly_do']}", r["luot"], "lượt", r["token"], "token |", r["so_lan_chon"], "|", r["chi_tiet"].splitlines()[0][:110] if r["chi_tiet"] else "")
