"""HarfBuzz + fontTools: تشكيل عربي صحيح 100% بوحدات الخط."""
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

class CubicPen(BasePen):
    def __init__(self, gs):
        super().__init__(gs); self.contours=[]; self.cur=[]; self.pos=(0,0); self.start=(0,0)
    def _moveTo(self,p): self.cur=[]; self.start=p; self.pos=p
    def _lineTo(self,p):
        x0,y0=self.pos; x1,y1=p
        self.cur.append(((x0+(x1-x0)/3,y0+(y1-y0)/3),(x0+2*(x1-x0)/3,y0+2*(y1-y0)/3),p)); self.pos=p
    def _curveToOne(self,a,b,c): self.cur.append((a,b,c)); self.pos=c
    def _qCurveToOne(self,q,e):
        x0,y0=self.pos
        self._curveToOne((x0+2/3*(q[0]-x0),y0+2/3*(q[1]-y0)),
                         (e[0]+2/3*(q[0]-e[0]),e[1]+2/3*(q[1]-e[1])),e)
    def _closePath(self):
        if self.pos!=self.start: self._lineTo(self.start)
        if self.cur: self.contours.append(self.cur)
        self.cur=[]

_cache = {}
def shape(text, font_path):
    key=(text,font_path)
    if key in _cache: return _cache[key]
    face = hb.Face(hb.Blob.from_file_path(font_path))
    f = hb.Font(face); f.scale=(face.upem, face.upem)
    buf = hb.Buffer(); buf.add_str(text)
    buf.direction="rtl"; buf.script="Arab"; buf.language="ar"
    hb.shape(f, buf, {"liga":True,"calt":True,"kern":True,"mark":True,"mkmk":True})
    tt = TTFont(font_path); gs = tt.getGlyphSet(); order = tt.getGlyphOrder()
    out=[]; x=0
    for info,pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = CubicPen(gs); gs[order[info.codepoint]].draw(pen)
        out.append({"contours":pen.contours,"x":x+pos.x_offset,"y":pos.y_offset,
                    "adv":pos.x_advance,"cluster":info.cluster})
        x += pos.x_advance
    res={"glyphs":out,"width":x,"upem":face.upem}
    _cache[key]=res; return res

def path_d(contours):
    s=[]
    for c in contours:
        if not c: continue
        p0=c[-1][2]; s.append(f"M{p0[0]:.1f},{p0[1]:.1f}")
        for c1,c2,p3 in c:
            s.append(f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}")
        s.append("Z")
    return "".join(s)
