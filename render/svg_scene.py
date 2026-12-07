import math
from core.timeline import spring
from text.shape_arabic import path_d

W,H = 1080,1920

def frame(t, words, dna, duration):
    p = dna["palette"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<defs>',
         f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">',
         f'<stop offset="0" stop-color="{p["bg"]}"/><stop offset="1" stop-color="{p["bg2"]}"/></linearGradient>',
         f'<radialGradient id="glow"><stop offset="0" stop-color="{p["accent"]}" stop-opacity="0.5"/>',
         f'<stop offset="1" stop-color="{p["accent"]}" stop-opacity="0"/></radialGradient>',
         '</defs>',
         f'<rect width="{W}" height="{H}" fill="url(#bg)"/>']

    # تفاعل مع الصوت: نبض عند بداية كل كلمة
    pulse = 0.0
    for w in words:
        dt = t - w["start"]
        if 0 <= dt < 0.35: pulse = max(pulse, 1.0 - dt/0.35)

    for i in range(3):
        ph = t*0.25 + i*2.1
        cx = W*(0.28+0.26*i) + math.sin(ph)*40*(i+1)
        cy = H*(0.22+0.22*i) + math.cos(ph*0.8)*55
        r  = (300+i*130)*(1.0+0.10*pulse)
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#glow)" opacity="{0.30+0.12*i+0.25*pulse:.3f}"/>')

    # كلمات: دخول نابضي لكل حرف + رفع + تلاشٍ
    for w in words:
        s = w["size"]/w["upem"]
        tx = W - 90 - w["width"]*s
        ty = w["y"]
        o.append(f'<g transform="translate({tx:.1f},{ty:.1f}) scale({s:.6f},{-s:.6f})" fill="{p["fg"]}">')
        for j,g in enumerate(w["glyphs"]):
            lt = t - w["start"] - j*dna["stagger"]
            pr = spring(lt, dna["zeta"], dna["omega"])
            if pr <= 0.001: continue
            rise = (1.0-pr)*90.0/s
            op = min(1.0, pr*1.4)
            d = path_d(g["contours"])
            if not d: continue
            o.append(f'<g transform="translate({g["x"]},{g["y"]+rise:.2f})" opacity="{op:.3f}"><path d="{d}"/></g>')
        o.append('</g>')

    # شريط تقدم مربوط بزمن الصوت
    frac = max(0.0, min(1.0, t/max(duration,0.001)))
    o.append(f'<rect x="90" y="{H-150}" width="{(W-180)*frac:.1f}" height="8" rx="4" fill="{p["accent"]}"/>')
    o.append(f'<rect x="90" y="{H-150}" width="{W-180}" height="8" rx="4" fill="{p["fg"]}" opacity="0.12"/>')
    o.append('</svg>')
    return "".join(o)
