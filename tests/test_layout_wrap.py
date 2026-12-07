"""انحدار: الالتفاف والكلمة المفرطة والطول العمودي."""
import unittest, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from render.layout import place, assert_no_overlap, px, W, H, MARGIN, V_MARGIN

def it(w): return {"text":"x","width":w,"upem":1000,"glyphs":[]}

class T(unittest.TestCase):
    def test_wide_group_wraps(self):
        ws = place([[it(9000), it(9000), it(9000)]])
        self.assertGreater(len({w["y"] for w in ws}), 1)
        assert_no_overlap(ws)
    def test_single_oversized_word_fits(self):
        ws = place([[it(50000)]])
        self.assertLessEqual(px(ws[0]), W-2*MARGIN+1)
        assert_no_overlap(ws)
    def test_many_lines_fit_vertically(self):
        ws = place([[it(9000)] for _ in range(12)])
        assert_no_overlap(ws)
        self.assertGreaterEqual(min(w["y"]-w["size"] for w in ws), 0)
        self.assertLessEqual(max(w["y"] for w in ws), H)
    def test_normal_phrase_stays_one_line(self):
        ws = place([[it(3000), it(1800), it(2200)]])
        self.assertEqual(len({w["y"] for w in ws}), 1)
    def test_empty_input(self):
        self.assertEqual(place([]), [])
        self.assertEqual(place([[]]), [])

if __name__ == "__main__": unittest.main()
