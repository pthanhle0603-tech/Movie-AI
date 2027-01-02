import unittest
import moi


class Thu(unittest.TestCase):
    def test_chong(self): self.assertEqual(moi.gop_khoang([[3, 5], [1, 4]]), [[1, 5]])
    def test_roi(self): self.assertEqual(moi.gop_khoang([[1, 2], [3, 4]]), [[1, 2], [3, 4]])
    def test_ten(self): self.assertEqual(moi.hien_ten(" a" + chr(7) + "b "), "ab")
    def test_rong(self): self.assertEqual(moi.hien_ten(" "), "(không tên)")


if __name__ == "__main__": unittest.main()
