import unittest
from ma import gio, soat, srt

MAU = "1\n00:00:00,000 --> 00:00:02,500\nAi đã giết người con gái ấy?\n\n2\n00:00:02,500 --> 00:00:04,000\nNó là con gái tôi.\nTôi đã chôn nó rồi.\n"


class ThuGio(unittest.TestCase):
    def test_ra_giay(self): self.assertEqual(gio.ra_giay("01:01:02,500"), 3662.5)
    def test_ra_moc(self): self.assertEqual(gio.ra_moc(3662.5), "01:01:02,500")
    def test_lam_tron_len_giay_moi(self): self.assertEqual(gio.ra_moc(59.9996), "00:01:00,000")


class ThuSrt(unittest.TestCase):
    def test_hai_dong_chu(self): self.assertEqual(srt.doc(MAU)[1]["chu"], "Nó là con gái tôi.\nTôi đã chôn nó rồi.")
    def test_doc_roi_ghi_y_nguyen(self): self.assertEqual(srt.ghi(srt.doc(MAU)), MAU)
    def test_tep_tu_windows(self): self.assertEqual(srt.doc(MAU.replace("\n", "\r\n")), srt.doc(MAU))


class ThuSoat(unittest.TestCase):
    def test_noi_lien_khong_phai_chong(self): self.assertEqual(soat.chong_nhau(srt.doc(MAU)), [])
    def test_chong_that(self): self.assertEqual(soat.chong_nhau([{"bat_dau": 0, "ket_thuc": 2}, {"bat_dau": 1.5, "ket_thuc": 3}]), [2])
    def test_doc_khong_kip_dem_tu_mot(self): self.assertEqual(soat.doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * 30}]), [1])


if __name__ == "__main__": unittest.main()
