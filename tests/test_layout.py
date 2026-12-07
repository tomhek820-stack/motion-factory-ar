import unittest, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from render.layout import place, assert_no_overlap, px, W, MARGIN

def item(w): return {"text":"x","width":w,"upem":1000,"glyphs":[]}

class T(unittest.TestCase):
    def test_words_do_not_overlap(self):
        ws = place([[item(3000), item(1800), item(2200)]])
        assert_no_overlap(ws)
    def test_same_line_shares_y(self):
        ws = place([[item(1000), item(1000)]])
        self.assertEqual(ws[0]["y"], ws[1]["y"])
    def test_rtl_order(self):
        ws = place([[item(1000), item(1000)]])
        self.assertGreater(ws[0]["tx"], ws[1]["tx"])
    def test_within_margins(self):
        ws = place([[item(9000), item(9000), item(9000)]])
        assert_no_overlap(ws)
        for w in ws:
            self.assertGreaterEqual(w["tx"], MARGIN-1)
            self.assertLessEqual(w["tx"]+px(w), W-MARGIN+1)
    def test_two_lines_different_y(self):
        ws = place([[item(1000)], [item(1000)]])
        self.assertNotEqual(ws[0]["y"], ws[1]["y"])
    def test_overlap_detected(self):
        bad = [{"text":"a","width":1000,"upem":1000,"size":100,"tx":500,"y":100},
               {"text":"b","width":1000,"upem":1000,"size":100,"tx":550,"y":100}]
        with self.assertRaises(AssertionError): assert_no_overlap(bad)

if __name__ == "__main__": unittest.main()
