"""Regenerate the Rhystic Math brand assets (SVG).

Usage: python scripts/generate_brand.py FONT_DIR

FONT_DIR must contain the variable fonts Inter.ttf and JBMono.ttf (both SIL OFL,
from github.com/google/fonts). Text is converted to vector outlines, so the SVGs
render identically without the fonts installed. Requires fonttools.
"""

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

INK, ACCENT, PAPER, SLATE, RULE = "#0B1019", "#54D6BE", "#F4F6F8", "#8B97A8", "#2A3547"
OUT = Path(__file__).resolve().parent.parent / "assets" / "brand"


class Face:
    def __init__(self, path, **axes):
        font = instancer.instantiateVariableFont(TTFont(path), axes)
        self.glyphs, self.cmap = font.getGlyphSet(), font.getBestCmap()
        self.upm = font["head"].unitsPerEm

    def text(self, s, x, y, size, fill, tracking=0.0):
        """Outline `s` with its baseline at (x, y). Returns (svg, width)."""
        scale, pen_x, parts = size / self.upm, 0.0, []
        for ch in s:
            glyph = self.glyphs[self.cmap[ord(ch)]]
            pen = SVGPathPen(self.glyphs)
            glyph.draw(pen)
            d = pen.getCommands()
            if d:
                parts.append(f'<path transform="translate({x + pen_x:.2f} {y}) scale({scale:.5f} {-scale:.5f})" d="{d}"/>')
            pen_x += glyph.width * scale + tracking * size
        return f'<g fill="{fill}">{"".join(parts)}</g>', pen_x - tracking * size


def mark(cx, cy, radius, line=RULE, node=SLATE):
    """A 3x3 recombining lattice, drawn as a diamond, with one realised path."""
    step = radius / 3

    def pt(up, down):
        return cx + (up + down - 3) * step, cy + (down - up) * step

    w = radius / 40
    out = []
    for i in range(4):
        for a, b in ((pt(i, 0), pt(i, 3)), (pt(0, i), pt(3, i))):
            out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="{line}" stroke-width="{w:.2f}" fill="none"/>')
    path = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (3, 2), (3, 3)]
    pts = [pt(*p) for p in path]
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{ACCENT}" stroke-width="{w * 2.6:.2f}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    on_path = set(path)
    for u in range(4):
        for v in range(4):
            x, y = pt(u, v)
            hit = (u, v) in on_path
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{w * (2.6 if hit else 1.7):.2f}" fill="{ACCENT if hit else node}"/>')
    return "".join(out)


def svg(name, w, h, body, title):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f"<title>{title}</title>{body}</svg>\n",
        encoding="utf-8",
        newline="\n",
    )


def grid(w, h, gap=40):
    lines = "".join(f"M{x} 0V{h}" for x in range(gap, w, gap)) + "".join(f"M0 {y}H{w}" for y in range(gap, h, gap))
    return f'<path d="{lines}" stroke="#141C29" stroke-width="1" fill="none"/>'


def main(font_dir):
    fonts = Path(font_dir)
    bold = Face(fonts / "Inter.ttf", wght=600, opsz=32)
    mono = Face(fonts / "JBMono.ttf", wght=400)
    title = "Rhystic Math"
    tag = "Mathematics. Markets. Intelligence."

    svg("mark.svg", 256, 256, f'<rect width="256" height="256" rx="48" fill="{INK}"/>' + mark(128, 128, 96), title)

    for theme, fg, line, node in (("dark", PAPER, RULE, SLATE), ("light", INK, "#C5CDD8", "#5B677A")):
        text, width = bold.text(title, 150, 82, 64, fg, -0.02)
        svg(f"logo-{theme}.svg", int(150 + width + 12), 128, mark(64, 64, 52, line, node) + text, title)

    def lockup(w, h, size, mx, my, radius, tx, ty):
        name, _ = bold.text(title, tx, ty, size, PAPER, -0.025)
        tagline, _ = mono.text(tag, tx + 4, ty + size * 0.62, size * 0.27, ACCENT)
        return f'<rect width="{w}" height="{h}" fill="{INK}"/>' + grid(w, h) + mark(mx, my, radius) + name + tagline

    svg("banner.svg", 1280, 320, lockup(1280, 320, 96, 210, 160, 120, 400, 166), f"{title}: {tag}")
    foot, _ = mono.text("Open-source quantitative finance research library", 104, 556, 24, SLATE)
    svg("social-preview.svg", 1280, 640, lockup(1280, 640, 96, 210, 290, 120, 400, 296) + foot, f"{title}: {tag}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
