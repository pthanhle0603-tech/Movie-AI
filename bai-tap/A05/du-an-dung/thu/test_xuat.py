import unittest
from ma import bao_cao, chia, ten_tep


class ThuXuat(unittest.TestCase):
    def test_chia_khong_cat_tu(self): self.assertEqual(chia.chia("Con về rồi mà sao nhà tối om thế này", 20), "Con về rồi mà sao\nnhà tối om thế này")
    def test_ten_tep(self): self.assertEqual(ten_tep.ten_tep(3, "Con tôi về", "srt"), "tap-003_con-toi-ve_vi.srt")
    def test_bao_cao(self): self.assertEqual(bao_cao.bao_cao([{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * 40}]), "1 câu, hết ở 00:00:01,000\nChồng nhau: không có\nĐọc không kịp: 1")
