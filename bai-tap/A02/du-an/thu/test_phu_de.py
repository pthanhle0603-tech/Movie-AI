import unittest
from ma import bao_cao, doc, doi, srt, vtt

CAU = [{"bat_dau": 0.0, "ket_thuc": 2.5, "chu": "Ai đã giết người con gái ấy?"}, {"bat_dau": 3661.25, "ket_thuc": 3662.0, "chu": "Nó là con gái tôi.\nTôi đã chôn nó rồi."}]


class Thu(unittest.TestCase):
    def test_srt_dau_phay(self): self.assertIn("01:01:01,250 --> 01:01:02,000", srt.xuat(CAU))
    def test_vtt_dau_cham(self): self.assertIn("01:01:01.250 --> 01:01:02.000", vtt.xuat(CAU))
    def test_lam_tron_sang_phut_moi(self): self.assertIn("00:01:00,000", srt.xuat([{"bat_dau": 59.9996, "ket_thuc": 61, "chu": "a"}]))
    def test_doc_lai_srt(self): self.assertEqual(doc.doc(srt.xuat(CAU)), CAU)
    def test_doc_lai_vtt(self): self.assertEqual(doc.doc(vtt.xuat(CAU)), CAU)
    def test_doi_toi(self): self.assertEqual(doi.doi(CAU, "00:00:05,000")[0]["ket_thuc"], 7.5)
    def test_doi_lui_khong_qua_0(self): self.assertEqual(doi.doi(CAU, "00:00:01.000", lui=True)[0]["bat_dau"], 0)
    def test_bao_cao(self): self.assertEqual(bao_cao.bao_cao(CAU), "2 câu, hết ở 01:01:02,000. Khó đọc kịp nhất: câu lúc 01:01:01,250.")
    def test_bao_cao_rong(self): self.assertEqual(bao_cao.bao_cao([]), "Không có câu nào.")


if __name__ == "__main__": unittest.main()
