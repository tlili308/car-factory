"""Build a PPTX containing UML diagrams rendered via the PlantUML web server."""
import os
import zlib
import urllib.request
from io import BytesIO
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Car_Factory_Diagrammes_UML.pptx")

DIAGRAMS = [
    ("Diagramme de cas d'utilisation", "usecase-diagram.puml"),
    ("Diagramme de classes (general)", "class-diagram-general.puml"),
    ("Diagramme de sequence (general)", "sequence-diagram-general.puml"),
]

PLANTUML_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"

def encode6bit(b):
    return PLANTUML_ALPHABET[b & 0x3F]

def append3bytes(b1, b2, b3):
    c1 = b1 >> 2
    c2 = ((b1 & 0x3) << 4) | (b2 >> 4)
    c3 = ((b2 & 0xF) << 2) | (b3 >> 6)
    c4 = b3 & 0x3F
    return encode6bit(c1) + encode6bit(c2) + encode6bit(c3) + encode6bit(c4)

def plantuml_encode(text):
    data = text.encode("utf-8")
    compressed = zlib.compress(data, 9)[2:-4]  # strip zlib header/checksum -> raw deflate
    res = ""
    i = 0
    while i < len(compressed):
        b1 = compressed[i]
        b2 = compressed[i+1] if i+1 < len(compressed) else 0
        b3 = compressed[i+2] if i+2 < len(compressed) else 0
        res += append3bytes(b1, b2, b3)
        i += 3
    return res

def fetch_png(puml_text):
    enc = plantuml_encode(puml_text)
    url = f"http://www.plantuml.com/plantuml/png/{enc}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    NAVY = RGBColor(0x1E, 0x27, 0x61)
    ICE = RGBColor(0xCA, 0xDC, 0xFC)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)

    # ---- Title slide ----
    blank = prs.slide_layouts[6]
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid(); bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    tb = s.shapes.add_textbox(Inches(0.7), Inches(2.6), Inches(12), Inches(1.5))
    p = tb.text_frame.paragraphs[0]
    p.text = "Car Factory"
    p.runs[0].font.size = Pt(60); p.runs[0].font.bold = True
    p.runs[0].font.color.rgb = WHITE
    p.runs[0].font.name = "Georgia"

    sub = s.shapes.add_textbox(Inches(0.7), Inches(3.9), Inches(12), Inches(1))
    sp = sub.text_frame.paragraphs[0]
    sp.text = "Diagrammes UML — Cas d'utilisation · Classes · Sequence"
    sp.runs[0].font.size = Pt(24); sp.runs[0].font.color.rgb = ICE
    sp.runs[0].font.name = "Calibri"

    sub2 = s.shapes.add_textbox(Inches(0.7), Inches(6.6), Inches(12), Inches(0.5))
    sp2 = sub2.text_frame.paragraphs[0]
    sp2.text = "Plateforme automobile : vente · location · reparation · accessoires · pieces"
    sp2.runs[0].font.size = Pt(14); sp2.runs[0].font.color.rgb = ICE
    sp2.runs[0].font.italic = True

    # ---- Diagram slides ----
    for title, filename in DIAGRAMS:
        path = os.path.join(HERE, filename)
        with open(path, "r", encoding="utf-8") as f:
            puml = f.read()
        print(f"Rendering {filename} ...")
        png = fetch_png(puml)

        s = prs.slides.add_slide(blank)
        # Header bar
        header = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.9))
        header.fill.solid(); header.fill.fore_color.rgb = NAVY
        header.line.fill.background()
        tb = s.shapes.add_textbox(Inches(0.4), Inches(0.18), Inches(12.5), Inches(0.6))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.runs[0].font.size = Pt(28); p.runs[0].font.bold = True
        p.runs[0].font.color.rgb = WHITE
        p.runs[0].font.name = "Georgia"

        img_stream = BytesIO(png)
        # Determine size keeping aspect
        from PIL import Image
        im = Image.open(BytesIO(png))
        iw, ih = im.size
        max_w = Inches(12.5); max_h = Inches(6.2)
        ratio = min(max_w / (iw * 9525), max_h / (ih * 9525))
        w = int(iw * 9525 * ratio); h = int(ih * 9525 * ratio)
        left = int((prs.slide_width - w) / 2)
        top = Inches(1.1) + int((max_h - h) / 2)
        s.shapes.add_picture(BytesIO(png), left, top, width=w, height=h)

    prs.save(OUT)
    print(f"Saved: {OUT}")

if __name__ == "__main__":
    main()
