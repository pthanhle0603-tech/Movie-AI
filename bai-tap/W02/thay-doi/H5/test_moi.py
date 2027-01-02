import unittest
import moi


class Thu(unittest.TestCase):
    def test_dien(self): self.assertEqual(moi.dien_mau("Chào {ten}", {"ten": "An"}), "Chào An")
    def test_thieu(self): self.assertEqual(moi.dien_mau("{x}", {}), "{x}")
    def test_ngan(self): self.assertEqual(moi.rut_gon("abc", 3), "abc")
    def test_dai(self): self.assertTrue(moi.rut_gon("abcdef", 3).endswith("…"))


if __name__ == "__main__": unittest.main()
