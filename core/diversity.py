import sqlite3, json, hashlib

W = {"structure":0.35,"layout":0.25,"pacing":0.15,
     "motion":0.12,"palette":0.08,"assets":0.05}

def _h(x): return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()[:16]

def signature(ir, dna):
    dur = max(ir.get("duration",1), 0.1)
    shots = ir.get("shots",[])
    return {"structure":_h([s.get("kind") for s in shots]),
            "layout":_h(ir.get("layout_graph","default")),
            "palette":_h(dna["palette"]),
            "motion":_h([dna["zeta"],dna["omega"],dna["stagger"],dna["beat_div"]]),
            "pacing":_h(round(len(shots)/dur,3)),
            "assets":_h([dna["icon_set"], ir.get("font","")])}

def distance(a,b):
    return sum(w for k,w in W.items() if a.get(k) != b.get(k))

def novel_enough(sig, prev, threshold=0.42):
    return all(distance(sig,p) >= threshold for p in prev)

class Ledger:
    def __init__(self, path="style.sqlite"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS sigs(id INTEGER PRIMARY KEY, data TEXT)")
        self.db.commit()
    def last(self, n=25):
        rows = self.db.execute("SELECT data FROM sigs ORDER BY id DESC LIMIT ?", (n,)).fetchall()
        return [json.loads(r[0]) for r in rows]
    def add(self, sig):
        self.db.execute("INSERT INTO sigs(data) VALUES(?)", (json.dumps(sig),)); self.db.commit()
