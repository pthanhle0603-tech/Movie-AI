import unittest
import moi


class Thu(unittest.TestCase):
    def test_loc(self): self.assertEqual(moi.dong_lenh_loc("a:b"), "drawtext=text='a" + chr(92) + ":b'")
    def test_moc(self): self.assertEqual(moi.moc(65), "01:05")


if __name__ == "__main__": unittest.main()
