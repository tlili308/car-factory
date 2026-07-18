"""Génération slide Étude de l'Existant — sociétés réelles"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

DARK   = RGBColor(0x0f, 0x17, 0x2a)
NAVY   = RGBColor(0x1e, 0x3a, 0x5f)
NAVY2  = RGBColor(0x0a, 0x14, 0x24)
GOLD   = RGBColor(0xf5, 0xa6, 0x23)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT  = RGBColor(0x94, 0xa3, 0xb8)
LIGHTER= RGBColor(0xcb, 0xd5, 0xe1)
GREEN  = RGBColor(0x22, 0xc5, 0x5e)
RED    = RGBColor(0xef, 0x44, 0x44)
ORANGE = RGBColor(0xf9, 0x73, 0x16)
GRAY   = RGBColor(0x64, 0x74, 0x8b)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

blank = prs.slide_layouts[6]
sl = prs.slides.add_slide(blank)

# BG
bg = sl.background; bg.fill.solid(); bg.fill.fore_color.rgb = DARK

# ── TOP GOLD BAR ──
bar = sl.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.33), Inches(0.07))
bar.fill.solid(); bar.fill.fore_color.rgb = GOLD; bar.line.fill.background()

# ── TITLE ──
acc = sl.shapes.add_shape(1, Inches(0.4), Inches(0.2), Inches(0.07), Inches(0.65))
acc.fill.solid(); acc.fill.fore_color.rgb = GOLD; acc.line.fill.background()

tx = sl.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(12.0), Inches(0.7))
tx.word_wrap = False
r = tx.text_frame.paragraphs[0].add_run()
r.text = "Étude de l'Existant — Analyse Comparative des Solutions du Marché"
r.font.size = Pt(26); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = "Calibri"

# ── SOUS-TITRE ──
sub = sl.shapes.add_textbox(Inches(0.6), Inches(0.88), Inches(12.0), Inches(0.35))
sub.word_wrap = False
rs = sub.text_frame.paragraphs[0].add_run()
rs.text = "Comparaison des principaux systèmes de gestion de concessions automobiles (DMS — Dealer Management Systems)"
rs.font.size = Pt(11); rs.font.italic = True; rs.font.color.rgb = LIGHT; rs.font.name = "Calibri"

# ══════════════════════════════════════════════
# TABLE SETUP
# ══════════════════════════════════════════════
criteria = [
    "Critère / Solution",
    "CDK Global",
    "DealerSocket",
    "Reynolds & Reynolds",
    "Car Factory  ★",
]

rows_data = [
    ["Vente de véhicules",      "✓", "✓", "✓", "✓"],
    ["Location de véhicules",   "Partiel", "✓", "Partiel", "✓"],
    ["Réparation / SAV",        "✓", "✓", "✓", "✓"],
    ["Accessoires & Pièces",    "✓", "Partiel", "Partiel", "✓"],
    ["Gestion multi-rôles",     "✓", "✓", "✓", "✓"],
    ["Interface web moderne",   "Partiel", "✓", "✗", "✓"],
    ["Application mobile",      "✓", "✓", "✗", "En cours"],
    ["Déploiement Cloud",       "✓", "✓", "On-premise", "Cloud / Local"],
    ["Prix / Accessibilité",    "Très élevé", "Élevé", "Très élevé", "Sur mesure"],
    ["Open-source / Adaptable", "✗", "✗", "✗", "✓"],
]

n_rows = len(rows_data) + 2   # +1 header company row +1 header criteria
n_cols = 5

tbl_shape = sl.shapes.add_table(
    n_rows, n_cols,
    Inches(0.35), Inches(1.35),
    Inches(12.65), Inches(5.8)
)
tbl = tbl_shape.table

# Column widths
col_widths = [Inches(2.6), Inches(2.15), Inches(2.35), Inches(2.7), Inches(2.8)]
for i, w in enumerate(col_widths):
    tbl.columns[i].width = w

# ── Helper ──────────────────────────────────
def cell_style(cell, text, bg, fg=WHITE, bold=False,
               align=PP_ALIGN.CENTER, size=11, italic=False):
    cell.text = text
    cell.fill.solid(); cell.fill.fore_color.rgb = bg
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    if p.runs:
        run = p.runs[0]
    else:
        run = p.add_run()
    run.text = text
    run.font.bold = bold; run.font.italic = italic
    run.font.size = Pt(size); run.font.color.rgb = fg
    run.font.name = "Calibri"

def val_color(val):
    """Return color based on value type"""
    if val in ("✓",):            return GREEN
    if val in ("✗",):            return RED
    if val in ("Partiel",):      return ORANGE
    if val in ("Très élevé", "On-premise"): return RED
    if val in ("Élevé",):        return ORANGE
    if val in ("Sur mesure", "Cloud / Local", "✓"): return GREEN
    if val == "En cours":        return ORANGE
    return LIGHTER

# ── ROW 0 : Company header ────────────────────
company_info = [
    ("Critère", GRAY, "", ""),
    ("CDK Global", RGBColor(0x00, 0x52, 0xcc), "🇺🇸  USA · Fondé 1972", "Leader mondial DMS"),
    ("DealerSocket", RGBColor(0x00, 0x88, 0x44), "🇺🇸  USA · Fondé 2001", "CRM & DMS cloud"),
    ("Reynolds & Reynolds", RGBColor(0x8b, 0x1a, 0x1a), "🇺🇸  USA · Fondé 1866", "Pionnier historique DMS"),
    ("Car Factory  ★", RGBColor(0xb3, 0x76, 0x00), "🇹🇳  Tunisie · 2025", "Notre solution PFA"),
]

for j, (name, col, origin, desc) in enumerate(company_info):
    cell = tbl.cell(0, j)
    cell.fill.solid()
    cell.fill.fore_color.rgb = col
    p = cell.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    # Name line
    r1 = p.add_run()
    r1.text = name
    r1.font.bold = True; r1.font.size = Pt(12)
    r1.font.color.rgb = WHITE; r1.font.name = "Calibri"
    if origin:
        p2 = cell.text_frame.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = origin
        r2.font.size = Pt(8.5); r2.font.color.rgb = RGBColor(0xdd, 0xdd, 0xdd)
        r2.font.name = "Calibri"
        p3 = cell.text_frame.add_paragraph()
        p3.alignment = PP_ALIGN.CENTER
        r3 = p3.add_run(); r3.text = desc
        r3.font.size = Pt(9); r3.font.italic = True
        r3.font.color.rgb = RGBColor(0xff, 0xee, 0xbb)
        r3.font.name = "Calibri"

# ── ROW 1 : Sub-header ───────────────────────
sub_headers = ["Fonctionnalité", "CDK Global", "DealerSocket", "Reynolds & Reynolds", "Car Factory"]
hdr_bg = RGBColor(0x0d, 0x1f, 0x38)
for j, h in enumerate(sub_headers):
    cell_style(tbl.cell(1, j), h, hdr_bg, GOLD, bold=True, size=10)

# ── DATA ROWS ────────────────────────────────
stripe1 = RGBColor(0x12, 0x25, 0x42)
stripe2 = RGBColor(0x0e, 0x1c, 0x33)
last_col_bg = RGBColor(0x10, 0x28, 0x15)  # slight green tint for Car Factory

for i, row in enumerate(rows_data):
    row_bg = stripe1 if i % 2 == 0 else stripe2
    for j, val in enumerate(row):
        if j == 0:
            # Criteria label
            cell_style(tbl.cell(i+2, j), val, row_bg, LIGHTER,
                       bold=False, align=PP_ALIGN.LEFT, size=10)
        else:
            bg = last_col_bg if j == 4 else row_bg
            fg = val_color(val)
            bold = (j == 4)
            cell_style(tbl.cell(i+2, j), val, bg, fg,
                       bold=bold, align=PP_ALIGN.CENTER, size=10)

# ── BOTTOM LEGEND ────────────────────────────
legend_y = 7.1
items = [
    ("✓  Fonctionnalité complète", GREEN),
    ("Partiel  Fonctionnalité limitée", ORANGE),
    ("✗  Non disponible", RED),
    ("★  Car Factory : solution la plus complète", GOLD),
]
lx = 0.4
for txt, col in items:
    lb = sl.shapes.add_textbox(Inches(lx), Inches(legend_y), Inches(3.1), Inches(0.28))
    lb.word_wrap = False
    rr = lb.text_frame.paragraphs[0].add_run()
    rr.text = txt; rr.font.size = Pt(9); rr.font.color.rgb = col
    rr.font.name = "Calibri"; rr.font.bold = (col == GOLD)
    lx += 3.22

# ── BOTTOM GOLD BAR ──────────────────────────
bar2 = sl.shapes.add_shape(1, Inches(0), Inches(7.43), Inches(13.33), Inches(0.07))
bar2.fill.solid(); bar2.fill.fore_color.rgb = GOLD; bar2.line.fill.background()

out = r"C:\Users\nadhe\Desktop\car-factory\Slide_Etude_Existant.pptx"
prs.save(out)
print("OK: " + out)
