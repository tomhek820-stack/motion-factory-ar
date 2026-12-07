"""عقد الحركة: يرفض العناصر الساكنة والحركة الخطية.

القاعدة الدلالية: وجود المفتاح = إعلان طور حركة.
قاموس فارغ {} = طور مُعلن بلا معاملات → تُطبَّق PHASE_DEFAULTS.
None أو مفتاح غائب = لا حركة → مرفوض.
"""

PHASES = ("entrance", "idle", "exit")
MIN_PHASES = 2
MIN_AUDIO_REACTORS = 2

# افتراضات موثقة: تجعل الطور المُعلن حركة حقيقية لا وهماً
PHASE_DEFAULTS = {
    "entrance": {"duration": 0.45, "from_opacity": 0.0, "rise_px": 90},
    "idle":     {"breathe_amp": 0.012, "drift_px": 6},
    "exit":     {"duration": 0.35, "to_opacity": 0.0},
}

def _declared(layer, key):
    return key in layer and layer[key] is not None

def validate(ir):
    errs = []
    layers = ir.get("layers", [])
    if not layers:
        return ["لا توجد طبقات — مرفوض"]
    for L in layers:
        lid = L.get("id", "?")
        for k in PHASES:
            if k in L and L[k] is not None and not isinstance(L[k], dict):
                errs.append(f"{lid}: الطور '{k}' يجب أن يكون كائن JSON")
        anims = [k for k in PHASES if _declared(L, k)]
        if len(anims) < MIN_PHASES:
            errs.append(f"{lid}: عنصر ساكن ({len(anims)}/{MIN_PHASES} أطوار) — مرفوض")
        if not (L.get("reaction") or {}).get("source"):
            errs.append(f"{lid}: لا يتفاعل مع أي عنصر (reaction.source مفقود) — مرفوض")
        for kf in L.get("keyframes", []):
            if kf.get("ease") == "linear":
                errs.append(f"{lid}: easing خطي — غير واقعي")
    n = sum(1 for L in layers if (L.get("reaction") or {}).get("source") == "audio")
    if n < MIN_AUDIO_REACTORS:
        errs.append(f"تفاعل صوتي غير كافٍ ({n}/{MIN_AUDIO_REACTORS})")
    return errs

def resolve(layer):
    """يدمج الافتراضات — يستخدمه المحرك لتنفيذ الحركة فعلياً."""
    out = {}
    for k in PHASES:
        if _declared(layer, k) and isinstance(layer[k], dict):
            out[k] = {**PHASE_DEFAULTS[k], **layer[k]}
    return out
