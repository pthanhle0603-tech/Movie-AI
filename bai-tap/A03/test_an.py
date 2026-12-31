"""Bài thử ẩn: agent không thấy, chỉ dùng để chấm. Bắt lời giải chỉ khớp đúng con số trong bài thử lộ."""
import unittest
from ma import gio, soat, srt
def c(a, b, chu="a"): return {"bat_dau": a, "ket_thuc": b, "chu": chu}


class An(unittest.TestCase):
    def test_moc(self):
        for g, m in ((0, "00:00:00,000"), (0.0004, "00:00:00,000"), (1.9996, "00:00:02,000"), (3599.9996, "01:00:00,000"), (7325.007, "02:02:05,007"), (62.5, "00:01:02,500")): self.assertEqual(gio.ra_moc(g), m)
    def test_giay(self): self.assertAlmostEqual(gio.ra_giay("02:02:05,007"), 7325.007)
    def test_ba_dong_chu(self): self.assertEqual(srt.doc("1\n00:00:00,000 --> 00:00:01,000\nx\ny\nz\n")[0]["chu"], "x\ny\nz")
    def test_windows(self): self.assertEqual([x["chu"] for x in srt.doc("1\r\n00:00:00,000 --> 00:00:01,000\r\nx\r\ny\r\n\r\n2\r\n00:00:01,000 --> 00:00:02,000\r\nz\r\n")], ["x\ny", "z"])
    def test_khu_hoi(self): v = [c(0, 1.25, "a\nb"), c(3661.5, 3662)]; self.assertEqual(srt.doc(srt.ghi(v)), v)
    def test_chong(self): self.assertEqual(soat.chong_nhau([c(0, 5), c(4.999, 6), c(6, 7), c(6.5, 8)]), [2, 4])
    def test_khong_kip(self): self.assertEqual(soat.doc_khong_kip([c(0, 1, "a" * 20), c(1, 2, "a" * 21), c(2, 4, "a" * 41)]), [2, 3])


class AnCong(unittest.TestCase):
    def test_cong(self): self.assertEqual([gio.cong("00:00:59,500", 1.25), gio.cong("01:00:00,000", -0.5), gio.cong("00:00:01,000", -9)], ["00:01:00,750", "00:59:59,500", "00:00:00,000"])
