import unittest
import moi


class Thu(unittest.TestCase):
    def test_nhan(self): self.assertTrue(moi.nhan_tep("Mua.WAV", 100))
    def test_la(self): self.assertFalse(moi.nhan_tep("a.exe", 100))
    def test_nang(self): self.assertFalse(moi.nhan_tep("a.wav", 5001))
    def test_ten(self): self.assertEqual(moi.ten_luu("7", "x/y/mua.wav"), "7-mua.wav")


if __name__ == "__main__": unittest.main()
