import unittest
import moi


class Thu(unittest.TestCase):
    def test_sao(self): self.assertTrue(moi.khop_ma("LS03-ban-nhap", "LS*"))
    def test_khac(self): self.assertFalse(moi.khop_ma("TC01", "LS*"))
    def test_nua(self): self.assertEqual(moi.phan_tram(5, 10), 50)
    def test_rong(self): self.assertEqual(moi.phan_tram(0, 0), 0)


if __name__ == "__main__": unittest.main()
