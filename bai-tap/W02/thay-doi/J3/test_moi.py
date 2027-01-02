import unittest
import moi


class Thu(unittest.TestCase):
    def test_an(self): self.assertEqual(moi.an_thu("lan@phim.vn"), "l***@phim.vn")
    def test_chua(self): self.assertFalse(moi.khoa_dang_nhap(1, 5))
    def test_khoa(self): self.assertTrue(moi.khoa_dang_nhap(9, 5))


if __name__ == "__main__": unittest.main()
