"""Converte a família Archivo em contornos para lib/glyphs.json, usados no texto 3D.

Só é necessário rodar de novo para trocar a fonte ou incluir caracteres.

    pip install fonttools brotli uharfbuzz
    npm pack @fontsource-variable/archivo && tar xzf *.tgz
    python build_glyphs.py package/files/archivo-latin-wdth-normal.woff2 ../lib/glyphs.json

Archivo: SIL Open Font License 1.1, https://github.com/Omnibus-Type/Archivo
"""
import io
import json
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

STYLES = {
    "display": {"wdth": 62, "wght": 800},
    "text": {"wdth": 100, "wght": 450},
    "bold": {"wdth": 100, "wght": 680},
}
CHARS = [chr(c) for c in [*range(0x20, 0x7F), *range(0xC0, 0x100), 0xAA, 0xBA, 0x201C, 0x201D, 0x2019]]


def build(source, axes):
    font = instantiateVariableFont(TTFont(source), axes)
    cmap, glyphs, scale = font.getBestCmap(), font.getGlyphSet(), 1000 / font["head"].unitsPerEm
    chars = [c for c in CHARS if ord(c) in cmap]
    out = {}
    for char in chars:
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs, ntos=lambda n: str(round(n)))
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
        out[char] = [round(glyph.width * scale), pen.getCommands()]

    font.flavor = None
    raw = io.BytesIO()
    font.save(raw)
    shaper = hb.Font(hb.Face(raw.getvalue()))

    def advance(text):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(shaper, buffer, {"kern": True, "liga": False})
        return sum(p.x_advance for p in buffer.glyph_positions) * scale

    kern = {}
    single = {c: advance(c) for c in chars}
    for a in chars:
        for b in chars:
            delta = round(advance(a + b) - single[a] - single[b])
            if abs(delta) >= 4:
                kern[a + b] = delta
    return {"glyphs": out, "kern": kern}


source, target = sys.argv[1:3]
with open(target, "w", encoding="utf-8") as file:
    json.dump({name: build(source, axes) for name, axes in STYLES.items()}, file, ensure_ascii=False, separators=(",", ":"))
