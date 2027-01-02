import unittest
import moi


class Thu(unittest.TestCase):
    def test_khung(self): self.assertEqual(moi.dem_khung(1500, 24), 36)
    def test_tron_len(self): self.assertEqual(moi.dem_khung(1010, 24), 25)
    def test_am(self): self.assertRaises(ValueError, moi.dem_khung, -1, 24)
    def test_cat(self): self.assertEqual(moi.lenh_cat("a.mp4", "b.mp4", 1, 2), ["ffmpeg", "-ss", "1", "-to", "2", "-i", "a.mp4", "b.mp4"])
    def test_ten_gach(self): self.assertEqual(moi.lenh_cat("-y.mp4", "-b.mp4", 1, 2)[-3:], ["-i", "./-y.mp4", "./-b.mp4"])
    def test_nguoc(self): self.assertRaises(ValueError, moi.lenh_cat, "a", "b", 2, 2)


if __name__ == "__main__": unittest.main()
