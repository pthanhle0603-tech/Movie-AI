import unittest
import moi


class Thu(unittest.TestCase):
    def test_trong(self): self.assertEqual(moi.trang_sau("/phim/1", "/"), "/phim/1")
    def test_ngoai(self): self.assertEqual(moi.trang_sau("https://la.com", "/"), "/")
    def test_con(self): self.assertFalse(moi.het_han(100, 150, 60))
    def test_het(self): self.assertTrue(moi.het_han(100, 200, 60))


if __name__ == "__main__": unittest.main()
