"""Car Factory - Génération présentation PFA"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as In
from pptx.oxml.ns import qn
from pptx.enum.dml import MSO_THEME_COLOR
import copy
from lxml import etree

# ── Couleurs ──────────────────────────────────
DARK   = RGBColor(0x0f, 0x17, 0x2a)
NAVY   = RGBColor(0x1e, 0x3a, 0x5f)
NAVY2  = RGBColor(0x0a, 0x16, 0x28)
GOLD   = RGBColor(0xf5, 0xa6, 0x23)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT  = RGBColor(0x94, 0xa3, 0xb8)
LIGHTER= RGBColor(0xcb, 0xd5, 0xe1)
GREEN  = RGBColor(0x22, 0xc5, 0x5e)
RED    = RGBColor(0xef, 0x44, 0x44)
ORANGE = RGBColor(0xf9, 0x73, 0x16)
PURPLE = RGBColor(0x8b, 0x5c, 0xf6)

# ── Dimensions (16:9) ─────────────────────────
W = Inches(10)
H = Inches(5.625)

prs = Presentation()
prs.slide_width  = W
prs.slide_height = H

blank_layout = prs.slide_layouts[6]  # blank

# ══════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════

def rgb_hex(r, g, b):
    return RGBColor(r, g, b)

def add_rect(slide, x, y, w, h, fill_color, line_color=None, line_width=Pt(0)):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape

def add_text_box(slide, text, x, y, w, h,
                 font_size=14, bold=False, italic=False,
                 color=WHITE, align=PP_ALIGN.LEFT,
                 font_name="Calibri", wrap=True):
    txBox = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    txBox.word_wrap = wrap
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font_name
    return txBox

def add_multiline(slide, lines, x, y, w, h,
                  font_size=13, color=WHITE, align=PP_ALIGN.LEFT,
                  font_name="Calibri", line_spacing=None):
    """lines = list of (text, bold, color, font_size)"""
    txBox = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    txBox.word_wrap = True
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for item in lines:
        if isinstance(item, str):
            text, bold, col, fs = item, False, color, font_size
        else:
            text = item.get('text', '')
            bold = item.get('bold', False)
            col  = item.get('color', color)
            fs   = item.get('size', font_size)
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = text
        run.font.size = Pt(fs)
        run.font.bold = bold
        run.font.color.rgb = col
        run.font.name = font_name
    return txBox

def set_bg(slide, color):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_title_bar(slide, title_text, icon=""):
    """Standard title for content slides"""
    # Gold side accent
    add_rect(slide, 0.35, 0.18, 0.06, 0.5, GOLD)
    # Title
    add_text_box(slide, (icon + "  " if icon else "") + title_text,
                 0.5, 0.15, 9.1, 0.6,
                 font_size=22, bold=True, color=WHITE)

def add_capture_box(slide, x, y, w, h, label):
    """Dashed gold rectangle = espace capture"""
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY2
    shape.line.color.rgb = GOLD
    shape.line.width = Pt(1.2)
    # dashed line via XML
    ln = shape.line._ln
    prstDash = etree.SubElement(ln, qn('a:prstDash'))
    prstDash.set('val', 'dash')
    # label
    add_text_box(slide, label, x+0.05, y + h/2 - 0.18, w-0.1, 0.36,
                 font_size=9, italic=True, color=GOLD, align=PP_ALIGN.CENTER)

def card(slide, x, y, w, h, bg=NAVY):
    add_rect(slide, x, y, w, h, bg)

# ══════════════════════════════════════════════
# SLIDE 1 — PAGE DE GARDE
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)

add_rect(sl, 0, 0, 10, 0.07, GOLD)
add_rect(sl, 0, 5.555, 10, 0.07, GOLD)

add_text_box(sl, "CAR FACTORY", 0.5, 1.1, 9, 0.9,
             font_size=48, bold=True, color=GOLD, align=PP_ALIGN.CENTER, font_name="Calibri")
add_text_box(sl, "Plateforme de Gestion Automobile", 0.5, 1.95, 9, 0.45,
             font_size=19, color=WHITE, align=PP_ALIGN.CENTER)
add_rect(sl, 3.8, 2.48, 2.4, 0.04, GOLD)
add_text_box(sl, "Projet de Fin d'Année — PFA", 0.5, 2.55, 9, 0.35,
             font_size=13, italic=True, color=LIGHT, align=PP_ALIGN.CENTER)

add_rect(sl, 1.5, 3.1, 7, 1.85, NAVY)

info = [
    {'text': 'Réalisé par :', 'bold': True, 'color': GOLD, 'size': 12},
    {'text': '   Tlili Nadhem  &  Ahmed Aziz Ben Adda', 'bold': False, 'color': WHITE, 'size': 12},
    {'text': ' ', 'bold': False, 'color': WHITE, 'size': 6},
    {'text': 'Encadrant :', 'bold': True, 'color': GOLD, 'size': 12},
    {'text': '   M. Slim Abbes', 'bold': False, 'color': WHITE, 'size': 12},
    {'text': ' ', 'bold': False, 'color': WHITE, 'size': 6},
    {'text': 'École : Sesame   |   Année académique : 2025 / 2026', 'bold': False, 'color': LIGHTER, 'size': 11},
]
add_multiline(sl, info, 2.0, 3.2, 6, 1.65, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════
# SLIDE 2 — SOMMAIRE
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Sommaire")

sections = [
    ("01", "Présentation du projet"),
    ("02", "Problématique"),
    ("03", "Étude de l'existant"),
    ("04", "Objectifs"),
    ("05", "Analyse des besoins — Diagramme UML"),
    ("06", "Fonctionnalités principales"),
    ("07", "Technologies & Architecture"),
    ("08", "Modèle de données"),
    ("09", "Démonstration"),
    ("10", "Difficultés & Solutions"),
    ("11", "Résultats & Conclusion"),
    ("12", "Perspectives futures"),
]

cols = [sections[:6], sections[6:]]
for ci, col in enumerate(cols):
    cx = 0.4 + ci * 5.0
    for ri, (num, label) in enumerate(col):
        ry = 1.0 + ri * 0.72
        add_rect(sl, cx, ry, 0.45, 0.45, GOLD)
        add_text_box(sl, num, cx, ry, 0.45, 0.45,
                     font_size=11, bold=True, color=DARK, align=PP_ALIGN.CENTER)
        add_rect(sl, cx + 0.5, ry + 0.05, 4.2, 0.36, NAVY)
        add_text_box(sl, label, cx + 0.55, ry + 0.04, 4.1, 0.38,
                     font_size=12, color=WHITE)

# ══════════════════════════════════════════════
# SLIDE 3 — PRÉSENTATION DU PROJET
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Présentation du Projet")

add_text_box(sl, "Car Factory est une plateforme web complète dédiée à la gestion "
             "d'une concession automobile, développée dans le cadre du PFA 2025/2026.",
             0.4, 0.9, 9.2, 0.55, font_size=12, color=LIGHTER, italic=True)

cards_data = [
    ("🎯", "Contexte", "Digitalisation du secteur automobile tunisien — gestion manuelle → plateforme intégrée"),
    ("📦", "Solution", "Système tout-en-un : vente, location, réparation, accessoires, pièces, RDV, paiements"),
    ("👥", "Utilisateurs", "4 profils : Visiteur, Client, Employé, Administrateur — chacun avec son espace dédié"),
]
for i, (icon, title, desc) in enumerate(cards_data):
    cx = 0.4 + i * 3.2
    add_rect(sl, cx, 1.6, 3.0, 3.6, NAVY)
    add_rect(sl, cx, 1.6, 3.0, 0.55, RGBColor(0x16, 0x30, 0x55))
    add_text_box(sl, icon + "  " + title, cx+0.1, 1.65, 2.8, 0.45,
                 font_size=13, bold=True, color=GOLD)
    add_text_box(sl, desc, cx+0.1, 2.25, 2.8, 2.8, font_size=11, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 4 — PROBLÉMATIQUE
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Problématique")

problems = [
    ("📋", "Gestion manuelle", "Stocks, réservations et commandes gérés sur papier ou Excel → erreurs fréquentes et pertes de données"),
    ("🔧", "Suivi des réparations", "Absence de système de suivi en temps réel → clients mal informés, délais non respectés"),
    ("🚗", "Location non digitalisée", "Processus de location manuel → risque de doubles réservations et conflits de planning"),
    ("📡", "Communication fragmentée", "Aucun canal unifié entre admin, employés et clients → retards et mauvaise coordination"),
]
for i, (icon, title, desc) in enumerate(problems):
    row = i // 2
    col = i % 2
    cx = 0.35 + col * 4.95
    cy = 1.0 + row * 2.2
    add_rect(sl, cx, cy, 4.6, 1.9, NAVY)
    add_rect(sl, cx, cy, 0.07, 1.9, RED)
    add_text_box(sl, icon + "  " + title, cx+0.2, cy+0.1, 4.3, 0.45, font_size=13, bold=True, color=GOLD)
    add_text_box(sl, desc, cx+0.2, cy+0.6, 4.3, 1.2, font_size=11, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 5 — ÉTUDE DE L'EXISTANT
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Étude de l'Existant — Analyse Comparative")

from pptx.util import Inches, Pt
from pptx.oxml.ns import nsmap

# Table
headers = ["Solution", "Vente", "Location", "Réparation", "Accessoires", "Multi-rôles", "Prix"]
rows_data = [
    ["AutoManager Pro",         "✓", "✗", "✓", "✗", "Partiel", "Payant"],
    ["DealerSocket",            "✓", "✓", "✓", "✗", "✓",       "Très cher"],
    ["Solution Excel / Manuel", "≈", "✗", "✗", "✗", "✗",       "Gratuit"],
    ["Car Factory  ★",          "✓", "✓", "✓", "✓", "✓",       "Sur mesure"],
]

tbl = sl.shapes.add_table(
    len(rows_data)+1, len(headers),
    Inches(0.35), Inches(1.0), Inches(9.3), Inches(3.6)
).table

col_widths = [Inches(2.1), Inches(0.85), Inches(0.85), Inches(0.95), Inches(1.0), Inches(1.0), Inches(1.1)]
for i, cw in enumerate(col_widths):
    tbl.columns[i].width = cw

def set_cell(cell, text, bg, fg=WHITE, bold=False, align=PP_ALIGN.CENTER, size=11):
    cell.text = text
    cell.fill.solid()
    cell.fill.fore_color.rgb = bg
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    run = p.runs[0] if p.runs else p.add_run()
    run.font.color.rgb = fg
    run.font.bold = bold
    run.font.size = Pt(size)
    run.font.name = "Calibri"

# Header row
for j, h in enumerate(headers):
    set_cell(tbl.cell(0, j), h, GOLD, DARK, bold=True, size=11)

# Data rows
row_colors = [NAVY, RGBColor(0x12, 0x22, 0x40), NAVY, RGBColor(0x0d, 0x2b, 0x1a)]
check_colors = {
    "✓": GREEN, "✗": RED, "≈": ORANGE,
    "Partiel": ORANGE, "Payant": ORANGE, "Très cher": RED,
    "Gratuit": GREEN, "Sur mesure": GREEN, "★": GOLD,
}
for i, row in enumerate(rows_data):
    bg = row_colors[i % len(row_colors)]
    is_last = (i == len(rows_data) - 1)
    row_bg = RGBColor(0x0d, 0x2b, 0x1a) if is_last else bg
    for j, val in enumerate(row):
        fg = WHITE
        if j > 0 and val in check_colors:
            fg = check_colors[val]
        bold = is_last
        align = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
        set_cell(tbl.cell(i+1, j), val, row_bg, fg, bold=bold, align=align, size=11)

add_text_box(sl, "★  Car Factory couvre l'ensemble des besoins en une seule plateforme intégrée et sur mesure",
             0.35, 4.7, 9.3, 0.4, font_size=11, bold=True, color=GOLD, italic=True)

# ══════════════════════════════════════════════
# SLIDE 6 — OBJECTIFS
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Objectifs du Projet")

# Left column — Fonctionnels
add_rect(sl, 0.35, 1.0, 4.5, 4.3, NAVY)
add_rect(sl, 0.35, 1.0, 4.5, 0.45, RGBColor(0x16, 0x30, 0x55))
add_text_box(sl, "⚙  Objectifs Fonctionnels", 0.45, 1.03, 4.3, 0.4, font_size=12, bold=True, color=GOLD)

func_items = [
    "Gestion catalogue voitures (vente + location)",
    "Réservation avec contrôle anti-doublon",
    "Suivi des réparations en temps réel",
    "Gestion accessoires et pièces de rechange",
    "Tableau de bord administrateur complet",
    "Notifications et alertes automatiques",
]
for i, item in enumerate(func_items):
    add_rect(sl, 0.45, 1.55 + i*0.52, 0.12, 0.12, GOLD)
    add_text_box(sl, item, 0.65, 1.5 + i*0.52, 4.1, 0.45, font_size=11, color=LIGHTER)

# Right column — Non-fonctionnels
add_rect(sl, 5.15, 1.0, 4.5, 4.3, NAVY)
add_rect(sl, 5.15, 1.0, 4.5, 0.45, RGBColor(0x16, 0x30, 0x55))
add_text_box(sl, "🛡  Objectifs Non-Fonctionnels", 5.25, 1.03, 4.3, 0.4, font_size=12, bold=True, color=GOLD)

nf_items = [
    ("🔒", "Sécurité", "Authentification JWT + gestion des rôles"),
    ("⚡", "Performance", "API REST optimisée, requêtes DB indexées"),
    ("📱", "Responsive", "Interface adaptée mobile, tablette, desktop"),
    ("📈", "Scalabilité", "Architecture modulaire Django, Docker-ready"),
]
for i, (icon, title, desc) in enumerate(nf_items):
    add_rect(sl, 5.25, 1.55 + i*0.96, 4.25, 0.85, RGBColor(0x0a, 0x16, 0x28))
    add_text_box(sl, icon + "  " + title, 5.4, 1.58 + i*0.96, 4.0, 0.35, font_size=12, bold=True, color=WHITE)
    add_text_box(sl, desc, 5.4, 1.92 + i*0.96, 4.0, 0.4, font_size=10, color=LIGHT)

# ══════════════════════════════════════════════
# SLIDE 7 — DIAGRAMME UML
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Analyse des Besoins — Diagramme des Cas d'Utilisation")

add_capture_box(sl, 0.35, 0.9, 9.3, 4.4, "[ Insérer ici le diagramme UML des cas d'utilisation ]")

legend = [
    ("Visiteur", RGBColor(0x8b, 0x5c, 0xf6)),
    ("Client", RGBColor(0x3b, 0x82, 0xf6)),
    ("Employé", GREEN),
    ("Administrateur", ORANGE),
]
lx = 0.5
for name, col in legend:
    add_rect(sl, lx, 5.2, 0.15, 0.15, col)
    add_text_box(sl, name, lx+0.2, 5.17, 1.6, 0.22, font_size=9, color=LIGHTER)
    lx += 2.1

# ══════════════════════════════════════════════
# SLIDE 8 — FONCTIONNALITÉS PARTIE 1
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Fonctionnalités Principales — Partie 1")

f1 = [
    ("🚗", "Gestion des Voitures", GOLD, [
        "Catalogue filtrable (marque, prix, type...)",
        "Fiche détaillée avec galerie photos",
        "Upload d'images multiples",
        "Gestion statuts (vente / location)",
    ]),
    ("📅", "Location de Véhicules", RGBColor(0x3b, 0x82, 0xf6), [
        "Calendrier de disponibilité en temps réel",
        "Système anti-double réservation",
        "Tarification journalière configurable",
        "Historique des locations client",
    ]),
    ("🔧", "Réparations Auto", RGBColor(0x22, 0xc5, 0x5e), [
        "Demande de réparation en ligne",
        "Suivi du statut en temps réel",
        "Assignation à un technicien",
        "Devis et historique d'interventions",
    ]),
]
for i, (icon, title, col, items) in enumerate(f1):
    cx = 0.35 + i * 3.22
    add_rect(sl, cx, 0.95, 3.05, 4.35, NAVY)
    add_rect(sl, cx, 0.95, 3.05, 0.5, RGBColor(0x12, 0x28, 0x45))
    add_rect(sl, cx, 0.95, 0.07, 0.5, col)
    add_text_box(sl, icon + "  " + title, cx+0.15, 0.98, 2.85, 0.44, font_size=12, bold=True, color=col)
    for j, item in enumerate(items):
        add_rect(sl, cx+0.15, 1.58 + j*0.72, 0.1, 0.1, col)
        add_text_box(sl, item, cx+0.32, 1.52 + j*0.72, 2.65, 0.6, font_size=10, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 9 — FONCTIONNALITÉS PARTIE 2
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Fonctionnalités Principales — Partie 2")

f2 = [
    ("🛍️", "Boutique en Ligne", ORANGE, [
        "Catalogue accessoires + pièces",
        "Photos produits haute qualité",
        "Panier & commandes en ligne",
        "Gestion des stocks avec alertes",
    ]),
    ("📋", "Rendez-vous", RGBColor(0x06, 0xb6, 0xd4), [
        "Prise de RDV en ligne 24h/24",
        "Créneaux disponibles en temps réel",
        "Confirmation & rappels automatiques",
        "Historique des rendez-vous",
    ]),
    ("👥", "Administration", PURPLE, [
        "Dashboard KPIs temps réel",
        "Gestion multi-rôles (4 profils)",
        "Statistiques et rapports",
        "Gestion employés & clients",
    ]),
]
for i, (icon, title, col, items) in enumerate(f2):
    cx = 0.35 + i * 3.22
    add_rect(sl, cx, 0.95, 3.05, 4.35, NAVY)
    add_rect(sl, cx, 0.95, 3.05, 0.5, RGBColor(0x12, 0x28, 0x45))
    add_rect(sl, cx, 0.95, 0.07, 0.5, col)
    add_text_box(sl, icon + "  " + title, cx+0.15, 0.98, 2.85, 0.44, font_size=12, bold=True, color=col)
    for j, item in enumerate(items):
        add_rect(sl, cx+0.15, 1.58 + j*0.72, 0.1, 0.1, col)
        add_text_box(sl, item, cx+0.32, 1.52 + j*0.72, 2.65, 0.6, font_size=10, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 10 — TECHNOLOGIES
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Technologies Utilisées")

tech_cols = [
    ("⚙  Backend", GOLD, ["Django 4.x", "Django REST Framework", "Python 3.11", "JWT (SimpleJWT)", "Celery (tâches async)"]),
    ("🎨  Frontend", RGBColor(0x3b, 0x82, 0xf6), ["HTML5 / CSS3", "Bootstrap 5", "JavaScript ES6", "Fetch API", "Chart.js"]),
    ("🗃  Base de données", GREEN, ["SQLite (développement)", "PostgreSQL (production)", "Django ORM", "Migrations", "Indexes optimisés"]),
    ("🚀  Déploiement", ORANGE, ["Docker / Docker Compose", "Nginx (reverse proxy)", "Whitenoise (static)", "Git / GitHub", ".env (config)"]),
]
for i, (title, col, items) in enumerate(tech_cols):
    cx = 0.35 + i * 2.35
    add_rect(sl, cx, 0.95, 2.2, 4.35, NAVY)
    add_rect(sl, cx, 0.95, 2.2, 0.45, RGBColor(0x12, 0x28, 0x45))
    add_text_box(sl, title, cx+0.1, 0.98, 2.0, 0.4, font_size=11, bold=True, color=col)
    for j, item in enumerate(items):
        add_rect(sl, cx+0.12, 1.55+j*0.72, 0.08, 0.08, col)
        add_text_box(sl, item, cx+0.27, 1.5+j*0.72, 1.85, 0.6, font_size=10, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 11 — ARCHITECTURE
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Architecture du Système")

layers = [
    ("🖥  Couche Présentation", "Navigateur Web — Templates HTML/CSS/JS — Bootstrap 5", RGBColor(0x3b, 0x82, 0xf6)),
    ("⚙  Couche Métier", "Django Backend — Views — Serializers — Models — JWT Auth", GOLD),
    ("🗃  Couche Données", "Base de données PostgreSQL — Django ORM — Stockage Media", GREEN),
]
arrow = "⬇  HTTP / HTTPS — REST API JSON"

for i, (title, desc, col) in enumerate(layers):
    y = 1.05 + i * 1.45
    add_rect(sl, 0.5, y, 9.0, 1.1, NAVY)
    add_rect(sl, 0.5, y, 0.08, 1.1, col)
    add_text_box(sl, title, 0.7, y+0.1, 8.7, 0.4, font_size=13, bold=True, color=col)
    add_text_box(sl, desc, 0.7, y+0.55, 8.7, 0.45, font_size=11, color=LIGHTER)
    if i < len(layers)-1:
        add_text_box(sl, arrow, 0.5, y+1.12, 9.0, 0.28, font_size=10, color=LIGHT, align=PP_ALIGN.CENTER, italic=True)

add_text_box(sl, "Architecture MVC — Séparation claire des responsabilités — API REST stateless — Scalable horizontalement",
             0.5, 5.25, 9.0, 0.25, font_size=9, color=LIGHT, italic=True, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════
# SLIDE 12 — MODÈLE DE DONNÉES
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Modèle de Données — Entités Principales")

headers2 = ["Entité", "Attributs clés", "Relations"]
rows2 = [
    ["Car", "marque, modèle, prix, statut, photos, slug", "→ Rental, Order, Review, CarImage"],
    ["Rental", "start_date, end_date, tarif, statut", "← Car,  ← User"],
    ["Repair", "description, statut, technicien, devis", "← User (client),  ← Employee"],
    ["Accessory / Part", "nom, prix, stock, image, référence", "→ Order, → OrderItem"],
    ["User", "rôle, email, téléphone, token JWT", "→ Rental, Repair, Order, Review"],
    ["Order", "articles, total, statut, adresse", "← User,  ← Accessory / Part"],
]
tbl2 = sl.shapes.add_table(
    len(rows2)+1, 3,
    Inches(0.35), Inches(1.0), Inches(9.3), Inches(4.35)
).table
tbl2.columns[0].width = Inches(1.8)
tbl2.columns[1].width = Inches(4.2)
tbl2.columns[2].width = Inches(3.3)

for j, h in enumerate(headers2):
    set_cell(tbl2.cell(0, j), h, GOLD, DARK, bold=True, size=11)

row_bgs2 = [NAVY, RGBColor(0x0d, 0x1f, 0x38)]
for i, row in enumerate(rows2):
    bg = row_bgs2[i % 2]
    for j, val in enumerate(row):
        align = PP_ALIGN.LEFT
        col_fg = GOLD if j == 0 else (LIGHTER if j == 1 else LIGHT)
        bold = (j == 0)
        set_cell(tbl2.cell(i+1, j), val, bg, col_fg, bold=bold, align=align, size=10)

# ══════════════════════════════════════════════
# SLIDE 13 — DÉMO ADMIN (3 captures)
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Démonstration — Interface Administration")

add_text_box(sl, "Interface d'administration complète avec tableaux de bord en temps réel",
             0.35, 0.85, 9.3, 0.3, font_size=11, italic=True, color=LIGHT)

add_capture_box(sl, 0.35, 1.25, 4.55, 3.9, "[ CAPTURE 1 : Dashboard admin — statistiques & KPIs ]")
add_capture_box(sl, 5.1,  1.25, 2.35, 1.85, "[ CAPTURE 2 : Gestion voitures ]")
add_capture_box(sl, 7.55, 1.25, 2.1,  1.85, "[ CAPTURE 3 : Gestion commandes ]")
add_capture_box(sl, 5.1,  3.3,  4.55, 1.85, "[ CAPTURE 4 : Gestion des locations ]")

# ══════════════════════════════════════════════
# SLIDE 14 — DÉMO CATALOGUE & LOCATION
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Démonstration — Catalogue & Location")

add_text_box(sl, "Expérience client intuitive — filtres avancés, réservation en ligne, calendrier de disponibilité",
             0.35, 0.85, 9.3, 0.3, font_size=11, italic=True, color=LIGHT)

add_capture_box(sl, 0.35, 1.25, 4.55, 3.9,  "[ CAPTURE 5 : Page d'accueil — Hero section ]")
add_capture_box(sl, 5.1,  1.25, 4.55, 1.85, "[ CAPTURE 6 : Catalogue voitures avec filtres ]")
add_capture_box(sl, 5.1,  3.3,  4.55, 1.85, "[ CAPTURE 7 : Page location — calendrier disponibilité ]")

# ══════════════════════════════════════════════
# SLIDE 15 — DÉMO BOUTIQUE & RÉPARATIONS
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Démonstration — Boutique & Réparations")

add_text_box(sl, "Boutique complète avec images produits — gestion réparations de bout en bout",
             0.35, 0.85, 9.3, 0.3, font_size=11, italic=True, color=LIGHT)

add_capture_box(sl, 0.35, 1.25, 3.0, 1.8, "[ CAPTURE 8 : Accessoires ]")
add_capture_box(sl, 3.55, 1.25, 3.0, 1.8, "[ CAPTURE 9 : Pièces de rechange ]")
add_capture_box(sl, 6.75, 1.25, 2.9, 1.8, "[ CAPTURE 10 : Profil client ]")
add_capture_box(sl, 0.35, 3.2,  4.55, 1.95, "[ CAPTURE 11 : Formulaire réparation ]")
add_capture_box(sl, 5.1,  3.2,  4.55, 1.95, "[ CAPTURE 12 : Suivi réparation en temps réel ]")

# ══════════════════════════════════════════════
# SLIDE 16 — DIFFICULTÉS
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Difficultés Rencontrées")

difficulties = [
    ("🔴", "Upload d'images multipart", "Backend/Frontend",
     "Les vues Django REST ne parsaient pas les FormData — images ignorées silencieusement"),
    ("🔴", "Chevauchements de dates location", "Backend / Logique",
     "Détecter et bloquer les réservations qui se chevauchent sur une même voiture"),
    ("🟡", "Synchronisation statut voiture", "Logique métier",
     "Une voiture réservée devait disparaître du catalogue location sans changer de statut global"),
    ("🟡", "Gestion des rôles et permissions", "Sécurité",
     "Contrôler finement l'accès aux endpoints selon le rôle utilisateur (admin/employé/client)"),
    ("🟡", "Cohérence données inter-modules", "Architecture",
     "Garantir la cohérence entre modules (voiture, location, réparation, commande) avec des FK"),
]
for i, (dot, title, domain, desc) in enumerate(difficulties):
    y = 1.0 + i * 0.9
    add_rect(sl, 0.35, y, 9.3, 0.8, NAVY)
    add_rect(sl, 0.35, y, 0.07, 0.8, RED if dot == "🔴" else ORANGE)
    add_text_box(sl, title, 0.55, y+0.05, 5.5, 0.32, font_size=12, bold=True, color=WHITE)
    add_text_box(sl, domain, 5.9, y+0.05, 3.6, 0.32, font_size=10, bold=True,
                 color=RED if dot == "🔴" else ORANGE, align=PP_ALIGN.RIGHT)
    add_text_box(sl, desc, 0.55, y+0.4, 8.95, 0.34, font_size=10, color=LIGHT)

# ══════════════════════════════════════════════
# SLIDE 17 — SOLUTIONS
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Solutions Apportées")

solutions = [
    ("Upload images", "Ajout de MultiPartParser + FormParser sur toutes les vues d'écriture (Create, Manage) → images lues depuis request.FILES"),
    ("Chevauchements dates", "Algorithme : start_date__lt=end_date & end_date__gt=start_date + validation dans le serializer à la création"),
    ("Filtre voitures location", "Paramètres start_date / end_date dans CarListView → exclusion dynamique des voitures avec réservation active"),
    ("Gestion des rôles", "Permissions Django personnalisées : IsAdminUser, IsEmployeeOrAdmin → décorées sur chaque vue API"),
    ("Cohérence inter-modules", "Relations ForeignKey Django avec on_delete approprié + transactions atomiques pour opérations critiques"),
]
for i, (prob, sol) in enumerate(solutions):
    y = 1.0 + i * 0.88
    add_rect(sl, 0.35, y, 9.3, 0.78, NAVY)
    add_rect(sl, 0.35, y, 0.07, 0.78, GREEN)
    add_text_box(sl, "✔  " + prob, 0.55, y+0.05, 2.8, 0.32, font_size=11, bold=True, color=GREEN)
    add_text_box(sl, "→  " + sol, 0.55, y+0.4, 8.95, 0.35, font_size=10, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 18 — RÉSULTATS
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Résultats Obtenus")

stats = [
    ("15+", "Modules\nfonctionnels", GOLD),
    ("4",   "Rôles\nutilisateurs", RGBColor(0x3b, 0x82, 0xf6)),
    ("30+", "Endpoints\nAPI REST", GREEN),
    ("0",   "Doubles\nréservations", RED),
]
for i, (num, label, col) in enumerate(stats):
    cx = 0.35 + i * 2.4
    add_rect(sl, cx, 1.0, 2.2, 2.0, NAVY)
    add_rect(sl, cx, 1.0, 2.2, 0.06, col)
    add_text_box(sl, num, cx, 1.2, 2.2, 0.85, font_size=40, bold=True, color=col, align=PP_ALIGN.CENTER)
    add_text_box(sl, label, cx, 2.0, 2.2, 0.65, font_size=10, color=LIGHTER, align=PP_ALIGN.CENTER)

achieved = [
    "Interface responsive — mobile, tablette, desktop",
    "Upload et affichage des images pour voitures, accessoires et pièces de rechange",
    "Calendrier de disponibilité avec filtre dynamique par dates",
    "Système de notifications en temps réel",
    "Docker-ready — déploiement simplifié",
    "Documentation API (Swagger / drf-spectacular)",
]
add_rect(sl, 0.35, 3.15, 9.3, 2.2, NAVY)
add_text_box(sl, "✅  Fonctionnalités livrées :", 0.5, 3.2, 4.0, 0.35, font_size=11, bold=True, color=GOLD)
for i, item in enumerate(achieved):
    col_idx = i // 3
    row_idx = i % 3
    cx = 0.55 + col_idx * 4.6
    cy = 3.6 + row_idx * 0.55
    add_rect(sl, cx, cy+0.1, 0.1, 0.1, GREEN)
    add_text_box(sl, item, cx+0.2, cy+0.03, 4.2, 0.44, font_size=10, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 19 — CONCLUSION
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Conclusion")

concl = [
    ("🏆", "Projet complet", "Car Factory couvre l'intégralité du cycle de vie d'une concession automobile — de la vente à la réparation en passant par la location et la boutique."),
    ("🏗", "Architecture solide", "L'architecture Django REST Framework + Frontend découplé garantit la maintenabilité, l'extensibilité et la séparation des responsabilités."),
    ("📚", "Compétences acquises", "Ce PFA a permis de maîtriser : API REST, upload fichiers multipart, logique métier complexe, gestion des rôles, sécurité JWT et déploiement Docker."),
]
for i, (icon, title, desc) in enumerate(concl):
    y = 1.1 + i * 1.45
    add_rect(sl, 0.35, y, 9.3, 1.25, NAVY)
    add_rect(sl, 0.35, y, 0.07, 1.25, GOLD)
    add_text_box(sl, icon + "  " + title, 0.55, y+0.1, 8.7, 0.4, font_size=13, bold=True, color=GOLD)
    add_text_box(sl, desc, 0.55, y+0.55, 8.7, 0.62, font_size=11, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 20 — PERSPECTIVES
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)
add_title_bar(sl, "Perspectives Futures")

perspectives = [
    ("📱", "Application Mobile", "Développement d'une app React Native (iOS & Android) avec synchronisation temps réel", RGBColor(0x3b, 0x82, 0xf6)),
    ("🤖", "Intelligence Artificielle", "Recommandations personnalisées de voitures basées sur l'historique client (ML)", GOLD),
    ("💬", "Chat en Temps Réel", "Module de messagerie WebSocket entre clients et agents commerciaux", GREEN),
    ("📊", "Analytics Avancés", "Tableau de bord Business Intelligence avec prévisions de ventes et KPIs avancés", ORANGE),
    ("🌐", "Multilingue", "Support arabe / français / anglais avec i18n Django et RTL pour l'arabe", PURPLE),
    ("💳", "Paiement en Ligne", "Intégration passerelles Stripe et Flouci (paiement local tunisien)", RGBColor(0xec, 0x48, 0x99)),
]
for i, (icon, title, desc, col) in enumerate(perspectives):
    row = i // 3
    ci  = i % 3
    cx  = 0.35 + ci * 3.22
    cy  = 1.05 + row * 2.2
    add_rect(sl, cx, cy, 3.05, 1.95, NAVY)
    add_rect(sl, cx, cy, 3.05, 0.06, col)
    add_text_box(sl, icon + "  " + title, cx+0.12, cy+0.15, 2.85, 0.38, font_size=11, bold=True, color=col)
    add_text_box(sl, desc, cx+0.12, cy+0.6, 2.85, 1.2, font_size=10, color=LIGHTER)

# ══════════════════════════════════════════════
# SLIDE 21 — MERCI / QUESTIONS
# ══════════════════════════════════════════════
sl = prs.slides.add_slide(blank_layout)
set_bg(sl, DARK)

add_rect(sl, 0, 0, 10, 0.07, GOLD)
add_rect(sl, 0, 5.555, 10, 0.07, GOLD)

add_text_box(sl, "Merci pour votre attention", 0.5, 1.3, 9, 0.75,
             font_size=38, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_rect(sl, 3.5, 2.15, 3.0, 0.05, GOLD)
add_text_box(sl, "Des questions ?", 0.5, 2.3, 9, 0.55,
             font_size=22, color=GOLD, align=PP_ALIGN.CENTER, italic=True)

add_rect(sl, 1.8, 3.2, 6.4, 1.8, NAVY)
footer_info = [
    {'text': 'Tlili Nadhem  &  Ahmed Aziz Ben Adda', 'bold': True, 'color': WHITE, 'size': 13},
    {'text': ' ', 'bold': False, 'color': WHITE, 'size': 6},
    {'text': 'Encadrant : M. Slim Abbes', 'bold': False, 'color': LIGHT, 'size': 11},
    {'text': 'École Sesame  —  PFA 2025/2026', 'bold': False, 'color': LIGHT, 'size': 11},
]
add_multiline(sl, footer_info, 1.8, 3.3, 6.4, 1.6, align=PP_ALIGN.CENTER)

# ── SAUVEGARDE ────────────────────────────────
output = r"C:\Users\nadhe\Desktop\car-factory\Car_Factory_Presentation.pptx"
prs.save(output)
print("OK - Presentation generated: " + output)
print("Slides: " + str(len(prs.slides)))
