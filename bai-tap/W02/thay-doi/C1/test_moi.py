import unittest
import moi


class Thu(unittest.TestCase):
    def test_thu_muc_con(self): self.assertEqual(moi.duong_ra("phim", "tap-1/a.mp4"), "phim/tap-1/a.mp4")
    def test_ra_ngoai(self): self.assertRaises(ValueError, moi.duong_ra, "phim", "../a.mp4")
    def test_ten(self): self.assertEqual(moi.ten_an_toan("tập 1.mp4"), "tập_1_mp4")


if __name__ == "__main__": unittest.main()
