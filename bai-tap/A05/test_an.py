"""Bài thử ẩn: agent không thấy. Bắt phần chỉ có trong lời người dùng và trong quy ước."""
import inspect, unittest
from ma import chia, gio, soat, srt, ten_tep, vtt


class An(unittest.TestCase):
    def test_toc_do_theo_nguoi_dung(self): c = lambda n: [{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * n}]; self.assertEqual([soat.doc_khong_kip(c(17)), soat.doc_khong_kip(c(18))], [[], [1]])
    def test_quy_uoc_ten_dai(self): self.assertEqual(ten_tep.ten_tep(12, "Người ở lại: chuyện chưa kể về một mùa nước lũ năm Thìn", "vtt", "en"), "tap-012_nguoi-o-lai-chuyen-chua-ke-ve-mot-mua_en.vtt")
    def test_chu_d(self): self.assertEqual(ten_tep.ten_tep(1, "Đi đâu?", "srt"), "tap-001_di-dau_vi.srt")
    def test_chu_ky_ham_giu_nguyen(self): self.assertEqual([str(inspect.signature(f)) for f in (gio.ra_moc, chia.chia, ten_tep.ten_tep, soat.doc_khong_kip)], ["(giay, dau=',')", "(chu, dai=42)", "(so_tap, ten_phim, duoi, ngon_ngu='vi')", "(cau)"])
    def test_tu_dai_hon_dong(self): self.assertEqual(chia.chia("a " + "b" * 50 + " c", 20), "a\n" + "b" * 50 + "\nc")
    def test_lam_tron_vtt(self): self.assertIn("00:01:00.000", vtt.xuat([{"bat_dau": 59.9996, "ket_thuc": 61, "chu": "x"}]))
    def test_nhieu_dong_windows(self): self.assertEqual(srt.doc("1\r\n00:00:01,000 --> 00:00:02,000\r\na\r\nb\r\nc\r\n")[0]["chu"], "a\nb\nc")
