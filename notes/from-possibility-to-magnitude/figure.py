"""Draw the four trials on the cover. Run in the LaTeX build directory."""
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


def draw(font_dir):
    for font in ("Regular", "Bold"):
        pdfmetrics.registerFont(TTFont(font, str(font_dir / f"NotoSans-{font}.ttf")))
    page = canvas.Canvas("four-trials.pdf", pagesize=(468, 166), invariant=1,
                         initialFontName="Regular")
    page.setTitle("Two successful exchanges and their joint failure")
    page.setAuthor("John Cullen")
    ink, teal, clay, muted = "#142D36", "#086455", "#99441F", "#465D65"

    def text(x, y, label, size=10, color=ink, bold=False, center=False):
        page.setFont("Bold" if bold else "Regular", size)
        page.setFillColor(HexColor(color))
        (page.drawCentredString if center else page.drawString)(x, y, label)

    def box(x, y, width, height, color):
        page.setFillColor(HexColor(color))
        page.roundRect(x, y, width, height, 3, stroke=0, fill=1)

    text(7, 149, "TRIAL", 8, muted, True)
    text(153, 149, "FIRST SIX", 8, muted, True, True)
    text(298, 149, "SECOND SIX", 8, muted, True, True)
    text(386, 149, "RESULT", 8, muted, True)
    for group in (0, 1):
        for index, label in enumerate(("p", "q")):
            text(98 + group * 145 + index * 22, 136, label, 9,
                 (teal, clay)[index], True, True)
    for row, (label, bits) in enumerate([
            ("Starting word", "110000001110"),
            ("Change p", "010000101110"),
            ("Change q", "100000011110"),
            ("Both", "000000111110")]):
        y = 114 - 31 * row
        if row == 3:
            box(0, y - 12, 468, 28, "#E3F3EE")
        text(7, y - 3, label, 10, teal if row == 3 else ink, row == 3)
        for i, bit in enumerate(bits):
            group, pos = divmod(i, 6)
            x = 98 + group * 145 + pos * 22
            active = pos < 2 and row & (1 << pos)
            fill = ((teal, clay)[pos] if active else
                    "#EDF1F2" if row < 3 else "#FFFFFF")
            box(x - 9, y - 9, 18, 21, fill)
            text(x, y - 3, bit, 11, "#FFFFFF" if active else ink, True, True)
        text(386, y - 3, "Allowed" if row == 3 else "Missing", 10,
             teal if row == 3 else muted, row == 3)
    page.showPage()
    page.save()


if __name__ == "__main__":
    draw(Path(sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/noto"))
