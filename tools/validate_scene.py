import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.ir import load
ir = load(sys.argv[1] if len(sys.argv)>1 else "scenes/demo.json")
print("✅ عقد الحركة نجح:", ir["id"], "| طبقات:", len(ir["layers"]))
