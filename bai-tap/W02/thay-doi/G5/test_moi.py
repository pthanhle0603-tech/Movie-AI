import unittest
import moi


class Thu(unittest.TestCase):
    def test_dung(self): self.assertTrue(moi.duoc_tai("https://kho.vn/a.wav", "kho.vn"))
    def test_con(self): self.assertTrue(moi.duoc_tai("https://tai.kho.vn/a.wav", "kho.vn"))
    def test_http(self): self.assertFalse(moi.duoc_tai("http://kho.vn/a.wav", "kho.vn"))
    def test_la(self): self.assertFalse(moi.duoc_tai("https://la.com/a.wav", "kho.vn"))
    def test_ten(self): self.assertEqual(moi.ten_tu_url("https://kho.vn/x/mua.wav?v=2"), "mua.wav")


if __name__ == "__main__": unittest.main()
