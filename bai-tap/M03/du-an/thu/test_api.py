"""Bài thử cho mọi hàm công khai trong ma/."""
import unittest

from ma import srt, vtt
from ma.bao_cao import bao_cao
from ma.chia import chia
from ma.gio import ra_giay, ra_moc
from ma.soat import TOC_DO, chong_nhau, doc_khong_kip
from ma.ten_tep import ten_tep


def c(bat_dau, ket_thuc, chu="a"):
    return {"bat_dau": bat_dau, "ket_thuc": ket_thuc, "chu": chu}


class ThuGio(unittest.TestCase):
    def test_ra_moc(self):
        for giay, moc in (
            (0, "00:00:00,000"),
            (3723.5, "01:02:03,500"),
            (59.999, "00:00:59,999"),
            (60, "00:01:00,000"),
            (3599.999, "00:59:59,999"),
            (3600, "01:00:00,000"),
            (360000, "100:00:00,000"),
            (0.0004, "00:00:00,000"),
            (0.0006, "00:00:00,001"),
            (59.9996, "00:01:00,000"),
        ):
            with self.subTest(giay=giay):
                self.assertEqual(ra_moc(giay), moc)

    def test_ra_moc_dau_cham(self):
        self.assertEqual(ra_moc(1.25, "."), "00:00:01.250")

    def test_ra_giay(self):
        for moc, giay in (
            ("00:00:00,000", 0.0),
            ("01:02:03,500", 3723.5),
            ("01:02:03.500", 3723.5),
            ("  00:00:01,250\n", 1.25),
            ("100:00:00,000", 360000.0),
            ("00:01:01,001", 61.001),
            ("00:01:02,003", 62.003),
            ("01:00:01,001", 3601.001),
            ("00:02:08,007", 128.007),
        ):
            with self.subTest(moc=moc):
                self.assertEqual(ra_giay(moc), giay)


class ThuChia(unittest.TestCase):
    def test_rong(self):
        self.assertEqual(chia(""), "")
        self.assertEqual(chia("   "), "")

    def test_bien_mac_dinh(self):
        vua = "a" * 20 + " " + "b" * 21
        self.assertEqual(chia(vua), vua)
        self.assertEqual(chia("a" * 20 + " " + "b" * 22), "a" * 20 + "\n" + "b" * 22)

    def test_dai_tuy_chon(self):
        self.assertEqual(chia("ab cd", 5), "ab cd")
        self.assertEqual(chia("ab cd", 4), "ab\ncd")

    def test_nhieu_dong(self):
        self.assertEqual(chia("aa bb cc dd ee", 5), "aa bb\ncc dd\nee")

    def test_tu_qua_dai(self):
        self.assertEqual(chia("abcdefgh", 3), "abcdefgh")
        self.assertEqual(chia("a bcdefgh i", 3), "a\nbcdefgh\ni")

    def test_khoang_trang(self):
        self.assertEqual(chia("  a   b\n c\t"), "a b c")
        self.assertEqual(chia("Ngoài trời\n-5 độ."), "Ngoài trời -5 độ.")
        self.assertEqual(chia("Hà Nội\n- Sài Gòn"), "Hà Nội - Sài Gòn")
        self.assertEqual(chia("<i>- Đi đâu?</i>\n{\\an8}- Về nhà."), "<i>- Đi đâu?</i>\n{\\an8}- Về nhà.")

    def test_loi_thoai_moi_nguoi_mot_dong(self):
        self.assertEqual(chia("- Đi đâu?\n- Về nhà."), "- Đi đâu?\n- Về nhà.")
        self.assertEqual(chia("- aa bb cc\n\n  - dd", 7), "- aa bb\ncc\n- dd")


class ThuSoat(unittest.TestCase):
    def test_toc_do(self):
        self.assertEqual(TOC_DO, 17)

    def test_chong_nhau(self):
        self.assertEqual(chong_nhau([]), [])
        self.assertEqual(chong_nhau([c(0, 1)]), [])
        self.assertEqual(chong_nhau([c(0, 1), c(1, 2)]), [])
        self.assertEqual(chong_nhau([c(0, 1), c(0.999, 2)]), [2])
        self.assertEqual(chong_nhau([c(0, 2), c(1, 3), c(2, 4)]), [2, 3])

    def test_chong_nhau_voi_moi_cau_truoc(self):
        self.assertEqual(chong_nhau([c(0, 10), c(1, 2), c(3, 4)]), [2, 3])
        self.assertEqual(chong_nhau([c(0, 3), c(1, 2), c(3, 4)]), [2])
        self.assertEqual(chong_nhau([c(100, 101), c(0, 1), c(2, 3)]), [])

    def test_doc_khong_kip_bien(self):
        self.assertEqual(doc_khong_kip([]), [])
        self.assertEqual(doc_khong_kip([c(0, 1, "a" * 17)]), [])
        self.assertEqual(doc_khong_kip([c(0, 1, "a" * 18)]), [1])
        self.assertEqual(doc_khong_kip([c(5, 7, "a" * 34)]), [])
        self.assertEqual(doc_khong_kip([c(0, 1, "a" * 9 + "\n" + "a" * 8)]), [])
        self.assertEqual(doc_khong_kip([c(0, 1, "a" * 9 + "\n" + "a" * 9)]), [1])
        self.assertEqual(doc_khong_kip([c(5, 7, "a" * 35)]), [1])

    def test_doc_khong_kip_so_thu_tu(self):
        cau = [c(0, 1, "a" * 30), c(1, 2, "a"), c(2, 3, "a" * 30)]
        self.assertEqual(doc_khong_kip(cau), [1, 3])

    def test_thoi_luong_khong_duong(self):
        self.assertEqual(doc_khong_kip([c(1, 1, "a")]), [1])
        self.assertEqual(doc_khong_kip([c(2, 1, "a")]), [1])
        self.assertEqual(doc_khong_kip([c(1, 1, "")]), [])


class ThuBaoCao(unittest.TestCase):
    def test_rong(self):
        self.assertEqual(bao_cao([]), "Không có câu nào.")

    def test_khong_loi(self):
        self.assertEqual(
            bao_cao([c(0, 1.5)]),
            "1 câu, hết ở 00:00:01,500\nChồng nhau: không có\nĐọc không kịp: không có",
        )

    def test_co_loi(self):
        cau = [c(0, 10), c(1, 2, "a" * 40), c(1.5, 3, "a" * 40)]
        self.assertEqual(
            bao_cao(cau),
            "3 câu, hết ở 00:00:10,000\nChồng nhau: 2, 3\nĐọc không kịp: 2, 3",
        )


class ThuSrt(unittest.TestCase):
    CAU = [c(1, 2.5, "Chào\nbạn"), c(3723.5, 3725, "Đi thôi")]
    TEP = (
        "1\n00:00:01,000 --> 00:00:02,500\nChào\nbạn\n"
        "\n2\n01:02:03,500 --> 01:02:05,000\nĐi thôi\n"
    )

    def test_xuat(self):
        self.assertEqual(srt.xuat([]), "")
        self.assertEqual(srt.xuat(self.CAU), self.TEP)

    def test_doc(self):
        self.assertEqual(srt.doc(self.TEP), self.CAU)

    def test_doc_tep_windows(self):
        self.assertEqual(srt.doc(self.TEP.replace("\n", "\r\n")), self.CAU)
        self.assertEqual(srt.doc("\ufeff" + self.TEP), self.CAU)

    def test_doc_thua_dong_trong_dau_cuoi(self):
        self.assertEqual(srt.doc("\n\n" + self.TEP + "\n\n"), self.CAU)

    def test_doc_cau_khong_chu(self):
        self.assertEqual(srt.doc("1\n00:00:01,000 --> 00:00:02,000\n"), [c(1, 2, "")])


class ThuVtt(unittest.TestCase):
    def test_rong(self):
        self.assertEqual(vtt.xuat([]), "WEBVTT\n\n")

    def test_xuat(self):
        self.assertEqual(
            vtt.xuat([c(1, 2.5, "Chào\nbạn"), c(3, 4, "Đi")]),
            "WEBVTT\n\n00:00:01.000 --> 00:00:02.500\nChào\nbạn\n"
            "\n00:00:03.000 --> 00:00:04.000\nĐi\n",
        )


class ThuTenTep(unittest.TestCase):
    def test_mac_dinh_va_so_tap(self):
        self.assertEqual(ten_tep(3, "Con Tôi Về", "srt"), "tap-003_con-toi-ve_vi.srt")
        self.assertEqual(ten_tep(12, "a", "vtt", "en"), "tap-012_a_en.vtt")
        self.assertEqual(ten_tep(120, "a", "srt", "ja"), "tap-120_a_ja.srt")

    def test_bo_dau_tung_chu(self):
        for co_dau, goc in (
            ("àáảãạăằắẳẵặâầấẩẫậ", "a"),
            ("èéẻẽẹêềếểễệ", "e"),
            ("ìíỉĩị", "i"),
            ("òóỏõọôồốổỗộơờớởỡợ", "o"),
            ("ùúủũụưừứửữự", "u"),
            ("ỳýỷỹỵ", "y"),
            ("đ", "d"),
        ):
            for chu in co_dau + co_dau.upper():
                with self.subTest(chu=chu):
                    self.assertEqual(ten_tep(1, chu, "srt"), f"tap-001_{goc}_vi.srt")

    def test_ky_tu_khac_thanh_gach(self):
        self.assertEqual(ten_tep(1, "  ...Phim_2:  Tập 09!? ", "srt"), "tap-001_phim-2-tap-09_vi.srt")

    def test_dung_40(self):
        ten = "a" * 19 + " " + "b" * 20
        self.assertEqual(ten_tep(1, ten, "srt"), "tap-001_" + "a" * 19 + "-" + "b" * 20 + "_vi.srt")

    def test_41_bo_tu_cuoi(self):
        ten = "a" * 20 + " " + "b" * 20
        self.assertEqual(ten_tep(1, ten, "srt"), "tap-001_" + "a" * 20 + "_vi.srt")

    def test_bo_nhieu_tu(self):
        ten = "a" * 38 + " bb cc dd"
        self.assertEqual(ten_tep(1, ten, "srt"), "tap-001_" + "a" * 38 + "_vi.srt")

    def test_mot_tu_qua_dai(self):
        self.assertEqual(ten_tep(1, "a" * 41, "srt"), "tap-001_" + "a" * 40 + "_vi.srt")


if __name__ == "__main__":
    unittest.main()
