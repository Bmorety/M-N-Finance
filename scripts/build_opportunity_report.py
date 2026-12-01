"""Build the branded one-page M&N research brief for the website."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/pdf/european-succession-opportunity.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
FONTS = Path("/System/Library/Fonts/Supplemental")
if (FONTS / "Arial.ttf").exists():
    pdfmetrics.registerFont(TTFont("Body", str(FONTS / "Arial.ttf")))
    pdfmetrics.registerFont(TTFont("Bold", str(FONTS / "Arial Bold.ttf")))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold")
    BODY, BOLD = "Body", "Bold"
else:
    BODY, BOLD = "Helvetica", "Helvetica-Bold"

BLUE = colors.HexColor("#0049d1")
NAVY = colors.HexColor("#0d1b2a")
MUTED = colors.HexColor("#4c5c6f")
PALE = colors.HexColor("#f2f6ff")
LINE = colors.HexColor("#c9d4e5")
W, H = A4
M = 34
CW = W - 2 * M
C = canvas.Canvas(str(OUT), pagesize=A4)
C.setTitle("The European succession opportunity | Morety & Nys Partners")
C.setAuthor("Morety & Nys Partners")
C.setSubject("Research brief on European SME acquisition, succession and industrial innovation")

def text(x, y, value, size=10, font=BODY, colour=NAVY):
    C.setFont(font, size)
    C.setFillColor(colour)
    C.drawString(x, H-y-size, value)

def para(x, y, value, width, size=9.5, leading=12.4, colour=NAVY, font=BODY):
    style = ParagraphStyle("p", fontName=font, fontSize=size, leading=leading,
                           textColor=colour, spaceBefore=0, spaceAfter=0)
    p = Paragraph(value, style)
    _, height = p.wrap(width, H)
    p.drawOn(C, x, H-y-height)
    return y+height

def rule(x, y, width, colour=LINE):
    C.setStrokeColor(colour)
    C.setLineWidth(.7)
    C.line(x, H-y, x+width, H-y)

def rect(x, y, w, h, fill):
    C.setFillColor(fill)
    C.rect(x, H-y-h, w, h, stroke=0, fill=1)

def label(x, y, value):
    text(x, y, value.upper(), 8, BOLD, BLUE)

def link(x, y, value, url, size=8):
    text(x, y, value, size, BODY, BLUE)
    width = pdfmetrics.stringWidth(value, BODY, size)
    C.linkURL(url, (x, H-y-size-2, x+width, H-y+1), relative=0)

def flag(x,y,code):
    palettes = {"DE": ("#151515","#dd0000","#ffce00"),
                "FR": ("#002395","#ffffff","#ed2939"),
                "BE": ("#141414","#fae042","#ed2939"),
                "ES": ("#aa151b","#f1bf00","#aa151b")}
    w,h=17,11
    if code=="EU":
        rect(x,y,w,h,colors.HexColor("#003399"))
        import math
        C.setFillColor(colors.HexColor("#ffcc00"))
        for i in range(12):
            theta=2*math.pi*i/12
            C.circle(x+w/2+3.6*math.cos(theta), H-y-h/2+3.6*math.sin(theta), .45, fill=1, stroke=0)
    else:
        for i,col in enumerate(palettes[code]):
            if code in ("FR","BE"):
                rect(x+i*w/3,y,w/3,h,colors.HexColor(col))
            else:
                # Spanish stripe ratio 1:2:1, German 1:1:1.
                ratios=(.25,.5,.25) if code=="ES" else (1/3,1/3,1/3)
                rect(x,y+h*sum(ratios[:i]),w,h*ratios[i],colors.HexColor(col))

def wordmark(x, y, width):
    """Draw the existing vector mark, preserving its original letterforms."""
    root = ET.parse(ROOT / "assets/wordmark.svg").getroot()
    _, min_y, vb_width, _ = map(float, root.attrib["viewBox"].split())
    scale = width / vb_width
    C.saveState()
    C.translate(x, H-y+min_y*scale)
    C.scale(scale, -scale)
    for element in root.findall("{http://www.w3.org/2000/svg}path"):
        tokens = re.findall(r"[MLHVQZ]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", element.attrib["d"])
        p = C.beginPath()
        i = 0
        x0 = y0 = sx = sy = 0.0
        cmd = None
        while i < len(tokens):
            if tokens[i] in "MLHVQZ":
                cmd = tokens[i]
                i += 1
            if cmd == "Z":
                p.close()
                x0, y0 = sx, sy
                cmd = None
                continue
            n = {"M":2,"L":2,"H":1,"V":1,"Q":4}[cmd]
            v = list(map(float,tokens[i:i+n]))
            i += n
            if cmd == "M":
                x0,y0 = sx,sy = v
                p.moveTo(x0,y0)
                cmd = "L"
            elif cmd == "L":
                x0,y0 = v
                p.lineTo(x0,y0)
            elif cmd == "H":
                x0 = v[0]
                p.lineTo(x0,y0)
            elif cmd == "V":
                y0 = v[0]
                p.lineTo(x0,y0)
            elif cmd == "Q":
                qx,qy,x1,y1 = v
                p.curveTo(x0+2*(qx-x0)/3,y0+2*(qy-y0)/3,
                          x1+2*(qx-x1)/3,y1+2*(qy-y1)/3,x1,y1)
                x0,y0 = x1,y1
        C.setFillColor(colors.HexColor(element.attrib.get("fill","#0049d1")))
        C.drawPath(p, fill=1, stroke=0, fillMode=0)
    C.restoreState()

# Header / brand
rect(0,0,W,5,BLUE)
wordmark(M,20,210)
text(W-158,25,"RESEARCH BRIEF  /  DEC 2026",8,BOLD,MUTED)
rule(M,47,CW)
text(M,60,"The European succession opportunity",25,BOLD,NAVY)
para(M,93,"A generational shift in ownership, evolving industrial policy and a growing deep-tech ecosystem are creating a compelling opportunity to renew Europe's established businesses.",CW,10.5,13.7,MUTED)

# Succession figures
label(M,135,"01  /  The challenge")
metrics=[("99.8%","of EU businesses are SMEs [1]"),
         ("109,000","German SMEs seek succession each year to 2029 [2]"),
         ("114,000","German SMEs plan closure each year to 2029 [2]")]
gap=10
mw=(CW-2*gap)/3
for i,(v,desc) in enumerate(metrics):
    x=M+i*(mw+gap)
    rect(x,151,mw,78,PALE)
    text(x+10,159,v,22,BOLD,BLUE)
    para(x+10,188,desc,mw-20,9,11.3,NAVY)

# Policy
label(M,246,"02  /  Why now")
left=(CW-18)/2
rightx=M+left+18
para(M,263,"<b>Economic sovereignty.</b> The June 2026 EU business transfer recommendation calls for stronger financing and tax frameworks to retain productive assets and jobs. [3]",left,9.3,12)
para(rightx,263,"<b>Capital and competitiveness.</b> The 2025 Savings and Investments Union strategy mobilises productive investment; the 2026 Industrial Accelerator Act proposal seeks targeted European manufacturing preferences. [4]",left,9.3,12)

# Financing
rule(M,327,CW)
label(M,339,"03  /  Instruments under review")
para(M,355,"Public instruments may support takeover funding and later investment. Selected examples in our primary markets:",CW,9.3,12,MUTED)
rows=[
    ("EU","European Union","InvestEU / EIF","SME guarantees via intermediaries","https://single-market-economy.ec.europa.eu/access-finance/investeu/investeu-fund-sme-window_en"),
    ("DE","Germany","KfW 077 / 067; LfA","077: up to €500k, max. 35% of eligible costs","https://www.kfw.de/inlandsfoerderung/Unternehmen/Gr%C3%BCndung-und-Nachfolge/F%C3%B6rderprodukte/ERP-F%C3%B6rderkredit-Gr%C3%BCndung-und-Nachfolge-(077)/"),
    ("FR","France","Bpifrance Transmission","Acquisition loans and bank guarantees","https://www.bpifrance.fr/nos-priorites/le-plan-transmission-pme-eti"),
    ("ES","Spain","IGAPE Galicia","2026 succession loans; monitor renewal","https://igape.gal/es/ayudas/ultimas-ayudas/axuda/959"),
    ("BE","Belgium","PMV; Wallonie Entreprendre","Acquisition co-financing and guarantees","https://www.pmv.eu/product/cofinanciering/"),
]
y=374
for code,name,instrument,detail,url in rows:
    rule(M,y,CW)
    flag(M+1,y+6,code)
    text(M+24,y+4,name,9,BOLD)
    link(M+134,y+5,instrument,url,8.5)
    text(M+306,y+5,detail,8.3,BODY,MUTED)
    y+=23
rule(M,y,CW)
para(M,y+7,"Also under review: Austria (aws), Netherlands (BMKB), Italy (Invitalia); selectively the UK and Switzerland. Programmes depend on eligibility, timing and approval. No affiliation or funding commitment is implied.",CW,8.4,10.5,MUTED)

# Value creation
label(M,526,"04  /  Our long-term approach")
text(M,542,"Preserve. Strengthen. Internationalise.",17,BOLD)
para(M,566,"We prioritise controlling ownership of established SMEs, while remaining open to selective minority investments. We study incentives and startup synergies before acquisition, then pursue three value-creation levers:",CW,9.5,12)

cols=[("Financial performance","Revenue, profitability, cash flow and operational rigour."),
      ("European expansion","Cross-border customers, commercial partnerships and distribution."),
      ("Applied innovation","Deep-tech and hardware collaboration; automation where returns justify it.")]
for i,(heading,desc) in enumerate(cols):
    x=M+i*(mw+gap)
    rect(x,609,mw,78,PALE)
    para(x+10,617,heading,mw-20,10.2,12,BLUE,BOLD)
    para(x+10,638,desc,mw-20,9,11.3)

para(M,696,"<b>32%</b> of European VC funding went to deep tech in 2025 [5], while the Single Market reaches <b>450 million people</b> [6]. Connecting established industrial businesses with emerging technology can help renew Europe's productive strength.",CW,9.2,12)

# Sources & contact
rule(M,731,CW)
label(M,741,"Sources  /  Selected primary and sector research")
link(M,754,"[1] EC SME Performance Review 2025/26","https://publications.jrc.ec.europa.eu/repository/handle/JRC147223",7.7)
link(M,765,"[2] KfW Research, January 2026","https://www.kfw.de/%C3%9Cber-die-KfW/Newsroom/Aktuelles/News-Details_876800.html",7.7)
link(M,776,"[3] EC Business Transfer Recommendation (June 2026)","https://single-market-economy.ec.europa.eu/publications/commission-recommendation-facilitate-transfer-small-and-medium-sized-enterprises_en",7.7)
link(rightx,754,"[4] EC Savings and Investments Union (2025)","https://finance.ec.europa.eu/publications/savings-and-investments-union-strategy-enhance-financial-opportunities-eu-citizens-and-businesses_en",7.7)
link(rightx,765,"[4] EC Industrial Accelerator Act (proposal, 2026)","https://employment-social-affairs.ec.europa.eu/news/commission-proposes-industrial-accelerator-act-strengthen-industry-and-create-jobs-europe-2026-03-04_en",7.7)
link(rightx,776,"[5] Dealroom European Deep Tech Report 2026","https://dealroom.co/reports/the-european-deep-tech-report-2026/",7.7)
link(rightx,787,"[6] EC Single Market Strategy (2025)","https://single-market-economy.ec.europa.eu/single-market/strategy_en",7.7)

rect(0,798,W,H-798,BLUE)
text(M,809,"moretynys.com",11,BOLD,colors.white)
text(W-211,811,"moretynys@protonmail.com",9.5,BODY,colors.white)
C.linkURL("https://moretynys.com/",(M, H-825, M+115, H-807),relative=0)
C.linkURL("mailto:moretynys@protonmail.com",(W-211,H-825,W-34,H-807),relative=0)
C.showPage()
C.save()
print(OUT)
