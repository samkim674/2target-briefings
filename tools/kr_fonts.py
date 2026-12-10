#!/usr/bin/env python3
"""Make TrueType Korean fonts for LibreOffice so the KR PDF opens correctly on every phone.
Run once before converting the KR deck:  python3 tools/kr_fonts.py
Converts Noto Sans/Serif CJK KR (CFF) to TrueType "KR Sans TT"/"KR Serif TT" in ~/.fonts and maps
Malgun Gothic / 맑은 고딕 -> KR Sans TT, Batang -> KR Serif TT via fontconfig. Check with pdffonts:
the KR PDF should list only TrueType fonts (no "Type 1")."""
import os, subprocess, sys
from fontTools.ttLib import TTFont, TTCollection, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools import subset
from concurrent.futures import ProcessPoolExecutor
N = "/usr/share/fonts/opentype/noto"
HOME = os.path.expanduser("~")
OUT = os.path.join(HOME, ".fonts")
UNI = (list(range(0x20,0x250))+list(range(0x1100,0x1200))+list(range(0x2000,0x2800))+list(range(0x3000,0x3040))
       +list(range(0x3130,0x3190))+list(range(0x4E00,0xA000))+list(range(0xAC00,0xD7A4))+list(range(0xF900,0xFB00))+list(range(0xFF00,0xFFF0)))
def conv(job):
    src, out, family, style = job
    f = next(x for x in TTCollection(src).fonts if 'KR' in x['name'].getDebugName(1))
    tmp = out + ".src.otf"; f.save(tmp); f = TTFont(tmp)
    o = subset.Options(); o.layout_features=['*']; o.name_IDs=['*']; o.notdef_outline=True
    s = subset.Subsetter(o); s.populate(unicodes=UNI); s.subset(f)
    go = f.getGlyphOrder(); gs = f.getGlyphSet(); glyf = {}
    for g in go:
        p = TTGlyphPen(gs); gs[g].draw(Cu2QuPen(p, 1.0, reverse_direction=True)); glyf[g] = p.glyph()
    f['loca'] = newTable('loca'); t = newTable('glyf'); t.glyphOrder = go; t.glyphs = glyf; f['glyf'] = t
    del f['CFF ']
    if 'VORG' in f: del f['VORG']
    m = newTable('maxp'); f['maxp'] = m; m.tableVersion = 0x00010000; m.numGlyphs = len(go)
    for a in ['maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements','maxPoints','maxContours','maxCompositePoints','maxCompositeContours','maxComponentDepth']: setattr(m, a, 0)
    m.maxZones = 2; f['head'].glyphDataFormat = 0; f['post'].formatType = 3.0
    nm = f['name']
    for i in (1,2,4,6,16,17): nm.removeNames(nameID=i)
    for pid, eid, lid in ((3,1,0x409),(1,0,0)):
        nm.setName(family,1,pid,eid,lid); nm.setName(style,2,pid,eid,lid)
    nm.setName(family+' '+style,4,3,1,0x409); nm.setName((family+'-'+style).replace(' ',''),6,3,1,0x409)
    f.sfntVersion = '\x00\x01\x00\x00'; f.save(out); os.remove(tmp); return out
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = [(f"{N}/NotoSansCJK-Regular.ttc", f"{OUT}/KRSansTT-Regular.ttf", "KR Sans TT", "Regular"),
            (f"{N}/NotoSansCJK-Bold.ttc", f"{OUT}/KRSansTT-Bold.ttf", "KR Sans TT", "Bold"),
            (f"{N}/NotoSerifCJK-Regular.ttc", f"{OUT}/KRSerifTT-Regular.ttf", "KR Serif TT", "Regular"),
            (f"{N}/NotoSerifCJK-Bold.ttc", f"{OUT}/KRSerifTT-Bold.ttf", "KR Serif TT", "Bold")]
    with ProcessPoolExecutor(4) as ex: print(*ex.map(conv, jobs), sep="\n")
    os.makedirs(os.path.join(HOME, ".config/fontconfig"), exist_ok=True)
    rule = lambda a, b: f'<match target="pattern"><test name="family"><string>{a}</string></test><edit name="family" mode="assign" binding="strong"><string>{b}</string></edit></match>'
    open(os.path.join(HOME, ".config/fontconfig/fonts.conf"), "w").write(
        f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{OUT}</dir>'
        + rule("Malgun Gothic","KR Sans TT") + rule("맑은 고딕","KR Sans TT") + rule("Batang","KR Serif TT") + '</fontconfig>')
    subprocess.run(["fc-cache", "-f"], check=False)
    print(subprocess.run(["fc-match", "Malgun Gothic"], capture_output=True, text=True).stdout.strip())
