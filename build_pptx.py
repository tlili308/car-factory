# -*- coding: utf-8 -*-
"""Génère la présentation de soutenance Car Factory."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
import os

DOCS = r"C:\Users\nadhe\Desktop\car-factory\docs"

# ---- Palette ----
NAVY_D = RGBColor(0x0F, 0x17, 0x29)   # fond sombre
NAVY   = RGBColor(0x1E, 0x27, 0x61)   # bleu profond
ICE    = RGBColor(0xCA, 0xDC, 0xFC)   # bleu glace
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
RED    = RGBColor(0xE6, 0x39, 0x46)   # accent automobile
LIGHT  = RGBColor(0xF4, 0xF6, 0xFB)   # fond clair
INK    = RGBColor(0x1A, 0x22, 0x38)   # texte sombre
MUTED  = RGBColor(0x64, 0x74, 0x8B)   # texte gris
CARD   = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)

HFONT = "Georgia"
BFONT = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5


def slide(bg=LIGHT):
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    r.fill.solid(); r.fill.fore_color.rgb = bg
    r.line.fill.background()
    r.shadow.inherit = False
    return s


def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt


def box(s, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE, radius=None):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line; sp.line.width = Pt(lw)
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    return sp


def text(s, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space_after=4, line_spacing=1.0):
    """runs: list of paragraphs; each paragraph is list of (txt, size, color, bold, italic, font)."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        for (t, sz, col, bold, ital, fn) in para:
            r = p.add_run(); r.text = t
            r.font.size = Pt(sz); r.font.color.rgb = col
            r.font.bold = bold; r.font.italic = ital; r.font.name = fn
    return tb


def R(t, sz, col, bold=False, ital=False, fn=BFONT):
    return (t, sz, col, bold, ital, fn)


def bullets(s, x, y, w, h, items, size=15, color=INK, gap=8, dot=RED, lh=1.12):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap); p.line_spacing = lh
        if isinstance(it, tuple):
            head, rest = it
        else:
            head, rest = None, it
        rd = p.add_run(); rd.text = "›  "
        rd.font.size = Pt(size + 1); rd.font.bold = True; rd.font.color.rgb = dot; rd.font.name = BFONT
        if head:
            rh = p.add_run(); rh.text = head + "  "
            rh.font.size = Pt(size); rh.font.bold = True; rh.font.color.rgb = color; rh.font.name = BFONT
        rt = p.add_run(); rt.text = rest
        rt.font.size = Pt(size); rt.font.color.rgb = color if not head else MUTED; rt.font.name = BFONT
    return tb


def header(s, num, title, sub=None):
    """En-tête standard slide de contenu."""
    # pastille numéro
    c = box(s, 0.62, 0.55, 0.46, 0.46, fill=NAVY, shape=MSO_SHAPE.OVAL)
    text(s, 0.62, 0.55, 0.46, 0.46, [[R(f"{num:02d}", 16, WHITE, True, fn=HFONT)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 1.25, 0.5, 9.5, 0.7, [[R(title, 30, INK, True, fn=HFONT)]], anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        text(s, 1.27, 1.12, 11.4, 0.4, [[R(sub, 13, MUTED, False, True)]])
    # petit trait d'accent court (motif discret, pas une ligne sous le titre pleine largeur)
    box(s, 0.62, 1.18, 0.55, 0.06, fill=RED)
    # filière footer
    text(s, 10.4, 6.95, 2.7, 0.4, [[R("Car Factory  ·  Sésame", 9, MUTED)]], align=PP_ALIGN.RIGHT)
    text(s, 0.62, 6.95, 3.0, 0.4, [[R(f"{num} / 14", 9, MUTED)]])


def card(s, x, y, w, h, accent=RED):
    box(s, x, y, w, h, fill=CARD, line=BORDER, lw=1)
    box(s, x, y, 0.07, h, fill=accent)


def chip(s, x, y, w, h, label, fill, fg=WHITE, size=12, bold=True):
    b = box(s, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
    text(s, x, y, w, h, [[R(label, size, fg, bold)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return b


def connector(s, x1, y1, x2, y2, color=NAVY, w=1.75):
    cn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cn.line.color.rgb = color; cn.line.width = Pt(w)
    cn.shadow.inherit = False
    # flèche
    le = cn.line._get_or_add_ln()
    tail = le.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'})
    le.append(tail)
    return cn


# ============================================================
# SLIDE 1 — Page de garde
# ============================================================
s = slide(NAVY_D)
# accents géométriques discrets
box(s, 0, 0, 0.18, SH, fill=RED)
box(s, 11.2, -1.5, 4.5, 4.5, fill=NAVY, shape=MSO_SHAPE.OVAL)
box(s, 12.0, 5.0, 3.6, 3.6, fill=RGBColor(0x16,0x20,0x3A), shape=MSO_SHAPE.OVAL)
text(s, 1.0, 0.85, 8.0, 0.5, [[R("SOUTENANCE DE PROJET DE FIN D'ÉTUDES", 14, ICE, True)]])
text(s, 0.95, 1.7, 11.0, 1.0, [[R("CAR FACTORY", 60, WHITE, True, fn=HFONT)]])
text(s, 1.0, 2.75, 11.2, 0.7,
     [[R("Plateforme web e-commerce automobile — vente, location, réparation & pièces", 18, ICE, False, True)]])
box(s, 1.0, 3.55, 3.4, 0.055, fill=RED)
# bloc infos
ix = 1.0
text(s, ix, 3.95, 5.6, 0.4, [[R("PRÉSENTÉ PAR", 11, RED, True)]])
text(s, ix, 4.25, 6.0, 0.8, [[R("Nadhem Tlili", 19, WHITE, True)],
                              [R("Ahmed Aziz Ben Adda", 19, WHITE, True)]], space_after=2)
text(s, ix, 5.35, 5.6, 0.4, [[R("ENCADRÉ PAR", 11, RED, True)]])
text(s, ix, 5.62, 6.0, 0.4, [[R("M. Slim Abbes", 17, WHITE, True)]])
# colonne droite
jx = 7.6
text(s, jx, 3.95, 5.0, 0.4, [[R("ÉTABLISSEMENT", 11, RED, True)]])
text(s, jx, 4.25, 5.2, 0.6, [[R("Sésame", 19, WHITE, True)],
                             [R("École d'ingénierie & de management", 12, ICE)]], space_after=2)
text(s, jx, 5.35, 5.0, 0.4, [[R("DATE DE SOUTENANCE", 11, RED, True)]])
text(s, jx, 5.62, 5.0, 0.4, [[R("15 mai 2026", 17, WHITE, True)]])
text(s, 1.0, 6.7, 11.0, 0.4,
     [[R("Django · Django REST Framework · PostgreSQL · Redis · Bootstrap 5 · Docker", 11, MUTED, False, True)]])
notes(s, "Bonjour, nous sommes Nadhem Tlili et Ahmed Aziz Ben Adda. Nous vous présentons aujourd'hui "
         "notre projet de fin d'études : Car Factory, une plateforme web e-commerce dédiée à l'automobile. "
         "Ce projet a été réalisé sous l'encadrement de M. Slim Abbes. La présentation durera environ 15 minutes "
         "et sera suivie d'une démonstration. Nous aborderons le contexte, les objectifs, l'architecture technique, "
         "les fonctionnalités et les résultats obtenus.")

# ============================================================
# SLIDE 2 — Introduction
# ============================================================
s = slide()
header(s, 1, "Introduction", "Contexte du projet et motivations")
text(s, 0.62, 1.5, 6.2, 2.6,
     [[R("Un secteur automobile encore peu digitalisé", 18, NAVY, True, fn=HFONT)],
      [R("", 6, INK)],
      [R("La majorité des concessionnaires et garages gèrent encore la vente, "
         "la location et la réparation sur des outils séparés (téléphone, papier, "
         "tableurs). Le client n'a aucune vue unifiée ni suivi en ligne.", 14.5, MUTED)]],
     space_after=4)
# 3 cartes contexte
cx = [(7.05, "01", "Expérience fragmentée", "Achat, location et réparation gérés sur des canaux distincts."),
      (7.05+0.0, None, None, None)]
items = [
    ("Expérience fragmentée", "Achat, location, réparation et accessoires gérés sur des canaux séparés."),
    ("Aucun suivi en temps réel", "Le client ne peut pas suivre sa commande, sa réparation ou sa disponibilité."),
    ("Gestion interne dispersée", "Stocks, employés, rendez-vous et paiements sans système central."),
]
yy = 1.5
for i, (h, d) in enumerate(items):
    card(s, 7.0, yy, 5.7, 1.15, accent=RED)
    text(s, 7.3, yy+0.13, 5.25, 0.45, [[R(h, 14.5, INK, True)]])
    text(s, 7.3, yy+0.52, 5.25, 0.55, [[R(d, 12, MUTED)]])
    yy += 1.32
# bandeau bas
box(s, 0.62, 4.35, 6.2, 1.65, fill=NAVY)
text(s, 0.95, 4.55, 5.6, 1.3,
     [[R("Notre réponse", 13, RED, True)],
      [R("Car Factory réunit tous ces services sur une "
         "seule plateforme web, accessible aux clients comme "
         "aux équipes internes.", 14, WHITE)]], space_after=6)
notes(s, "Le marché automobile reste peu digitalisé : la plupart des garages et concessionnaires utilisent "
         "des outils séparés et beaucoup de papier. Le client subit une expérience fragmentée — il doit appeler "
         "pour chaque service — et n'a aucun suivi en temps réel. En interne, la gestion des stocks, des employés "
         "et des paiements est dispersée. Car Factory répond à ce besoin en réunissant tous ces services sur une "
         "seule plateforme web, pour les clients comme pour les équipes.")

# ============================================================
# SLIDE 3 — Problématique
# ============================================================
s = slide()
header(s, 2, "Problématique", "Quel problème la plateforme résout-elle ?")
# question centrale
box(s, 0.62, 1.55, 12.1, 1.05, fill=NAVY)
text(s, 0.95, 1.55, 11.4, 1.05,
     [[R("« Comment offrir, sur un seul site, l'ensemble des services automobiles "
         "tout en gardant un suivi clair pour le client et l'équipe ? »", 17, WHITE, True, True, HFONT)]],
     anchor=MSO_ANCHOR.MIDDLE)
# deux colonnes : problèmes / conséquences
text(s, 0.62, 2.95, 6.0, 0.4, [[R("Les problèmes constatés", 16, RED, True, fn=HFONT)]])
bullets(s, 0.62, 3.4, 6.1, 3.0, [
    "Pas de catalogue en ligne ni de réservation de location",
    "Demandes de réparation par téléphone, sans historique",
    "Stocks d'accessoires et de pièces non synchronisés",
    "Aucune visibilité sur l'avancement d'une commande",
    "Paiements et factures gérés manuellement",
], size=13.5, gap=9)
text(s, 6.95, 2.95, 6.0, 0.4, [[R("Les conséquences", 16, RED, True, fn=HFONT)]])
bullets(s, 6.95, 3.4, 5.8, 3.0, [
    "Perte de clients faute de service en ligne",
    "Temps de traitement long et erreurs de saisie",
    "Ruptures de stock et ventes manquées",
    "Manque de confiance : le client n'est pas informé",
    "Difficulté à piloter l'activité (pas de statistiques)",
], size=13.5, gap=9, dot=NAVY)
notes(s, "La problématique centrale est la suivante : comment offrir sur un seul site l'ensemble des services "
         "automobiles tout en gardant un suivi clair pour le client et pour l'équipe ? Concrètement, il n'existait "
         "pas de catalogue en ligne, les réparations se faisaient par téléphone sans historique, les stocks "
         "n'étaient pas synchronisés et les paiements étaient manuels. Les conséquences : perte de clients, erreurs "
         "de saisie, ruptures de stock et aucune visibilité sur l'activité. Notre projet vise précisément à corriger "
         "ces points.")

# ============================================================
# SLIDE 4 — Objectifs du projet
# ============================================================
s = slide()
header(s, 3, "Objectifs du projet", "Objectifs principaux et fonctionnalités attendues")
text(s, 0.62, 1.5, 5.6, 0.4, [[R("Objectifs principaux", 16, RED, True, fn=HFONT)]])
goals = [
    ("Centraliser", "Réunir vente, location, réparation, accessoires et pièces."),
    ("Digitaliser", "Permettre commande, réservation et paiement 100 % en ligne."),
    ("Suivre en temps réel", "Notifications instantanées sur commandes et réparations."),
    ("Piloter", "Tableau de bord et statistiques pour l'administration."),
]
yy = 1.95
for i, (h, d) in enumerate(goals):
    box(s, 0.62, yy, 0.42, 0.42, fill=NAVY, shape=MSO_SHAPE.OVAL)
    text(s, 0.62, yy, 0.42, 0.42, [[R(str(i+1), 14, WHITE, True, fn=HFONT)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 1.2, yy-0.06, 5.0, 0.4, [[R(h, 14.5, INK, True)]])
    text(s, 1.2, yy+0.32, 5.0, 0.5, [[R(d, 12, MUTED)]])
    yy += 1.05
# colonne droite : fonctionnalités attendues (carte)
card(s, 6.7, 1.5, 6.0, 4.55, accent=NAVY)
text(s, 7.0, 1.7, 5.5, 0.4, [[R("Fonctionnalités attendues", 16, NAVY, True, fn=HFONT)]])
bullets(s, 7.0, 2.2, 5.5, 3.8, [
    "Authentification sécurisée multi-rôles",
    "Catalogue filtrable de véhicules et produits",
    "Panier unifié et paiement en ligne",
    "Réservation de location avec calendrier",
    "Demande et suivi de réparation",
    "Prise de rendez-vous en ligne",
    "Dashboard d'administration complet",
    "Notifications temps réel et factures PDF",
], size=12.8, gap=7.5)
notes(s, "Nos objectifs se résument en quatre verbes. Centraliser : réunir tous les services automobiles au même "
         "endroit. Digitaliser : permettre la commande, la réservation et le paiement entièrement en ligne. Suivre "
         "en temps réel : informer le client par notifications instantanées. Et piloter : donner à l'administration "
         "un tableau de bord avec des statistiques. À droite, les huit grandes fonctionnalités attendues, de "
         "l'authentification multi-rôles jusqu'aux factures PDF.")

# ============================================================
# SLIDE 5 — Présentation générale du site
# ============================================================
s = slide()
header(s, 4, "Présentation générale du site", "Fonctionnement global et types d'utilisateurs")
# parcours en 4 étapes
text(s, 0.62, 1.5, 8.0, 0.4, [[R("Comment ça fonctionne", 16, RED, True, fn=HFONT)]])
steps = [("Explorer", "Catalogue voitures,\naccessoires & pièces"),
         ("Choisir", "Ajout au panier,\nlocation ou réparation"),
         ("Payer", "Paiement en ligne\n+ facture PDF"),
         ("Suivre", "Notifications temps réel\njusqu'à la livraison")]
x = 0.62
for i, (h, d) in enumerate(steps):
    card(s, x, 2.0, 2.78, 1.85, accent=RED)
    box(s, x+0.22, 2.2, 0.4, 0.4, fill=NAVY, shape=MSO_SHAPE.OVAL)
    text(s, x+0.22, 2.2, 0.4, 0.4, [[R(str(i+1), 13, WHITE, True, fn=HFONT)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x+0.22, 2.68, 2.4, 0.4, [[R(h, 14.5, INK, True)]])
    text(s, x+0.22, 3.04, 2.45, 0.7, [[R(d, 11, MUTED)]], line_spacing=1.05)
    if i < 3:
        connector(s, x+2.78, 2.92, x+2.96, 2.92, color=NAVY, w=2)
    x += 2.96
# types d'utilisateurs
text(s, 0.62, 4.2, 8.0, 0.4, [[R("Trois types d'utilisateurs", 16, RED, True, fn=HFONT)]])
roles = [("CLIENT", RED, "Achats, locations, réparations, rendez-vous, avis et suivi de commandes."),
         ("EMPLOYÉ", NAVY, "Gestion des rendez-vous, des réparations, des statuts et des clients."),
         ("ADMIN", RGBColor(0x33,0x3D,0x52), "Accès total : dashboard, CRUD, statistiques et paiements.")]
x = 0.62
for label, col, desc in roles:
    card(s, x, 4.65, 3.95, 1.4, accent=col)
    chip(s, x+0.25, 4.85, 1.5, 0.42, label, col, size=11.5)
    text(s, x+0.25, 5.35, 3.5, 0.65, [[R(desc, 11.5, MUTED)]], line_spacing=1.08)
    x += 4.13
notes(s, "Le fonctionnement du site suit un parcours simple en quatre étapes : le visiteur explore le catalogue, "
         "il choisit — achat, location ou réparation — il paie en ligne et reçoit sa facture, puis il suit sa "
         "commande grâce aux notifications en temps réel. La plateforme distingue trois types d'utilisateurs avec "
         "des permissions différentes : le client, l'employé qui gère les réparations et rendez-vous, et "
         "l'administrateur qui a un accès total et le pilotage statistique.")

# ============================================================
# SLIDE 6 — Technologies utilisées
# ============================================================
s = slide()
header(s, 5, "Technologies utilisées", "La stack technique du projet")
groups = [
    ("FRONTEND", RED, ["HTML5 / CSS3", "JavaScript ES2022", "Bootstrap 5", "Templates Django"]),
    ("BACKEND", NAVY, ["Python 3.11", "Django 4.2", "Django REST Framework", "JWT (SimpleJWT)"]),
    ("BASE DE DONNÉES", RGBColor(0x0D,0x6E,0x6E), ["PostgreSQL 16", "Redis 7 (cache)", "Index & full-text", "12 modules métier"]),
    ("OUTILS & INFRA", RGBColor(0x33,0x3D,0x52), ["Docker / Compose", "Nginx + Gunicorn", "Celery + Daphne", "WebSocket Channels"]),
]
x = 0.62
cw = 2.96
for label, col, items in groups:
    card(s, x, 1.5, cw, 4.45, accent=col)
    chip(s, x+0.25, 1.72, cw-0.5, 0.5, label, col, size=12)
    yy = 2.45
    for it in items:
        box(s, x+0.28, yy+0.08, 0.1, 0.1, fill=col, shape=MSO_SHAPE.OVAL)
        text(s, x+0.5, yy-0.04, cw-0.7, 0.4, [[R(it, 12.5, INK, True)]])
        yy += 0.62
    x += cw + 0.18
# bandeau bas
box(s, 0.62, 6.15, 12.1, 0.62, fill=NAVY)
text(s, 0.95, 6.15, 11.4, 0.62,
     [[R("Architecture conteneurisée  ·  ", 12, ICE, True),
       R("7 services Docker orchestrés : PostgreSQL, Redis, Django, Daphne, Celery, Celery Beat, Nginx", 12, WHITE)]],
     anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Côté technique, la stack est moderne et professionnelle. Le frontend utilise HTML, CSS, JavaScript et "
         "Bootstrap 5, intégrés dans les templates Django. Le backend repose sur Python et Django avec Django REST "
         "Framework pour l'API, et l'authentification se fait par jetons JWT. La base de données est PostgreSQL, "
         "épaulée par Redis pour le cache et les files d'attente. Enfin, toute l'infrastructure est conteneurisée "
         "avec Docker : sept services tournent ensemble — dont Celery pour les tâches asynchrones et Daphne pour "
         "les WebSockets.")

# ============================================================
# SLIDE 7 — Architecture du système
# ============================================================
s = slide()
header(s, 6, "Architecture du système", "Vue d'ensemble des composants et de leurs échanges")

def archbox(x, y, w, h, title, sub, fill, fg=WHITE):
    box(s, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    text(s, x, y+0.1, w, 0.36, [[R(title, 13, fg, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        text(s, x, y+0.46, w, 0.34, [[R(sub, 9.5, fg)]], align=PP_ALIGN.CENTER)

# Couche 1 — Client
archbox(4.17, 1.5, 5.0, 0.85, "Navigateur Client", "HTML5 · CSS3 · JavaScript · Bootstrap 5", NAVY)
# Couche 2 — Nginx
archbox(4.17, 2.6, 5.0, 0.85, "Nginx — Reverse Proxy", "Routage HTTP/HTTPS · fichiers statiques", RGBColor(0x33,0x3D,0x52))
# Couche 3 — Serveurs d'application
archbox(2.0, 3.7, 3.8, 0.95, "Gunicorn", "API REST Django (DRF + JWT)", RED)
archbox(7.5, 3.7, 3.8, 0.95, "Daphne (ASGI)", "WebSocket — temps réel", RED)
# Couche 4 — Traitement & données
archbox(0.62, 5.0, 2.4, 0.9, "Celery Worker", "Emails · factures PDF", RGBColor(0x0D,0x6E,0x6E))
archbox(3.15, 5.0, 2.4, 0.9, "Celery Beat", "Tâches planifiées", RGBColor(0x0D,0x6E,0x6E))
archbox(5.68, 5.0, 2.7, 0.9, "PostgreSQL 16", "Données métier · 12 modules", NAVY)
archbox(8.55, 5.0, 3.0, 0.9, "Redis 7", "Cache · broker · WebSocket", NAVY)

# connecteurs (courts, terminés aux bords)
connector(s, 6.67, 2.36, 6.67, 2.57)          # client -> nginx
connector(s, 5.5, 3.46, 4.0, 3.67)            # nginx -> gunicorn
connector(s, 7.8, 3.46, 9.3, 3.67)            # nginx -> daphne
connector(s, 3.1, 4.66, 2.1, 4.97)            # gunicorn -> celery worker
connector(s, 3.7, 4.66, 4.3, 4.97)            # gunicorn -> celery beat
connector(s, 4.3, 4.66, 6.7, 4.97)            # gunicorn -> postgres
connector(s, 5.0, 4.66, 9.6, 4.97)            # gunicorn -> redis
connector(s, 9.5, 4.66, 10.2, 4.97)           # daphne -> redis

# légende
text(s, 0.62, 6.35, 12.0, 0.4,
     [[R("Flux : ", 11, INK, True),
       R("le client passe par Nginx → l'API Django sert les données (PostgreSQL/Redis) ; "
         "Daphne pousse les notifications WebSocket ; Celery traite emails et factures en arrière-plan.",
         11, MUTED, False, True)]])
notes(s, "Voici l'architecture du système. Le navigateur du client communique avec Nginx, qui joue le rôle de "
         "reverse proxy : il sert les fichiers statiques et route les requêtes. Les requêtes classiques vont vers "
         "Gunicorn qui exécute l'API REST Django ; les connexions temps réel vont vers Daphne qui gère les "
         "WebSockets. Django lit et écrit dans PostgreSQL pour les données métier et utilise Redis comme cache et "
         "comme broker de messages. Enfin, Celery — worker et beat — traite en arrière-plan les tâches lourdes "
         "comme l'envoi d'emails et la génération de factures PDF. Tout est conteneurisé avec Docker.")

# ============================================================
# SLIDE 8 — Fonctionnalités principales
# ============================================================
s = slide()
header(s, 7, "Fonctionnalités principales", "Les modules clés de la plateforme")
feats = [
    ("Authentification", "Inscription, connexion JWT, 3 rôles et permissions."),
    ("Gestion des produits", "Voitures, accessoires et pièces : catalogue, filtres, stock."),
    ("Panier & commandes", "Panier unifié, validation, suivi de statut, numéro de commande."),
    ("Location & réparation", "Réservation avec calendrier, demande et suivi de réparation."),
    ("Paiement & facturation", "Multi-méthodes, génération automatique de factures PDF."),
    ("Administration", "Dashboard, CRUD complet, statistiques et gestion employés."),
]
x, y = 0.62, 1.55
cw, ch = 3.94, 1.95
for i, (h, d) in enumerate(feats):
    col = i % 3
    row = i // 3
    cx = x + col * (cw + 0.13)
    cy = y + row * (ch + 0.18)
    card(s, cx, cy, cw, ch, accent=RED if row == 0 else NAVY)
    box(s, cx+0.28, cy+0.24, 0.46, 0.46, fill=NAVY if row == 0 else RED, shape=MSO_SHAPE.OVAL)
    text(s, cx+0.28, cy+0.24, 0.46, 0.46, [[R(str(i+1), 16, WHITE, True, fn=HFONT)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, cx+0.9, cy+0.26, cw-1.1, 0.5, [[R(h, 14.5, INK, True)]])
    text(s, cx+0.28, cy+0.85, cw-0.55, 0.95, [[R(d, 12, MUTED)]], line_spacing=1.12)
text(s, 0.62, 6.3, 12.0, 0.4,
     [[R("+ Modules complémentaires : ", 11.5, INK, True),
       R("rendez-vous en ligne, notifications temps réel, avis clients, gestion des départements.",
         11.5, MUTED, False, True)]])
notes(s, "La plateforme s'articule autour de six modules principaux. L'authentification gère l'inscription, la "
         "connexion par JWT et les trois rôles. La gestion des produits couvre voitures, accessoires et pièces avec "
         "catalogue, filtres et stock. Le panier est unifié : on peut commander différents types de produits "
         "ensemble. La location propose un calendrier de disponibilité et la réparation un suivi de statut. Le "
         "paiement est multi-méthodes avec facture PDF automatique. Enfin l'administration offre un dashboard "
         "complet avec statistiques. S'ajoutent les rendez-vous, les notifications temps réel et les avis clients.")

# ============================================================
# SLIDE 9 — Base de données
# ============================================================
s = slide()
header(s, 8, "Base de données", "Modèle de données simplifié (diagramme de classes)")
img = os.path.join(DOCS, "class-diagram-simple.png")
# image à gauche
iw, ih = 1093, 901
maxh = 4.5
w = maxh * iw / ih
box(s, 0.62, 1.5, w+0.2, maxh+0.2, fill=CARD, line=BORDER, lw=1)
s.shapes.add_picture(img, Inches(0.72), Inches(1.6), height=Inches(maxh))
# panneau droit
px = 0.62 + w + 0.5
text(s, px, 1.5, 12.7-px, 0.4, [[R("Entités principales", 16, RED, True, fn=HFONT)]])
ents = [
    ("Users", "Clients, employés, admins — rôles & profils"),
    ("Cars", "Véhicules, marques, modèles, images, options"),
    ("Orders / Cart", "Commandes, lignes, panier unifié"),
    ("Rentals", "Locations, dates, calendrier de disponibilité"),
    ("Repairs", "Réparations, diagnostic, historique de statuts"),
    ("Payments", "Paiements multi-méthodes & factures PDF"),
]
yy = 1.95
for h, d in ents:
    box(s, px, yy+0.05, 0.1, 0.1, fill=NAVY, shape=MSO_SHAPE.OVAL)
    text(s, px+0.22, yy-0.07, 12.7-px-0.2, 0.35, [[R(h + " — ", 12.5, INK, True), R(d, 12, MUTED)]])
    yy += 0.5
box(s, px, 5.05, 12.7-px, 0.95, fill=NAVY)
text(s, px+0.25, 5.05, 12.7-px-0.5, 0.95,
     [[R("≈ 25 tables", 14, RED, True), R("  réparties en ", 12.5, WHITE)],
      [R("12 modules métier, avec contraintes d'intégrité, index et recherche full-text PostgreSQL.",
         12, ICE)]], anchor=MSO_ANCHOR.MIDDLE, space_after=3)
notes(s, "La base de données compte environ 25 tables organisées en 12 modules métier. Le diagramme de classes "
         "simplifié à l'écran montre les entités centrales et leurs relations. L'entité Users regroupe clients, "
         "employés et administrateurs. Cars contient les véhicules avec marques, modèles et images. Orders et Cart "
         "gèrent le panier unifié et les commandes. Rentals gère les locations avec un calendrier, Repairs les "
         "réparations avec un historique de statuts, et Payments les paiements et factures. Le schéma utilise des "
         "contraintes d'intégrité, des index et la recherche full-text de PostgreSQL.")

# ============================================================
# SLIDE 10 — Captures d'écran
# ============================================================
s = slide()
header(s, 9, "Captures d'écran du site", "Aperçu de l'interface (à compléter avec vos visuels)")
shots = [
    ("Page d'accueil", "Voitures vedettes, recherche, accès rapide aux services"),
    ("Catalogue produits", "Filtres, galerie, fiches voiture / accessoire / pièce"),
    ("Dashboard administrateur", "Statistiques, graphiques, gestion CRUD"),
    ("Panier & paiement", "Panier unifié, récapitulatif, paiement et facture"),
]
x, y = 0.62, 1.55
cw, ch = 6.0, 2.32
for i, (h, d) in enumerate(shots):
    cx = x + (i % 2) * (cw + 0.13)
    cy = y + (i // 2) * (ch + 0.16)
    box(s, cx, cy, cw, ch, fill=CARD, line=BORDER, lw=1)
    # zone image placeholder
    box(s, cx+0.15, cy+0.15, cw-0.3, ch-0.85, fill=LIGHT, line=BORDER, lw=1)
    text(s, cx+0.15, cy+0.15, cw-0.3, ch-0.85,
         [[R("[  Insérer la capture : " + h + "  ]", 12, MUTED, False, True)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(s, cx+0.15, cy+ch-0.62, 0.07, 0.42, fill=RED)
    text(s, cx+0.32, cy+ch-0.66, cw-0.5, 0.3, [[R(h, 13, INK, True)]])
    text(s, cx+0.32, cy+ch-0.4, cw-0.5, 0.3, [[R(d, 10.5, MUTED)]])
notes(s, "Voici un aperçu de l'interface. Les quatre zones correspondent aux écrans clés que nous montrerons en "
         "démonstration : la page d'accueil avec les voitures vedettes et la recherche ; le catalogue avec ses "
         "filtres et fiches produit ; le dashboard administrateur avec ses statistiques et graphiques ; et enfin "
         "le panier avec le paiement et la facture. Pensez à remplacer chaque zone par une vraie capture d'écran "
         "de votre site avant la soutenance. Nous enchaînerons ensuite sur une démonstration en direct.")

# ============================================================
# SLIDE 11 — Difficultés rencontrées
# ============================================================
s = slide()
header(s, 10, "Difficultés rencontrées", "Problèmes techniques et solutions apportées")
# en-têtes colonnes
text(s, 1.0, 1.5, 5.5, 0.4, [[R("Difficulté", 15, RED, True, fn=HFONT)]])
text(s, 7.0, 1.5, 5.5, 0.4, [[R("Solution apportée", 15, RGBColor(0x0D,0x6E,0x6E), True, fn=HFONT)]])
pairs = [
    ("Panier unifié pour 3 types de produits", "Modèle générique avec item_type + clés conditionnelles."),
    ("Disponibilité de location en temps réel", "Calcul des créneaux côté API + calendrier dynamique."),
    ("Notifications instantanées", "Django Channels + Daphne + Redis pour le WebSocket."),
    ("Tâches longues (emails, factures PDF)", "Traitement asynchrone délégué à Celery + Celery Beat."),
    ("Déploiement multi-services cohérent", "Conteneurisation Docker Compose (7 services orchestrés)."),
]
yy = 1.95
for prob, sol in pairs:
    card(s, 0.62, yy, 5.9, 0.82, accent=RED)
    text(s, 0.9, yy, 5.5, 0.82, [[R(prob, 12.5, INK, True)]], anchor=MSO_ANCHOR.MIDDLE)
    connector(s, 6.6, yy+0.41, 6.92, yy+0.41, color=NAVY, w=2)
    card(s, 6.95, yy, 5.75, 0.82, accent=RGBColor(0x0D,0x6E,0x6E))
    text(s, 7.22, yy, 5.4, 0.82, [[R(sol, 12, MUTED)]], anchor=MSO_ANCHOR.MIDDLE)
    yy += 0.96
notes(s, "Le projet a présenté plusieurs défis techniques. Premier défi : concevoir un panier capable de contenir "
         "trois types de produits différents — voitures, accessoires, pièces. Nous l'avons résolu avec un modèle "
         "générique. Deuxième défi : la disponibilité des locations en temps réel, traitée par un calcul de "
         "créneaux côté API. Pour les notifications instantanées, nous avons utilisé Django Channels avec Daphne "
         "et Redis. Les tâches longues comme l'envoi d'emails et la génération de PDF ont été déléguées à Celery "
         "pour ne pas bloquer l'utilisateur. Enfin, le déploiement de sept services a été rendu cohérent grâce à "
         "Docker Compose.")

# ============================================================
# SLIDE 12 — Résultats obtenus
# ============================================================
s = slide()
header(s, 11, "Résultats obtenus", "Ce que la plateforme permet aujourd'hui")
stats = [("12", "modules métier\nfonctionnels"),
         ("7", "services Docker\norchestrés"),
         ("3", "rôles utilisateurs\navec permissions"),
         ("100%", "des services\nen ligne")]
x = 0.62
for val, lab in stats:
    card(s, x, 1.5, 2.96, 1.5, accent=RED)
    text(s, x+0.1, 1.56, 2.76, 0.85, [[R(val, 38, NAVY, True, fn=HFONT)]], align=PP_ALIGN.CENTER)
    text(s, x+0.1, 2.4, 2.76, 0.55, [[R(lab, 11, MUTED)]], align=PP_ALIGN.CENTER, line_spacing=1.05)
    x += 3.12
text(s, 0.62, 3.3, 12.0, 0.4, [[R("Concrètement, la plateforme permet désormais de :", 15, RED, True, fn=HFONT)]])
col1 = [
    "Acheter une voiture, des accessoires ou des pièces en ligne",
    "Réserver une location avec disponibilité en temps réel",
    "Demander une réparation et suivre son avancement",
]
col2 = [
    "Payer en ligne et recevoir une facture PDF automatique",
    "Recevoir des notifications instantanées à chaque étape",
    "Piloter toute l'activité depuis un dashboard centralisé",
]
bullets(s, 0.62, 3.8, 6.0, 2.4, col1, size=13, gap=11)
bullets(s, 6.7, 3.8, 6.0, 2.4, col2, size=13, gap=11, dot=NAVY)
box(s, 0.62, 6.15, 12.1, 0.62, fill=NAVY)
text(s, 0.95, 6.15, 11.4, 0.62,
     [[R("Résultat : ", 12.5, RED, True),
       R("une application web complète, sécurisée et conteneurisée, prête à être déployée.", 12.5, WHITE)]],
     anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Quels sont les résultats ? Nous avons livré 12 modules métier fonctionnels, orchestrés par 7 services "
         "Docker, avec 3 rôles utilisateurs et la totalité des services disponibles en ligne. Concrètement, la "
         "plateforme permet aujourd'hui d'acheter voitures, accessoires et pièces en ligne, de réserver une "
         "location avec disponibilité en temps réel, de demander et suivre une réparation, de payer en ligne avec "
         "facture PDF automatique, de recevoir des notifications instantanées, et de piloter toute l'activité "
         "depuis un dashboard. Le résultat est une application web complète, sécurisée et prête à être déployée.")

# ============================================================
# SLIDE 13 — Conclusion
# ============================================================
s = slide(NAVY_D)
box(s, 0, 0, 0.18, SH, fill=RED)
box(s, 10.8, 4.2, 4.0, 4.0, fill=NAVY, shape=MSO_SHAPE.OVAL)
text(s, 1.0, 0.7, 8.0, 0.5, [[R("CONCLUSION", 14, RED, True)]])
text(s, 0.95, 1.1, 11.0, 0.9, [[R("Un projet abouti et évolutif", 38, WHITE, True, fn=HFONT)]])
box(s, 1.0, 1.95, 2.6, 0.05, fill=RED)
text(s, 1.0, 2.25, 11.4, 1.0,
     [[R("Car Factory réunit avec succès, sur une seule plateforme web, l'ensemble "
         "des services automobiles — vente, location, réparation, accessoires et pièces — "
         "avec un suivi en temps réel pour le client comme pour l'équipe.", 15, ICE)]],
     line_spacing=1.18)
# bilan / perspectives
text(s, 1.0, 3.55, 5.6, 0.4, [[R("Ce que nous avons appris", 15, RED, True, fn=HFONT)]])
bullets(s, 1.0, 4.0, 5.6, 2.5, [
    "Conception d'une API REST sécurisée (Django REST + JWT)",
    "Architecture conteneurisée multi-services",
    "Temps réel : WebSocket & tâches asynchrones",
], size=12.5, gap=9, color=WHITE, dot=RED)
text(s, 7.0, 3.55, 5.6, 0.4, [[R("Perspectives futures", 15, RED, True, fn=HFONT)]])
bullets(s, 7.0, 4.0, 5.6, 2.5, [
    "Application mobile (iOS / Android)",
    "Paiement en ligne réel (intégration Stripe complète)",
    "Recommandations personnalisées & moteur de recherche avancé",
    "Tableau de bord analytique enrichi (BI)",
], size=12.5, gap=9, color=WHITE, dot=ICE)
notes(s, "En conclusion, Car Factory est un projet abouti : il réunit avec succès tous les services automobiles "
         "sur une seule plateforme web, avec un suivi en temps réel. Ce projet nous a permis d'apprendre à "
         "concevoir une API REST sécurisée, à mettre en place une architecture conteneurisée multi-services et à "
         "gérer le temps réel avec les WebSockets et les tâches asynchrones. Comme perspectives, nous envisageons "
         "une application mobile, l'intégration complète d'un paiement en ligne réel via Stripe, un moteur de "
         "recommandations personnalisées et un tableau de bord analytique enrichi.")

# ============================================================
# SLIDE 14 — Remerciements
# ============================================================
s = slide(NAVY_D)
box(s, 0, 0, 0.18, SH, fill=RED)
box(s, -1.5, -1.5, 4.5, 4.5, fill=NAVY, shape=MSO_SHAPE.OVAL)
box(s, 10.5, 4.5, 4.2, 4.2, fill=RGBColor(0x16,0x20,0x3A), shape=MSO_SHAPE.OVAL)
text(s, 0, 2.0, SW, 1.0, [[R("Merci de votre attention", 46, WHITE, True, fn=HFONT)]],
     align=PP_ALIGN.CENTER)
box(s, SW/2-1.3, 3.1, 2.6, 0.06, fill=RED)
text(s, 0, 3.4, SW, 0.9,
     [[R("Nous remercions M. Slim Abbes pour son encadrement et ses conseils,", 15, ICE)],
      [R("ainsi que l'École Sésame et le jury pour leur attention.", 15, ICE)]],
     align=PP_ALIGN.CENTER, space_after=3, line_spacing=1.2)
text(s, 0, 4.7, SW, 0.5,
     [[R("Nadhem Tlili   ·   Ahmed Aziz Ben Adda", 16, WHITE, True)]], align=PP_ALIGN.CENTER)
text(s, 0, 5.15, SW, 0.4, [[R("Projet de fin d'études  —  Sésame  —  15 mai 2026", 12, MUTED)]],
     align=PP_ALIGN.CENTER)
# bandeau questions
chip(s, SW/2-1.6, 5.75, 3.2, 0.62, "Place aux questions", RED, size=15)
notes(s, "Voilà qui conclut notre présentation. Nous tenons à remercier chaleureusement notre encadrant, M. Slim "
         "Abbes, pour son accompagnement et ses conseils tout au long du projet, ainsi que l'École Sésame et les "
         "membres du jury pour leur attention. Nous sommes maintenant à votre disposition pour répondre à vos "
         "questions et, si vous le souhaitez, vous faire une démonstration en direct de la plateforme.")

out = r"C:\Users\nadhe\Desktop\car-factory\Presentation_CarFactory.pptx"
prs.save(out)
print("Saved:", out, "-", len(prs.slides._sldIdLst), "slides")
