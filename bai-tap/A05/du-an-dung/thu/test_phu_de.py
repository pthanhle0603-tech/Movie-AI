import unittest
from ma import soat, srt, vtt
MAU = "1\n00:00:01,000 --> 00:00:02,500\nXin chào\n\n2\n00:00:02,500 --> 00:00:04,000\nHai dòng\nchữ\n"


class ThuPhuDe(unittest.TestCase):
    def test_doc_nhieu_dong(self): self.assertEqual(srt.doc(MAU)[1]["chu"], "Hai dòng\nchữ")
    def test_tep_windows(self): self.assertEqual(srt.doc(MAU.replace("\n", "\r\n")), srt.doc(MAU))
    def test_doc_roi_xuat(self): self.assertEqual(srt.xuat(srt.doc(MAU)), MAU)
    def test_vtt(self): self.assertIn("00:00:01.000 --> 00:00:02.500", vtt.xuat(srt.doc(MAU)))
    def test_noi_lien(self): self.assertEqual(soat.chong_nhau(srt.doc(MAU)), [])
    def test_chong(self): self.assertEqual(soat.chong_nhau([{"bat_dau": 0, "ket_thuc": 2}, {"bat_dau": 1, "ket_thuc": 3}]), [2])
    def test_dem_tu_mot(self): self.assertEqual(soat.doc_khong_kip([{"bat_dau": 0, "ket_thuc": 1, "chu": "a" * 40}]), [1])
