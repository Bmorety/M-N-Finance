"""Build the five-page M&N investor research report for the website."""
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
OUT = ROOT / "output/pdf/european-industrial-renewal-investment-thesis.pdf"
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
C.setTitle("The European industrial renewal thesis | Morety & Nys Partners")
C.setAuthor("Morety & Nys Partners")
C.setSubject("Investor research on European succession, industrial innovation and long-term ownership")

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
                "AT": ("#ed2939","#ffffff","#ed2939"),
                "IT": ("#009246","#ffffff","#ce2b37")}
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
            if code in ("FR","IT"):
                rect(x+i*w/3,y,w/3,h,colors.HexColor(col))
            else:
                ratios=(1/3,1/3,1/3)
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

# Clickable research sources.
S = {
    "sme": "https://publications.jrc.ec.europa.eu/repository/handle/JRC147223",
    "de": "https://www.kfw.de/%C3%9Cber-die-KfW/Newsroom/Aktuelles/Pressemitteilungen-Details_876352.html",
    "fr": "https://bpifrance-creation.fr/moment-de-vie/quel-est-marche-reprise-dentreprise",
    "at": "https://www.bmwet.gv.at/Services/Publikationen/kmu/Unternehmensuebergaben-und-Nachfolgen.html",
    "it": "https://www.bancaditalia.it/pubblicazioni/qef/2026-1068/index.html?com.dotmarketing.htmlpage.language=1",
    "vc": "https://dealroom.co/deep-dives/deep-tech-europe",
    "vc25": "https://dealroom.co/reports/the-european-deep-tech-report-2026/",
    "vc25pdf": "https://table.media/assets/briefings/security/documents/20260325_docs_2026-european-deep-tech-report.pdf#page=81",
    "clean": "https://cleantechforeurope.com/publications/cleantech-q3-briefing-2026",
    "eic": "https://eic.ec.europa.eu/eic-frequently-asked-questions/faqs-eic-pre-accelerator_en",
    "infra": "https://research-and-innovation.ec.europa.eu/research-area/industrial-research-and-innovation/technology-infrastructures_en",
    "siu": "https://finance.ec.europa.eu/publications/savings-and-investments-union-strategy-enhance-financial-opportunities-eu-citizens-and-businesses_en",
    "iaa": "https://employment-social-affairs.ec.europa.eu/news/commission-proposes-industrial-accelerator-act-strengthen-industry-and-create-jobs-europe-2026-03-04_en",
    "transfer": "https://single-market-economy.ec.europa.eu/publications/commission-recommendation-facilitate-transfer-small-and-medium-sized-enterprises_en",
    "proc": "https://public-buyers-community.ec.europa.eu/public-procurement-act",
    "envoys": "https://data.consilium.europa.eu/doc/document/ST-15453-2024-INIT/en/pdf#page=10",
    "investeu": "https://ec.europa.eu/newsroom/growth/items/945302/en",
    "eufin": "https://single-market-economy.ec.europa.eu/access-finance/investeu/investeu-fund-sme-window_en",
    "kfw": "https://www.kfw.de/inlandsfoerderung/Unternehmen/Gr%C3%BCndung-und-Nachfolge/F%C3%B6rderprodukte/ERP-F%C3%B6rderkredit-Gr%C3%BCndung-und-Nachfolge-(077)/",
    "kfw67": "https://www.kfw.de/inlandsfoerderung/Unternehmen/Gr%C3%BCnden-Nachfolgen/F%C3%B6rderprodukte/ERP-Gr%C3%BCnderkredit-Startgeld-%28067%29/",
    "bpi": "https://bpifrance-creation.fr/project-finance/fiche/1167132",
    "aws": "https://www.aws.at/aws-garantie/",
    "erp": "https://www.aws.at/aws-erp-kredit/",
    "invitalia": "https://www.invitalia.it/incentivi-e-strumenti/fondo-salvaguardia-imprese",
    "fondo": "https://www.mcc.it/primopiano/notizie/prorogate-per-il-2026-le-modalita-di-funzionamento-del-fondo-di-garanzia/",
    "pay": "https://single-market-economy.ec.europa.eu/document/download/db1722d8-9cad-40fd-9ad4-f56a907317fa_en?filename=AnnualReport2025_FinalC.pdf#page=16",
    "pay_summary": "https://single-market-economy.ec.europa.eu/document/download/8aabc383-52ce-49a9-a197-b4c49dc79a64_en?filename=Summary+2025.pdf",
    "single": "https://single-market-economy.ec.europa.eu/single-market/strategy_en",
    "trade": "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=International_trade_in_goods_by_enterprise_characteristics",
}
M = 42
CW = W - 2*M
G = 18
HALF = (CW-G)/2
RIGHT = M+HALF+G
LIGHTBLUE = colors.HexColor("#adc7f9")

def head(n, name):
    rect(0,0,W,4,BLUE)
    wordmark(M,24,182)
    C.setFont(BOLD,8)
    C.setFillColor(MUTED)
    C.drawRightString(W-M,H-34,"INVESTOR RESEARCH  /  DECEMBER 2026")
    rule(M,49,CW)
    label(M,64,f"{n:02d}  /  {name}")

def title(y, value, size=28):
    return para(M,y,value,CW,size,size*1.11,NAVY,BOLD)

def body(x,y,value,w=CW,size=10.4,leading=14.1,colour=MUTED):
    return para(x,y,value,w,size,leading,colour)

def section(x,y,value,w=CW):
    return para(x,y,value,w,13.3,15.4,NAVY,BOLD)

def sources(y, entries):
    rule(M,y,CW)
    label(M,y+9,"Sources · click to open")
    for i,(key,name) in enumerate(entries):
        x=M if i%2==0 else RIGHT
        yy=y+25+12*(i//2)
        link(x,yy,name,S[key],8)
    assert y+25+12*((len(entries)-1)//2)+10 < 803

def foot(n, topic):
    rule(M,803,CW)
    link(M,814,"moretynys.com","https://moretynys.com/",9)
    text(M+115,815,topic,8,BODY,MUTED)
    C.setFont(BOLD,9)
    C.setFillColor(NAVY)
    C.drawRightString(W-M,H-824,f"{n:02d} / 05")
    C.showPage()

def metric(x,y,val,caption,w=HALF,colour=BLUE):
    text(x,y,val,29,BOLD,colour)
    return body(x,y+39,caption,w,10,13)

def bar(x,y,w,share,height=6,colour=BLUE):
    rect(x,y,w,height,LINE)
    rect(x,y,w*share,height,colour)

def picture(path,x,y,w,h,gray=False):
    from PIL import Image, ImageOps
    from reportlab.lib.utils import ImageReader
    im=Image.open(ROOT/"assets"/path).convert("RGB")
    if gray:
        im=ImageOps.grayscale(im).convert("RGB")
    im=ImageOps.fit(im,(int(w*3),int(h*3)),Image.Resampling.LANCZOS,centering=(.5,.37))
    C.drawImage(ImageReader(im),x,H-y-h,width=w,height=h,mask="auto")

# PAGE 1 — The succession challenge.
head(1,"The challenge")
title(84,"The European industrial<br/>renewal thesis",32)
body(M,163,"Business succession, deep-tech investment and long-term entrepreneurial ownership.",CW,12.4,16)
rule(M,204,CW)
text(M,220,"99.8%",46,BOLD,BLUE)
body(M,277,"of the EU business population<br/>consists of SMEs. [1]",210,10.4,14)
body(M+225,224,"A generation of owners is preparing to pass on businesses built over decades. Succession can preserve skilled teams, customer relationships and know-how.",CW-225,11,15)
body(M+225,292,"<b>Our thesis:</b> acquire viable European SMEs for long-term ownership, combining financial discipline with deep-tech opportunities in clean energy and industrial modernisation.",CW-225,10.4,14,NAVY)
section(M,352,"Succession in four priority markets")
label(M,375,"Country / evidence")
label(M+165,375,"What the figure measures")
rows = [
    ("DE","Germany","545,000","Intended SME succession arrangements by end-2029 (about 109,000/year, 2025–29). Another 569,000 firms intend to close rather than transfer. [2]"),
    ("FR","France","370,000","Potential transfers by 2030, companies with 1–4,999 employees. Annual potential: 74,000; actual transfers in 2024: just 26,000. [3]"),
    ("AT","Austria","56,600","Employer firms forecast to face succession over 2026–35: one quarter of employers, affecting around 780,000 jobs. [4]"),
    ("IT","Italy",">1 in 5","Family-owned incorporated firms with at least one family shareholder aged 65 or older (2014–24 study). Indicator of succession needs. [5]"),
]
for i,(code,name,value,detail) in enumerate(rows):
    y=393+i*66
    rule(M,y,CW)
    flag(M,y+11,code)
    text(M+24,y+9,name,10.2,BOLD)
    text(M,y+26,value,23,BOLD,BLUE)
    body(M+165,y+9,detail,CW-165,10.3,14)
rule(M,657,CW)
body(M,670,"<b>Reading the evidence:</b> these studies cover different populations and periods. Transfer intentions, potential transfers and shareholder age are not directly comparable or a count of acquisition-ready assets.",CW,9,12.2)
sources(731,[("sme","[1] EC · SME Performance Review 2025/26"),("de","[2] KfW Research · Jan 2026"),("fr","[3] Bpifrance Le Lab · Nov 2025"),("at","[4] Austrian Economy Ministry · 2026"),("it","[5] Banca d’Italia · Oct 2026")])
foot(1,"The succession challenge")

# PAGE 2 — Evidence of the capital and industrialisation opportunity.
head(2,"The opportunity")
title(84,"Two generations.<br/>One industrial opportunity.",28)
body(M,154,"Capital is flowing into Europe's science- and engineering-led businesses just as established companies need new ownership.",CW,11.3,15)
section(M,194,"Venture investment into European deep-tech startups")
label(M,218,"Reported funding · USD billions [6]")
xbar=M+115
bw=CW-183
for y,name,amount in [(239,"Full-year 2025",20.5),(275,"Jan–Sep 2026",37.6)]:
    text(M,y+2,name,10,BOLD)
    rect(xbar,y,bw*amount/37.6,20,BLUE if amount==37.6 else LIGHTBLUE)
    text(xbar+bw*amount/37.6+7,y+1,"$"+f"{amount:g}bn",11,BOLD)
body(M,309,"<b>$16.1bn</b> was raised during Q3 alone (1 July–30 September 2026). It is included in the $37.6bn year-to-date total, not additional to it. No annualisation. [6]",CW,10,13.1)
rule(M,350,CW)
metric(M,363,"32%","of all European VC investment went to deep tech in 2025. [7]")
metric(RIGHT,363,"54%","of funding for European deep-tech rounds above $15m originated within Europe (2026 report). [7]")
body(M,448,"Selected historical technology categories — 2025 VC funding [8]",CW,10.1,13,NAVY)
for i,(name,amount,delta) in enumerate([("Future of compute",2.5,"+115%"),("Novel energy",.7,"−41%"),("Novel robotics",.468,"+64%")]):
    y=468+i*24
    text(M,y,name,9.5,BOLD)
    bar(M+141,y+4,149,amount/2.5)
    text(M+303,y,"$"+(f"{amount:g}bn" if amount>=1 else f"{round(amount*1000)}m"),9.5,BOLD)
    text(M+409,y,delta+" YoY",9.5,BODY,MUTED)
body(M,540,"March 2026 report snapshot; selected categories, not a market total. The October dashboard uses different groupings. Dealroom’s European reporting includes the UK and Switzerland; funding figures refer to European startups, not necessarily European investors.",CW,8.7,11.8)
rect(M,588,CW,62,PALE)
text(M+12,598,"€7.8bn",23,BOLD,BLUE)
body(M+128,598,"EU cleantech venture and growth investment, Jan–Sep 2026 (+24% YoY); €2.5bn in Q3. A broader category than Novel Energy VC. [9]",CW-141,10,13)
body(M,657,"<b>The industrialisation challenge:</b> the EIC identifies long development cycles; the Commission identifies testing and validation infrastructure as a way to reduce uncertainty. [10–11]",CW,9.3,12)
label(M,685,"M&N conceptual framework · clean energy and industrial modernisation")
node_w=154
rect(M,700,node_w,25,PALE)
rect(W-M-node_w,700,node_w,25,PALE)
text(M+7,707,"Established European SMEs",9,BOLD)
text(W-M-node_w+7,707,"European deep-tech startups",9,BOLD)
middle_x=M+node_w+8
middle_w=CW-2*node_w-16
body(middle_x,699,"Know-how &amp; expertise →<br/>← Commercial demand &amp; technology",middle_w,8.2,11,BLUE)
sources(731,[("vc","[6] Dealroom · Deep Tech in Europe, 12 Oct 2026"),("vc25","[7] Dealroom · European Deep Tech Report 2026"),("vc25pdf","[8] Dealroom · 2026 report, p. 81"),("clean","[9] Cleantech for Europe · Q3 2026"),("eic","[10] EIC · Deep-tech characteristics"),("infra","[11] EC · Technology infrastructures")])
foot(2,"Capital & industrialisation")

# PAGE 3 — Policy and instruments.
head(3,"The European advantage")
title(84,"European capital.<br/>Investment instruments.",28)
body(M,150,"We intend to invest our own equity, with aligned partners and eligible financing where appropriate. European instruments support acquisitions and growth; incentives are a financing mechanism, never the investment thesis.",CW,10.6,14.4)
section(M,200,"Policy direction")
policies=[
    ("MAR 2025","Savings and Investments Union","Strategy to channel savings into productive investment.","siu"),
    ("MAR 2026","Industrial Accelerator Act","Proposal to strengthen EU manufacturing and cleaner industry.","iaa"),
    ("JUN 2026","SME Business Transfer Recommendation","Recommends financing and tax measures to support transfers.","transfer"),
    ("SEP 2026","Public Procurement Act","Proposal for targeted European preference and resilience criteria.","proc"),
]
for i,(date,name,detail,key) in enumerate(policies):
    y=226+i*36
    rule(M,y,CW)
    text(M,y+7,date,8.4,BOLD,BLUE)
    link(M+79,y+4,name,S[key],10)
    body(M+79,y+17,detail,CW-79,9,11.5)
rule(M,370,CW)
metric(M,382,"234","implemented business-transfer measures recorded in the 2024 EU assessment (21 country survey replies), incl. 37 financial and 47 fiscal measures. [12]")
metric(RIGHT,382,"150,594","SMEs supported by InvestEU, reported 25 June 2026; all eligible activities, not just acquisitions. [13]")
section(M,478,"Selected financing frameworks under review")
for i,(code,name,program,detail,keys) in enumerate([
    ("EU","EU","InvestEU / EIF","SME access to finance via participating intermediaries.",[("eufin","SME window")]),
    ("DE","Germany","KfW 077 / 067; LfA","077: up to €500k per applicant (35% of eligible costs); 067: up to €200k.",[("kfw","077"),("kfw67","067")]),
    ("FR","France","Bpifrance Transmission","Transfer loan up to 7 years, accompanying a bank loan of at least 5 years.",[("bpi","Prêt transmission")]),
    ("AT","Austria","aws Guarantee / ERP Credit","Guarantees up to 80% of eligible loans; ERP financing where applicable.",[("aws","Guarantee"),("erp","ERP credit")]),
    ("IT","Italy","Invitalia / Fondo di Garanzia","Selective equity for qualifying turnaround plans; SME credit guarantees.",[("invitalia","Invitalia"),("fondo","Guarantee fund")]),
]):
    y=504+i*37
    rule(M,y,CW)
    flag(M,y+7,code)
    text(M+23,y+5,name,9.4,BOLD)
    text(M+111,y+4,program,10,BOLD)
    body(M+111,y+17,detail,CW-111,9,11.4)
    end=W-M
    for key,label_ in reversed(keys):
        width=pdfmetrics.stringWidth(label_,BODY,8.1)
        link(end-width,y+5,label_,S[key],8.1)
        end-=width+10
rule(M,689,CW)
body(M,701,"Programmes vary by local activity, ownership structure, eligible costs, state-aid rules and approval. Proposals and recommendations are not enacted universal entitlements. No funding commitment or institutional affiliation is implied.",CW,9,12)
sources(753,[("envoys","[12] SME Envoys Network · 2024, p. 10"),("investeu","[13] EC · InvestEU implementation, June 2026")])
foot(3,"European policy & instruments")

# PAGE 4 — Underwriting and value creation, supported by EU evidence.
head(4,"Our philosophy & investment focus")
title(84,"Preserving value.<br/>Building competitiveness.",28)
body(M,153,"Strong businesses first. Startup synergies as a distinct source of growth. We combine financial discipline, an integrated European market and long-term entrepreneurial ownership.",CW,11,15)
rule(M,195,CW)
label(M,207,"01  /  Financial performance")
text(M,224,"52%",35,BOLD,BLUE)
body(M,267,"of surveyed EU enterprises faced late-payment problems in the preceding six months (2024). [14]",HALF,10,13)
for i,(code,name,amount) in enumerate([("DE","Germany",43),("FR","France",64),("AT","Austria",45),("IT","Italy",48)]):
    y=224+i*19
    flag(RIGHT,y+2,code)
    text(RIGHT+23,y,name,9)
    bar(RIGHT+94,y+5,HALF-128,amount/100)
    text(W-M-28,y,f"{amount}%",9,BOLD)
body(M,309,"The Observatory estimates over <b>€100bn/year</b> in possible additional cash flow without late payments for EU micro, small, medium and intermediate-sized companies. This is a market estimate, not a forecast of savings at an individual SME. [15]",CW,10,13)
body(M,361,"<b>M&amp;N focus:</b> cash conversion, working capital, margins, operating efficiency and profitable growth.",CW,10.2,13.5,NAVY)
rule(M,391,CW)
label(M,403,"02  /  Single Market & European sovereignty")
text(M,421,"450m",30,BOLD,BLUE)
body(M,458,"people and 26m businesses in the EU Single Market. [16]",192,10,13)
text(M+221,421,"97.1%",23,BOLD,BLUE)
text(M+375,421,"39.4%",23,BOLD,BLUE)
body(M+221,455,"Share of intra-EU goods exporting firms that were SMEs (2024). [17]",145,9.3,12)
body(M+375,455,"Share of intra-EU goods export value generated by SMEs (2024). [17]",CW-375,9.3,12)
body(M,504,"<b>M&amp;N focus:</b> cross-border growth within Europe, resilient supply chains and long-term European ownership.",CW,10.2,13.5,NAVY)
rule(M,543,CW)
label(M,555,"03  /  Industrial–startup synergies")
body(M,575,"The opportunity is reciprocal. Established businesses bring commercial knowledge and experienced teams; deep-tech startups bring solutions and demand in energy systems and industrial modernisation. This can strengthen Europe's economic sovereignty.",CW,10.3,14)
rect(M,642,CW,73,PALE)
label(M+12,651,"Investment discipline · standalone business economics")
body(M+12,668,"Assess cash generation, operating costs and capital requirements independently. New commercial relationships may add growth, but unconfirmed synergies and public incentives should not compensate for an unsound business case.",CW-24,9.7,12.6)
sources(731,[("pay","[14] EU Payment Observatory · 2025, Fig. 2"),("pay_summary","[15] EU Payment Observatory · 2025 summary"),("single","[16] EC · Single Market Strategy"),("trade","[17] Eurostat · intra-EU goods exports, Fig. 4")])
foot(4,"Value creation")

# PAGE 5 — Founder-led approach and invitation to dialogue.
head(5,"Our framework & investment dialogue")
title(84,"From succession to<br/>renewed competitiveness.",28)
body(M,153,"We seek established European SMEs with proven demand, skilled teams and viable operations. We intend to invest our own capital and assume active, long-term ownership. Control preferred; selective minority stakes considered.",CW,10.5,14)
label(M,202,"Our framework")
stages=[
    ("01","Identify","Established businesses with recurring economic activity and a succession, carve-out or turnaround situation."),
    ("02","Validate","Assess standalone economics and credible links with deep-tech startups in energy systems and industrial modernisation."),
    ("03","Structure","Plan our own equity, optional aligned co-investment and eligible financing after transaction-specific diligence."),
    ("04","Take ownership","Assume active entrepreneurial responsibility; preserve teams, customer relationships and existing know-how."),
    ("05","Develop","Track cash flow, operating performance and credible revenue opportunities over the long term."),
]
for i,(number,name,detail) in enumerate(stages):
    y=223+i*38
    rule(M,y,CW)
    text(M,y+7,number,12,BOLD,BLUE)
    text(M+32,y+7,name,11,BOLD)
    body(M+143,y+5,detail,CW-143,9.8,12.8)
rule(M,413,CW)
body(M,424,"<b>Priority markets:</b> Germany, France, Austria and Italy; selective opportunities elsewhere in Europe. The standalone business case comes first. Collaboration is assessed on actual needs, commercial fit and feasibility, rather than on venture funding alone.",CW,10,13.3)
rect(M,482,CW,79,PALE)
para(M+13,491,"“We believe Europe is stronger when established industry and emerging technology grow together — accelerating innovation, improving quality and building more competitive businesses.”",CW-26,12,15.8,NAVY,BOLD)
text(M+13,543,"Bruno Morety & Nicolas Nÿs · Founding Partners",9,BODY,MUTED)
for x,photo,name,role,experience,url in [
    (M,"bruno-morety.webp","Bruno Morety","Growth Strategy & Ecosystem Development","Strategic finance consultancy founder; five years in BMW Motorrad controlling. Commercial strategy and startup relationships.","https://www.linkedin.com/in/brunomorety"),
    (RIGHT,"nicolas-nys.webp","Nicolas Nÿs","Financial Strategy & Efficiency","BMW Group since 2017; European sales and marketing controlling. Cash flow, margin improvement and capital discipline.","https://www.linkedin.com/in/nicolasnys19")
]:
    picture(photo,x,578,61,73,True)
    tx=x+71
    text(tx,578,name,11.6,BOLD)
    para(tx,595,role,HALF-71,8.6,10.5,BLUE,BOLD)
    body(tx,622,experience,HALF-71,8.6,11.2)
    link(tx,672,"LinkedIn",url,8.2)

rule(M,693,CW)
text(M,704,"Long-term ownership. Shared entrepreneurial conviction.",14,BOLD)
body(M,726,"We welcome former and active SME owners, family offices, search fund investors and established SMEs interested in long-term ownership in these sectors. Co-investment is selective, not a prerequisite.",CW,10.1,13)
link(M,759,"moretynys@protonmail.com","mailto:moretynys@protonmail.com",12)
body(M,781,"Research and introductory material, not an offer or investment advice. No transaction, returns or financing are assured.",CW,7.8,10)
foot(5,"Founding partners & contact")
C.save()
print(OUT)
