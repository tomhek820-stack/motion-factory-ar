"""اختبارات انحدار لفئة البق: الحقيقة الزائفة مقابل وجود المفتاح."""
import unittest, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.motion_contract import validate, resolve, PHASE_DEFAULTS

def L(**kw):
    base = {"id":"x","entrance":{},"idle":{},"reaction":{"source":"audio"}}
    base.update(kw); return base

class T(unittest.TestCase):
    def test_empty_dict_phases_are_declared(self):
        """الانحدار الأساسي: {} طور مُعلن لا طور غائب."""
        self.assertEqual(validate({"layers":[L(), L(id="y")]}), [])
    def test_missing_phases_rejected(self):
        bad = {"id":"x","reaction":{"source":"audio"}}
        self.assertTrue(any("ساكن" in e for e in validate({"layers":[bad, L(id="y")]})))
    def test_none_phase_not_counted(self):
        bad = L(entrance=None)
        self.assertTrue(any("ساكن" in e for e in validate({"layers":[bad, L(id="y")]})))
    def test_non_dict_phase_rejected(self):
        self.assertTrue(any("كائن JSON" in e for e in validate({"layers":[L(entrance=True), L(id="y")]})))
    def test_empty_reaction_rejected(self):
        self.assertTrue(any("يتفاعل" in e for e in validate({"layers":[L(reaction={}), L(id="y")]})))
    def test_no_layers_rejected(self):
        self.assertTrue(validate({"layers":[]}))
    def test_defaults_resolved(self):
        r = resolve(L())
        self.assertEqual(r["entrance"]["rise_px"], PHASE_DEFAULTS["entrance"]["rise_px"])
    def test_explicit_overrides_default(self):
        r = resolve(L(entrance={"rise_px":200}))
        self.assertEqual(r["entrance"]["rise_px"], 200)
        self.assertIn("duration", r["entrance"])
    def test_demo_scene_passes(self):
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"scenes","demo.json")
        with open(p, encoding="utf-8") as fh:
            self.assertEqual(validate(json.load(fh)), [])

if __name__ == "__main__": unittest.main()
