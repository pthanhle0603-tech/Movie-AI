import unittest
import moi


class Thu(unittest.TestCase):
    def test_loc(self): self.assertEqual(moi.loc_canh([{"ten": "a", "nhan": ["x"]}, {"ten": "b", "nhan": []}], "x"), [{"ten": "a", "nhan": ["x"]}])
    def test_dem(self): self.assertEqual(moi.dem_nhan([{"ten": "a", "nhan": ["x", "x", "y"]}, {"ten": "b", "nhan": ["x"]}]), {"x": 2, "y": 1})


if __name__ == "__main__": unittest.main()
