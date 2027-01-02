import unittest
import moi


class Thu(unittest.TestCase):
    def test_chu(self): self.assertTrue(moi.duoc_lam("chu", "xoa"))
    def test_khach(self): self.assertFalse(moi.duoc_lam("khach", "xoa"))
    def test_dung(self): self.assertTrue(moi.duoc_lam("dung", "sua"))
    def test_trang(self): self.assertEqual(moi.so_trang(25, 10), 3)
    def test_rong(self): self.assertEqual(moi.so_trang(0, 10), 1)


if __name__ == "__main__": unittest.main()
