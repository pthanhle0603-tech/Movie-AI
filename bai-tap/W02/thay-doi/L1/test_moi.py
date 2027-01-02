import unittest
import moi


class Thu(unittest.TestCase):
    def test_1(self): self.assertEqual(moi.lenh_ghep(["a.wav", "b 1.wav"], "c.wav"), "sox 'a.wav' 'b 1.wav' 'c.wav'")
    def test_2(self): self.assertEqual(moi.tong_giay([[0, 2], [3, 4.5]]), 3.5)
    def test_3(self): self.assertEqual(moi.tong_giay([]), 0)
    def test_4(self): self.assertEqual(moi.che_khoa("gọi khoa=abc123 xong"), "gọi khoa=*** xong")
    def test_5(self): self.assertEqual(moi.che_khoa("khoa=a mat_khau=b"), "khoa=*** mat_khau=***")
    def test_6(self): self.assertEqual(moi.cuoi_log(["a", "b", "c"], 2), ["b", "c"])
    def test_7(self): self.assertEqual(moi.cuoi_log(["a"], 5), ["a"])
    def test_8(self): self.assertEqual(moi.the_anh("a.png", "<bìa>"), '<img src="a.png" alt="&lt;bìa&gt;">')
    def test_9(self): self.assertEqual(moi.phut_doc(250, 200), 2)
    def test_10(self): self.assertEqual(moi.phut_doc(0, 200), 0)
    def test_11(self): self.assertTrue(moi.duoc_tai("https://kho.vn/a.wav", "kho.vn"))
    def test_12(self): self.assertTrue(moi.duoc_tai("https://tai.kho.vn/a.wav", "kho.vn"))
    def test_13(self): self.assertFalse(moi.duoc_tai("http://kho.vn/a.wav", "kho.vn"))
    def test_14(self): self.assertFalse(moi.duoc_tai("https://la.com/a.wav", "kho.vn"))
    def test_15(self): self.assertEqual(moi.ten_tu_url("https://kho.vn/x/mua.wav?v=2"), "mua.wav")
    def test_16(self): self.assertTrue(moi.duoc_lam("chu", "xoa"))
    def test_17(self): self.assertFalse(moi.duoc_lam("khach", "xoa"))
    def test_18(self): self.assertTrue(moi.duoc_lam("dung", "sua"))
    def test_19(self): self.assertEqual(moi.so_trang(25, 10), 3)
    def test_20(self): self.assertEqual(moi.so_trang(0, 10), 1)


if __name__ == "__main__": unittest.main()
