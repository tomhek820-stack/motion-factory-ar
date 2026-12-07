"""تخطيط أسطر عربي RTL: تراكم أفقي + التفاف إجباري + ضمان الهوامش."""
W, H = 1080, 1920
MARGIN, GAP = 90, 28
V_MARGIN = 180
LINE_FACTOR = 1.7

def px(i): return i["width"]*i["size"]/i["upem"]

def line_width(items):
    return sum(px(i) for i in items) + GAP*max(len(items)-1, 0)

def wrap(group, max_w, size):
    """يقسّم المجموعة إلى أسطر لا يتجاوز أي منها العرض المتاح."""
    for i in group: i["size"] = size
    lines, cur = [], []
    for it in group:
        if cur and line_width(cur+[it]) > max_w:
            lines.append(cur); cur = [it]
        else:
            cur.append(it)
    if cur: lines.append(cur)
    return lines

def place(lines, max_w=W-2*MARGIN, start=110, min_size=40, v_margin=V_MARGIN):
    groups = [g for g in lines if g]
    if not groups: return []
    size = start
    while True:
        laid = []
        for g in groups:
            for it in g: it["size"] = size
            laid.append(list(g)) if line_width(g) <= max_w else laid.extend(wrap(g, max_w, size))
        # كلمة واحدة أعرض من السطر كله → تصغير تناسبي مضمون رياضياً
        for ln in laid:
            for it in ln:
                w = px(it)
                if w > max_w: it["size"] *= max_w / w
        heights = [max(i["size"] for i in ln)*LINE_FACTOR for ln in laid]
        if sum(heights) <= H-2*v_margin or size <= min_size: break
        size = max(min_size, size-8)
    # ضمان عمودي نهائي حتى عند الأرضية
    avail = H-2*v_margin; total = sum(heights)
    if total > avail:
        k = avail/total
        for ln in laid:
            for it in ln: it["size"] *= k
        heights = [h*k for h in heights]
    y = (H-sum(heights))/2 + max(i["size"] for i in laid[0])*0.9
    out = []
    for ln, h in zip(laid, heights):
        x_right = W - MARGIN
        for it in ln:
            w = px(it)
            it["tx"] = x_right - w
            it["y"] = int(y)
            out.append(it)
            x_right -= w + GAP
        y += h
    return out

def assert_no_overlap(words):
    by_y = {}
    for w in words: by_y.setdefault(w["y"], []).append(w)
    for y, ln in by_y.items():
        ln = sorted(ln, key=lambda w: w["tx"])
        for a, b in zip(ln, ln[1:]):
            if a["tx"] + px(a) > b["tx"] + 0.5:
                raise AssertionError(f"تراكب كلمات عند y={y}")
        for w in ln:
            if w["tx"] < MARGIN-1 or w["tx"]+px(w) > W-MARGIN+1:
                raise AssertionError(f"كلمة خارج الهوامش عند y={y}")
