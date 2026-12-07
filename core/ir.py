import json
from core.motion_contract import validate

REQUIRED = ("id","duration","fps","font","shots","layers")

def load(path):
    with open(path, encoding="utf-8") as fh:
        ir = json.load(fh)
    missing = [k for k in REQUIRED if k not in ir]
    if missing: raise ValueError(f"IR ناقص: {missing}")
    errs = validate(ir)
    if errs: raise ValueError("فشل عقد الحركة:\n" + "\n".join(errs))
    return ir
