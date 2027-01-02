import unittest
import moi


class Thu(unittest.TestCase):
    def test_doc(self): self.assertEqual(moi.doc_cau_hinh("a = 1\n\n# ghi chú\nb=x=y"), {"a": "1", "b": "x=y"})
    def test_hong(self): self.assertRaises(ValueError, moi.doc_cau_hinh, "a")
    def test_ma(self): self.assertEqual(moi.ma_tap("ls", 3), "LS03")
    def test_so(self): self.assertRaises(ValueError, moi.ma_tap, "ls", 0)


if __name__ == "__main__": unittest.main()
