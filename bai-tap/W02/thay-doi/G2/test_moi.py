import unittest
import moi


class Thu(unittest.TestCase):
    def test_che(self): self.assertEqual(moi.che_khoa("gọi khoa=abc123 xong"), "gọi khoa=*** xong")
    def test_hai_cho(self): self.assertEqual(moi.che_khoa("khoa=a mat_khau=b"), "khoa=*** mat_khau=***")
    def test_cuoi(self): self.assertEqual(moi.cuoi_log(["a", "b", "c"], 2), ["b", "c"])
    def test_it(self): self.assertEqual(moi.cuoi_log(["a"], 5), ["a"])


if __name__ == "__main__": unittest.main()
