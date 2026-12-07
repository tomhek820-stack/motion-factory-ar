import unittest, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.timeline import spring
from core.style_dna import style_dna, contrast
from core.motion_contract import validate
from core.diversity import signature, distance

class T(unittest.TestCase):
    def test_spring_bounds(self):
        self.assertEqual(spring(0), 0.0)
        self.assertAlmostEqual(spring(5.0), 1.0, places=3)
    def test_spring_overshoot(self):
        self.assertGreater(max(spring(t/100, 0.4, 18) for t in range(1,100)), 1.0)
    def test_dna_deterministic(self):
        self.assertEqual(style_dna("abc"), style_dna("abc"))
    def test_dna_varies(self):
        self.assertNotEqual(style_dna("a")["palette"], style_dna("b")["palette"])
    def test_contrast(self):
        d = style_dna("x")["palette"]
        self.assertGreaterEqual(contrast(d["fg"], d["bg"]), 7.0)
    def test_reject_static(self):
        self.assertTrue(validate({"layers":[{"id":"bad","entrance":{}}]}))
    def test_accept_valid(self):
        good = {"layers":[
            {"id":"a","entrance":{},"idle":{},"reaction":{"source":"audio"}},
            {"id":"b","entrance":{},"exit":{},"reaction":{"source":"audio"}}]}
        self.assertEqual(validate(good), [])
    def test_reject_linear(self):
        bad = {"layers":[{"id":"a","entrance":{},"idle":{},
                          "reaction":{"source":"audio"},"keyframes":[{"ease":"linear"}]},
                         {"id":"b","entrance":{},"idle":{},"reaction":{"source":"audio"}}]}
        self.assertTrue(validate(bad))
    def test_diversity_distance(self):
        d = style_dna("s"); ir = {"duration":10,"shots":[{"kind":"hook"}],"font":"f"}
        s1 = signature(ir,d); s2 = signature(ir, style_dna("s2"))
        self.assertGreater(distance(s1,s2), 0)

if __name__ == "__main__": unittest.main()
