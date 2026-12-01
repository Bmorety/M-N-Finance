"""Build the branded Open Graph / social sharing image from existing site artwork."""
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from PIL import Image, ImageOps
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
W, H = 1200, 630
BLUE, NAVY = "#0049d1", "#0d1b2a"
OUT = ROOT / "assets/social-preview.jpg"
FONT_PATH = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
HEADLINE_FONT = "Helvetica-Bold"
if FONT_PATH.exists():
    pdfmetrics.registerFont(TTFont("PreviewBold", str(FONT_PATH)))
    HEADLINE_FONT = "PreviewBold"


def wordmark(c, x, y, width):
    """Render the site's original outlined SVG wordmark."""
    root = ET.parse(ROOT / "assets/wordmark.svg").getroot()
    _, min_y, vb_width, _ = map(float, root.attrib["viewBox"].split())
    scale = width / vb_width
    c.saveState()
    c.translate(x, H - y + min_y * scale)
    c.scale(scale, -scale)
    for element in root.findall("{http://www.w3.org/2000/svg}path"):
        tokens = re.findall(r"[MLHVQZ]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", element.attrib["d"])
        p = c.beginPath()
        i = 0
        x0 = y0 = sx = sy = 0.0
        command = None
        while i < len(tokens):
            if tokens[i] in "MLHVQZ":
                command = tokens[i]
                i += 1
            if command == "Z":
                p.close()
                x0, y0 = sx, sy
                command = None
                continue
            n = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4}[command]
            v = list(map(float, tokens[i:i+n]))
            i += n
            if command == "M":
                x0, y0 = sx, sy = v
                p.moveTo(x0, y0)
                command = "L"
            elif command == "L":
                x0, y0 = v
                p.lineTo(x0, y0)
            elif command == "H":
                x0 = v[0]
                p.lineTo(x0, y0)
            elif command == "V":
                y0 = v[0]
                p.lineTo(x0, y0)
            elif command == "Q":
                qx, qy, x1, y1 = v
                p.curveTo(x0+2*(qx-x0)/3, y0+2*(qy-y0)/3,
                          x1+2*(qx-x1)/3, y1+2*(qy-y1)/3, x1, y1)
                x0, y0 = x1, y1
        c.setFillColor(colors.HexColor(element.attrib.get("fill", BLUE)))
        c.drawPath(p, fill=1, stroke=0, fillMode=0)
    c.restoreState()


with tempfile.TemporaryDirectory() as tmp:
    pdf = Path(tmp) / "preview.pdf"
    c = canvas.Canvas(str(pdf), pagesize=(W, H))
    c.setFillColor(colors.white)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(colors.HexColor(BLUE))
    c.rect(0, H-8, W, 8, fill=1, stroke=0)
    # Centred typography keeps the identity legible when messaging clients crop
    # the landscape card to a square thumbnail.
    wordmark(c, (W-525)/2, 32, 525)
    c.setFont(HEADLINE_FONT, 43)
    c.setFillColor(colors.HexColor(NAVY))
    c.drawCentredString(W/2, H-137, "Entrepreneurial ownership")
    c.setFillColor(colors.HexColor(BLUE))
    c.drawCentredString(W/2, H-188, "for European SMEs.")
    photo = ImageOps.fit(Image.open(ROOT / "assets/workshop-drawing.webp").convert("RGB"),
                         (1200, 410), Image.Resampling.LANCZOS, centering=(.5, .65))
    c.drawImage(ImageReader(photo), 0, 0, width=W, height=410)
    c.showPage()
    c.save()
    subprocess.run(["pdftoppm", "-r", "72", "-png", "-singlefile", str(pdf),
                    str(Path(tmp) / "preview")], check=True)
    with Image.open(Path(tmp) / "preview.png") as image:
        image.convert("RGB").save(OUT, "JPEG", quality=89, optimize=True, progressive=False)
    print(f"{OUT}: {W} × {H}, {OUT.stat().st_size:,} bytes")
