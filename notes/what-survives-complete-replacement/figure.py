"""Draw the observation scheme for page one. Run in the PDF build directory."""
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def draw(font_folder):
    for style in ("Regular", "Bold"):
        pdfmetrics.registerFont(TTFont(style, str(font_folder / ("NotoSans-" + style + ".ttf"))))
    pdf = Canvas("observation.pdf", pagesize=(468, 109), invariant=True, pageCompression=1,
                 initialFontName="Regular")
    pdf.setAuthor("John Cullen")
    pdf.setTitle("Two observations of one growing relation")
    ink, teal, slate = map(HexColor, ("#142D36", "#086455", "#465D65"))
    grey, tint = map(HexColor, ("#D1DCDB", "#ECF5F1"))

    def label(x, y, txt, size=9, face="Regular", color=ink):
        pdf.setFillColor(color)
        pdf.setFont(face, size)
        pdf.drawString(x, y, txt)

    # Shapes illustrate what each reader receives, not the geometry of the process.
    for x, w, fill in ((0, 140, tint), (145, 140, HexColor("#F2F4F5")), (290, 178, tint)):
        pdf.setFillColor(fill)
        pdf.roundRect(x, 0, w, 109, 4, stroke=0, fill=1)
    label(11, 91, "01    AT BIRTH n", 8.4, "Bold", teal)
    label(156, 91, "02    UNOBSERVED", 8.4, "Bold", slate)
    label(301, 91, "03    AFTER BIRTH m", 8.4, "Bold", teal)
    # The visible earlier data are the allowed assignments up to relabelling.
    for row, bits in enumerate(("01001101", "11001000", "01101010")):
        for j, bit in enumerate(bits):
            pdf.setFillColor(teal if bit == "1" else HexColor("#FFFFFF"))
            pdf.setStrokeColor(teal)
            pdf.setLineWidth(0.7)
            pdf.circle(15 + 12*j, 74 - 12*row, 3.3, stroke=1, fill=1)
        label(110, 47.5 + 12*row, "...", 10, "Bold", teal)
    label(11, 24, "Allowed words up to")
    label(11, 11, "renaming")
    # Each old name can be spent once. No identities bridge the two readings.
    for j in range(8):
        x = 160 + 14*j
        pdf.setStrokeColor(grey)
        pdf.setLineWidth(1)
        pdf.circle(x, 62, 4)
        pdf.setStrokeColor(slate)
        pdf.line(x-3.3, 58.7, x+3.3, 65.3)
    label(156, 24, "Every earlier name")
    label(156, 11, "can be spent here")
    for row, (a, b) in enumerate((("?", "?"), ("2", "5"))):
        y = 72 - row*21
        for j, v in enumerate((a, b)):
            x = 307 + 18*j
            pdf.setFillColor(ink if row else slate)
            pdf.circle(x, y, 6.5, fill=1, stroke=0)
            label(x-2.2, y-2.9, v, 8, "Bold", HexColor("#FFFFFF"))
        pdf.setStrokeColor(slate)
        pdf.setLineWidth(0.8)
        pdf.line(337, y, 351, y)
        pdf.line(347, y+3, 351, y)
        pdf.line(347, y-3, 351, y)
        for k in range(6):
            x = 365 + 17*k
            use = row == 0 and k in (1, 4)
            pdf.setFillColor(ink if use else HexColor("#FFFFFF"))
            pdf.setStrokeColor(teal if not use else ink)
            pdf.circle(x, y, 6.5, fill=1, stroke=1)
            value = str(1 + k + row*6)
            label(x - len(value)*2.12, y-2.9, value, 7.4, "Bold",
                  HexColor("#FFFFFF") if use else teal)
    label(301, 24, "New names can be recognized")
    label(301, 11, "when a later birth uses them")
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    draw(Path(sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/noto"))
