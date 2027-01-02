import unittest
import moi


class Thu(unittest.TestCase):
    def test_thuong(self): self.assertEqual(moi.hang_csv(["cảnh 1", "4"]), "cảnh 1,4")
    def test_cong_thuc(self): self.assertEqual(moi.o_csv("=1+1"), "'=1+1")
    def test_phay(self): self.assertEqual(moi.o_csv("a,b"), chr(34) + "a,b" + chr(34))


if __name__ == "__main__": unittest.main()
