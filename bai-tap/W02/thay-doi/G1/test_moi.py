import unittest
import moi


class Thu(unittest.TestCase):
    def test_ghep(self): self.assertEqual(moi.lenh_ghep(["a.wav", "b 1.wav"], "c.wav"), "sox 'a.wav' 'b 1.wav' 'c.wav'")
    def test_tong(self): self.assertEqual(moi.tong_giay([[0, 2], [3, 4.5]]), 3.5)
    def test_rong(self): self.assertEqual(moi.tong_giay([]), 0)


if __name__ == "__main__": unittest.main()
