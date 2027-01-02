import unittest
import moi


class Thu(unittest.TestCase):
    def test_1(self): self.assertEqual(moi.dong_lenh_loc("a:b"), "drawtext=text='a" + chr(92) + ":b'")
    def test_2(self): self.assertEqual(moi.moc(65), "01:05")
    def test_3(self): self.assertEqual(moi.trang_sau("/phim/1", "/"), "/phim/1")
    def test_4(self): self.assertEqual(moi.trang_sau("https://la.com", "/"), "/")
    def test_5(self): self.assertFalse(moi.het_han(100, 150, 60))
    def test_6(self): self.assertTrue(moi.het_han(100, 200, 60))
    def test_7(self): self.assertTrue(moi.nhan_tep("Mua.WAV", 100))
    def test_8(self): self.assertFalse(moi.nhan_tep("a.exe", 100))
    def test_9(self): self.assertFalse(moi.nhan_tep("a.wav", 5001))
    def test_10(self): self.assertEqual(moi.ten_luu("7", "x/y/mua.wav"), "7-mua.wav")
    def test_11(self): self.assertEqual(moi.dien_mau("Chào {ten}", {"ten": "An"}), "Chào An")
    def test_12(self): self.assertEqual(moi.dien_mau("{x}", {}), "{x}")
    def test_13(self): self.assertEqual(moi.rut_gon("abc", 3), "abc")
    def test_14(self): self.assertTrue(moi.rut_gon("abcdef", 3).endswith("…"))


if __name__ == "__main__": unittest.main()
