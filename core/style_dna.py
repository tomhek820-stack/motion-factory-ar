import random, hashlib, colorsys

FAMILIES = {
    "editorial": {"zeta":0.88,"omega":11,"stagger":0.045},
    "energetic": {"zeta":0.45,"omega":18,"stagger":0.022},
    "cinematic": {"zeta":0.95,"omega":7, "stagger":0.080},
    "technical": {"zeta":0.70,"omega":14,"stagger":0.030},
}

def _hsl(h,s,l):
    r,g,b = colorsys.hls_to_rgb((h%360)/360.0, l, s)
    return "#%02x%02x%02x" % (round(r*255), round(g*255), round(b*255))

def _lin(c):
    c = c/255.0
    return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4

def luminance(hx):
    r,g,b = (int(hx[i:i+2],16) for i in (1,3,5))
    return 0.2126*_lin(r)+0.7152*_lin(g)+0.0722*_lin(b)

def contrast(a,b):
    la,lb = luminance(a), luminance(b)
    hi,lo = max(la,lb), min(la,lb)
    return (hi+0.05)/(lo+0.05)

def style_dna(seed):
    h = int(hashlib.sha256(str(seed).encode()).hexdigest()[:12], 16)
    rng = random.Random(h)
    fam = rng.choice(list(FAMILIES))
    hue = rng.uniform(0,360)
    acc = (hue + rng.choice([150,180,210])) % 360
    bg  = _hsl(hue, 0.30, rng.uniform(0.05,0.10))
    bg2 = _hsl(hue+18, 0.34, rng.uniform(0.11,0.17))
    fg  = _hsl(hue, 0.06, rng.uniform(0.94,0.98))
    accent = _hsl(acc, 0.75, 0.60)
    d = {"family":fam, **FAMILIES[fam],
         "palette":{"bg":bg,"bg2":bg2,"fg":fg,"accent":accent},
         "grain":rng.uniform(0.015,0.035),
         "camera_drift":rng.uniform(0.004,0.014),
         "beat_div":rng.choice([2,4]),
         "icon_set":rng.choice(["tabler","lucide","phosphor"]),
         "seed_int":h}
    assert contrast(fg,bg) >= 7.0, f"تباين غير كافٍ: {contrast(fg,bg):.2f}"
    return d
