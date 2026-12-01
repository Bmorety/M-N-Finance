"""Build the branded Open Graph / social sharing image from existing site artwork."""
from pathlib import Path
from math import cos, sin, pi
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from PIL import Image
from reportlab.lib import colors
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


def wordmark(c, x, y, width, colour=BLUE):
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
        c.setFillColor(colors.HexColor(colour))
        c.drawPath(p, fill=1, stroke=0, fillMode=0)
    c.restoreState()


def flag(c, x, y, code):
    """Draw the five primary-market flag marks as small, flat vectors."""
    w, h = 45, 30
    fields = {
        "DE": ("#151515", "#dd0000", "#ffce00"),
        "FR": ("#002395", "#ffffff", "#ed2939"),
        "ES": ("#aa151b", "#f1bf00", "#aa151b"),
        "BE": ("#141414", "#fae042", "#ed2939"),
    }

    def field(dx, dy, fw, fh, colour):
        c.setFillColor(colors.HexColor(colour))
        c.rect(x+dx, H-y-dy-fh, fw, fh, fill=1, stroke=0)

    if code == "EU":
        field(0, 0, w, h, "#003399")
        c.setFillColor(colors.HexColor("#ffcc00"))
        for i in range(12):
            theta = 2*pi*i/12 + pi/2
            cx, cy = x+w/2+9*cos(theta), H-y-h/2+9*sin(theta)
            p = c.beginPath()
            for k in range(10):
                angle = pi/2 + k*pi/5
                radius = 1.65 if k % 2 == 0 else .63
                point = (cx+radius*cos(angle), cy+radius*sin(angle))
                (p.moveTo if k == 0 else p.lineTo)(*point)
            p.close()
            c.drawPath(p, fill=1, stroke=0)
    elif code in ("FR", "BE"):
        for i, colour in enumerate(fields[code]):
            field(i*w/3, 0, w/3, h, colour)
    else:
        ratios = (.25, .5, .25) if code == "ES" else (1/3, 1/3, 1/3)
        for i, colour in enumerate(fields[code]):
            field(0, h*sum(ratios[:i]), w, h*ratios[i], colour)

    c.setStrokeColor(colors.HexColor("#c9d4e5"))
    c.setLineWidth(.6)
    c.rect(x, H-y-h, w, h, fill=0, stroke=1)


with tempfile.TemporaryDirectory() as tmp:
    pdf = Path(tmp) / "preview.pdf"
    c = canvas.Canvas(str(pdf), pagesize=(W, H))
    c.setFillColor(colors.white)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(colors.HexColor(BLUE))
    c.rect(0, H-8, W, 8, fill=1, stroke=0)

    # Keep every meaningful element inside the centred square crop used by
    # messaging thumbnails. A single typographic column replaces the photograph.
    x = 324
    wordmark(c, x, 82, 510)
    c.setStrokeColor(colors.HexColor("#c9d4e5"))
    c.setLineWidth(1.5)
    c.line(x, H-176, x+510, H-176)

    c.setFont(HEADLINE_FONT, 66)
    c.setFillColor(colors.HexColor(NAVY))
    c.drawString(x, H-269, "Entrepreneurial")
    c.drawString(x, H-341, "ownership for")
    c.setFillColor(colors.HexColor(BLUE))
    c.drawString(x, H-413, "European SMEs.")

    flag(c, x, 483, "EU")
    c.setFont(HEADLINE_FONT, 24)
    c.setFillColor(colors.HexColor(BLUE))
    c.drawString(x+60, H-505, "EUROPEAN BUSINESS ACQUISITIONS")
    c.showPage()
    c.save()
    subprocess.run(["pdftoppm", "-r", "72", "-png", "-singlefile", str(pdf),
                    str(Path(tmp) / "preview")], check=True)
    with Image.open(Path(tmp) / "preview.png") as image:
        image.convert("RGB").save(OUT, "JPEG", quality=89, optimize=True, progressive=False)
    print(f"{OUT}: {W} × {H}, {OUT.stat().st_size:,} bytes")
