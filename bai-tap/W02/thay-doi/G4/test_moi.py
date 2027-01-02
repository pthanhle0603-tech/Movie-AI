import unittest
import moi


class Thu(unittest.TestCase):
    def test_anh(self): self.assertEqual(moi.the_anh("a.png", "<bìa>"), '<img src="a.png" alt="&lt;bìa&gt;">')
    def test_phut(self): self.assertEqual(moi.phut_doc(250, 200), 2)
    def test_khong(self): self.assertEqual(moi.phut_doc(0, 200), 0)


if __name__ == "__main__": unittest.main()
