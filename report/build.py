"""Build eight printable, linked pages directly from the readable Markdown.

A level 1 or 2 heading starts a page. Figures with companion PDFs are placed
as vector graphics. Photo plates use a high-quality JPEG stream in the PDF.
"""
from io import BytesIO
from pathlib import Path
import re

from markdown import markdown
import matplotlib
from PIL import Image
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
W, H, M = 612, 792, 51
WIDTH = W - 2 * M
INK, BLUE, MUTED = "#12293B", "#154E96", "#435D6C"
GREEN, LIGHT, HAIR = "#006C64", "#EDF5F4", "#C9D7DB"
TAGS = ["FIELD NOTE", "THE MODEL", "DISCOVERY", "MEASUREMENT", "TWO EDITS",
        "THE BIRD TEST", "RESULTS", "INTERPRETATION"]


def fonts():
    base = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    for family, prefix, endings in [
        ("Book","STIXGeneral",["","Bol","Italic","BolIta"]),
        ("UI","DejaVuSans",["","-Bold","-Oblique","-BoldOblique"])]:
        names = [family + x for x in ["","B","I","BI"]]
        for name, suffix in zip(names, endings):
            pdfmetrics.registerFont(TTFont(name, str(base / (prefix + suffix + ".ttf"))))
        pdfmetrics.registerFontFamily(family, normal=names[0], bold=names[1],
                                      italic=names[2], boldItalic=names[3])


def paragraph(text, font, size, leading, color, width):
    html = markdown(text).removeprefix("<p>").removesuffix("</p>")
    html = html.replace("strong>", "b>").replace("em>", "i>")
    html = html.replace("<a href=", f'<a color="{BLUE}" href=')
    style = ParagraphStyle("body", fontName=font, fontSize=size, leading=leading,
                           textColor=HexColor(color), splitLongWords=False)
    p = Paragraph(html,style)
    return p, p.wrap(width, H)[1]


def table(c, block, top, scale, draw):
    rows = [[s.strip().replace("**", "") for s in r.strip("|").split("|")]
            for r in block.splitlines() if not r.startswith("|---")]
    first = {6: .26, 4: .395, 3: .34}[len(rows[0])] * WIDTH
    h = 18.6 * scale
    if draw:
        n = len(rows[0]) - 1
        for i,row in enumerate(rows):
            y = top - (i+1)*h
            emph = row[0] in ("15574 at 100%", "SAE Top 3", "Both edits")
            c.setFillColor(HexColor(INK if i==0 else LIGHT if emph else "#FFFFFF"))
            c.rect(M, y, WIDTH, h, stroke=0, fill=1)
            c.setFillColor(HexColor("#FFFFFF" if not i else GREEN if emph else INK))
            c.setFont("UIB" if not i or emph else "UI", (9.2 if n==5 else 9.7)*scale)
            for j,cell in enumerate(row):
                x = M + 8 if not j else M + first + (WIDTH-first)*j/n - 8
                space = first-14 if not j else (WIDTH-first)/n-10
                if c.stringWidth(cell) > space:
                    raise ValueError(f"Long table label: {cell}")
                (c.drawString if j==0 else c.drawRightString)(x, y+.31*h, cell)
            if i:
                c.setStrokeColor(HexColor(HAIR))
                c.setLineWidth(.38)
                c.line(M,y,M+WIDTH,y)
    return len(rows)*h


def page(c, blocks, num, scale, extra, draw):
    y = H - 58
    overlays = []
    for i,block in enumerate(blocks):
        style = ("Book", 13.25, 16.35, INK)
        box = False
        gap = 8
        width = WIDTH
        if block.startswith("!["):
            path = ROOT / "report" / re.search(r"\]\(([^)]+)\)",block)[1]
            with Image.open(path) as im:
                w = WIDTH * min(1, scale)
                if num == 3:
                    w *= .85
                h = w * im.height / im.width
                x = (W-w)/2
                if draw:
                    if path.with_suffix(".pdf").exists():
                        overlays.append((path.with_suffix(".pdf"),x,y-h,w))
                    else:
                        buf = BytesIO()
                        im.convert("RGB").save(buf, format="JPEG", quality=93, subsampling=0)
                        buf.seek(0)
                        c.drawImage(ImageReader(buf), x, y-h, w, h)
            gap = 5
        elif block.startswith("|"):
            h = table(c,block,y,scale,draw)
            gap = 6
        else:
            if block.startswith("# "):
                block = block[2:].replace("trait without", "trait<br/>without")
                style = ("BookB", 40, 41, INK)
                gap = 6
            elif block.startswith("## "):
                block = block[3:]
                style = ("BookB", 29.4, 32.8, INK)
                gap = 13
            elif block.startswith("### "):
                block = block[4:]
                style = ("UIB", 13.1, 16, BLUE)
                gap = 5
            elif block.startswith("> "):
                box = True
                width -= 32
                block = block[2:]
                style = ("BookB", 14.3, 17.7, GREEN)
                gap = 11
            elif num==1 and i==1:
                block = block.strip("*")
                style = ("BookI", 17.5, 21, BLUE)
                gap = 7
            elif num==1 and i==2:
                style = ("UI", 10, 13, MUTED)
                gap = 17
            elif block.startswith("*") and block.endswith("*") and not block.startswith("**"):
                block = block[1:-1]
                style = ("UI", 9.65, 13.4, MUTED)
                gap = 12
            elif block.startswith("[Stevens"):
                style = ("UI", 9.7, 13.8, MUTED)
            font,size,lead,color = style
            p,h = paragraph(block, font, size * scale, lead * scale, color, width)
            if box:
                h += 21
            if draw:
                if box:
                    c.setFillColor(HexColor(LIGHT))
                    c.rect(M,y-h,WIDTH,h,fill=1,stroke=0)
                    c.setFillColor(HexColor(GREEN))
                    c.rect(M,y-h,3,h,fill=1,stroke=0)
                p.drawOn(c,M + (16 if box else 0), y-h+(11 if box else 0))
        y -= h
        if i != len(blocks)-1:
            y -= gap*scale+extra
    return y, overlays


def build(dest=ROOT/"report"/"blog.pdf"):
    fonts()
    md = (ROOT/"report"/"blog.md").read_text(encoding="utf-8").strip()
    pages = re.split(r"\n\n(?=## )",md)
    if len(pages)!=8:
        raise ValueError("Expected exactly eight report sections")
    memory = BytesIO()
    c = Canvas(memory, pagesize=(W,H), invariant=True, pageCompression=1)
    figures=[]
    for num,chunk in enumerate(pages,1):
        blocks=chunk.split("\n\n")
        c.setFont("UIB",8.5)
        c.setFillColor(HexColor(BLUE))
        c.drawString(M, H-32, "CS 599     /     DEEP VISUAL GENERATIVE MODELS")
        c.setFillColor(HexColor(GREEN))
        c.drawRightString(W-M,H-32, f"{num:02d}      {TAGS[num-1]}")
        c.setStrokeColor(HexColor(HAIR))
        c.setLineWidth(.7)
        for y in (H-41,42):
            c.line(M,y,W-M,y)
        c.setFont("UI",8.5)
        c.setFillColor(HexColor(MUTED))
        c.drawString(M,26,"Jiacheng Hou     /     Sparse autoencoders for TaxaAdapter")
        c.setFont("UIB",8.5)
        c.drawRightString(W-M,26,f"{num}   /   8")
        for pct in range(104,84,-1):
            scale = pct/100
            y,_ = page(c,blocks,num,scale,0,False)
            if y>=57:
                break
        extra = max(0, min(5,(y-58)/(len(blocks)-1)))
        y, art = page(c, blocks,num,scale,extra,True)
        print(f"Page {num}  |  type {13.25*scale:.1f} pt  |  bottom margin {y:.0f} pt")
        if y<53 or scale<.87:
            raise ValueError(f"Shorten page {num} before printing")
        figures.append(art)
        c.showPage()
    c.save()
    book = PdfWriter()
    pdf = PdfReader(memory)
    for i,pg in enumerate(pdf.pages):
        for path,x,y,w in figures[i]:
            art = PdfReader(path).pages[0]
            factor = w/float(art.mediabox.width)
            pg.merge_transformed_page(art,Transformation().scale(factor).translate(x,y))
        book.add_page(pg)
        book.add_outline_item(pages[i].splitlines()[0].lstrip("# "), i)
    book.add_metadata({"/Title":md.splitlines()[0][2:],"/Author":"Jiacheng Hou",
                       "/Subject":"Sparse autoencoders for fine-grained species generation"})
    with dest.open("wb") as f:
        book.write(f)


if __name__=="__main__":
    build()
