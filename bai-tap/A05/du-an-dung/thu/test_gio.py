import unittest
from ma import gio


class ThuGio(unittest.TestCase):
    def test_ra_moc(self): self.assertEqual(gio.ra_moc(3723.5), "01:02:03,500")
    def test_lam_tron(self): self.assertEqual(gio.ra_moc(59.9996), "00:01:00,000")
    def test_ra_giay(self): self.assertEqual(gio.ra_giay("01:02:03,500"), 3723.5)
