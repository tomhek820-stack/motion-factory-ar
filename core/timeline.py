import math

def spring(t, zeta=0.7, omega=12.0):
    """نابض مُخمَّد تحليلياً — حركة ثانوية حقيقية بدل linear."""
    if t <= 0: return 0.0
    if zeta >= 1.0:
        return 1.0 - math.exp(-omega*t)*(1.0 + omega*t)
    z = max(zeta, 0.05)
    wd = omega*math.sqrt(1.0 - z*z)
    return 1.0 - math.exp(-z*omega*t)*(math.cos(wd*t) + (z*omega/wd)*math.sin(wd*t))

def stagger(i, base=0.04): return i*base
def clamp01(x): return 0.0 if x < 0 else (1.0 if x > 1 else x)
def ease_out_cubic(t): t = clamp01(t); return 1-(1-t)**3
