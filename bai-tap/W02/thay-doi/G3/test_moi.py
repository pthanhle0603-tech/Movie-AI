import unittest
import moi


class Thu(unittest.TestCase):
    def test_the(self): self.assertEqual(moi.the_loi("Chào & tạm biệt"), "<p>Chào &amp; tạm biệt</p>")
    def test_ma(self): self.assertEqual(moi.the_loi("<b>\"'"), "<p>&lt;b&gt;&quot;&#x27;</p>")
    def test_dem(self): self.assertEqual(moi.dem_tu(" con  tôi về "), 3)
    def test_rong(self): self.assertEqual(moi.dem_tu(""), 0)


if __name__ == "__main__": unittest.main()
