# -*- coding: utf-8 -*-
"""
Génération du rapport académique Car Factory au format .docx
"""
import os
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsmap
from docx.oxml import OxmlElement
from docx.enum.style import WD_STYLE_TYPE

OUTPUT = r"C:\Users\nadhe\Desktop\car-factory\Rapport_CarFactory.docx"
CLASS_DIAGRAM = r"C:\Users\nadhe\Desktop\car-factory\docs\class-diagram-simple.png"
CASCADE_DIAGRAM = r"C:\Users\nadhe\Desktop\car-factory\docs\cascade.png"
UML_DIAGRAM = r"C:\Users\nadhe\Desktop\car-factory\docs\uml.png"

doc = Document()

# ── Page setup ──
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# ── Styles par défaut ──
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.space_after = Pt(6)

# Styles Headings
for hlevel, fsize in [(1, 18), (2, 15), (3, 13), (4, 12)]:
    st = doc.styles[f'Heading {hlevel}']
    st.font.name = 'Calibri'
    st.font.size = Pt(fsize)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    st.paragraph_format.space_before = Pt(12)
    st.paragraph_format.space_after = Pt(8)


def add_heading(text, level=1, center=False):
    h = doc.add_heading(text, level=level)
    if center:
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return h


def add_par(text, bold=False, italic=False, center=False, justify=True, size=None, color=None):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return p


def add_bullets(items, style='List Bullet'):
    for item in items:
        p = doc.add_paragraph(item, style=style)
        p.paragraph_format.line_spacing = 1.3


def add_page_break():
    doc.add_page_break()


def add_toc_field():
    """Insère un champ TOC qui se met à jour dans Word."""
    p = doc.add_paragraph()
    run = p.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:t')
    fldChar3.text = "Cliquez avec le bouton droit pour mettre à jour la table des matières."
    fldChar4 = OxmlElement('w:fldChar')
    fldChar4.set(qn('w:fldCharType'), 'end')
    r_element = run._r
    r_element.append(fldChar1)
    r_element.append(instrText)
    r_element.append(fldChar2)
    r_element.append(fldChar3)
    r_element.append(fldChar4)


def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ''
        p = hdr_cells[i].paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(11)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(11)
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return table


def add_caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def add_image_placeholder(caption, height_cm=7):
    """Espace réservé visuel pour les captures d'écran absentes."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"\n[ Espace réservé pour l'image — {caption} ]\n")
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    # ajouter une bordure légère via paragraphe vide
    for _ in range(int(height_cm / 0.6)):
        doc.add_paragraph()
    add_caption(caption)


def add_image(path, caption, width_cm=14):
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(path, width=Cm(width_cm))
    else:
        add_image_placeholder(caption)
        return
    add_caption(caption)


# ═══════════════════════════════════════════════════════════════
# PAGE DE GARDE
# ═══════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("\n\n")
r.font.size = Pt(14)

add_par("République Tunisienne", bold=True, center=True, justify=False, size=14)
add_par("Ministère de l'Enseignement Supérieur et de la Recherche Scientifique",
        center=True, justify=False, size=12)
add_par("École Supérieure des Sciences Appliquées et de Management — SESAME",
        bold=True, center=True, justify=False, size=12)

doc.add_paragraph()
doc.add_paragraph()

add_par("CYCLE INGÉNIEUR — ING3", bold=True, center=True, justify=False, size=16,
        color=RGBColor(0x1F, 0x3A, 0x5F))
add_par("RAPPORT DE PROJET PPG", bold=True, center=True, justify=False, size=20,
        color=RGBColor(0x1F, 0x3A, 0x5F))

doc.add_paragraph()
doc.add_paragraph()

add_par("Intitulé du projet", italic=True, center=True, justify=False, size=13)
add_par("CONCEPTION ET RÉALISATION D'UNE PLATEFORME WEB AUTOMOBILE",
        bold=True, center=True, justify=False, size=18)
add_par("« Car Factory »", bold=True, italic=True, center=True, justify=False, size=18,
        color=RGBColor(0xC0, 0x39, 0x2B))

doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

add_par("Réalisé par", italic=True, center=True, justify=False, size=12)
add_par("[Nom et Prénom de l'étudiant]", bold=True, center=True, justify=False, size=13)

doc.add_paragraph()

add_par("Encadrant académique", italic=True, center=True, justify=False, size=12)
add_par("[Nom de l'encadrant]", bold=True, center=True, justify=False, size=13)

doc.add_paragraph()
doc.add_paragraph()

add_par("Année Universitaire 2025 — 2026", bold=True, center=True, justify=False, size=13)

add_page_break()

# ═══════════════════════════════════════════════════════════════
# DÉDICACE
# ═══════════════════════════════════════════════════════════════
add_par("Dédicace", bold=True, center=True, justify=False, size=22,
        color=RGBColor(0x1F, 0x3A, 0x5F))
doc.add_paragraph()
doc.add_paragraph()

dedicace = (
    "Je dédie ce modeste travail,\n\n"
    "À mes très chers parents, pour leur amour inconditionnel, "
    "leur soutien moral et matériel et leurs sacrifices consentis "
    "tout au long de mon parcours académique. Aucune dédicace ne saurait "
    "exprimer toute la reconnaissance et l'affection que je leur porte.\n\n"
    "À mes frères et sœurs, sources inépuisables d'encouragement et de tendresse.\n\n"
    "À mes chers amis, qui m'ont accompagné durant ces années d'études, "
    "et avec qui j'ai partagé de précieux moments de complicité et d'entraide.\n\n"
    "À tous mes enseignants, qui ont contribué à ma formation et m'ont "
    "transmis le goût du savoir et de la rigueur.\n\n"
    "À tous ceux qui m'ont soutenu de près ou de loin pour la réalisation de ce travail."
)
for para in dedicace.split('\n\n'):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(para)
    run.italic = True
    run.font.size = Pt(13)

add_page_break()

# ═══════════════════════════════════════════════════════════════
# REMERCIEMENTS
# ═══════════════════════════════════════════════════════════════
add_par("Remerciements", bold=True, center=True, justify=False, size=22,
        color=RGBColor(0x1F, 0x3A, 0x5F))
doc.add_paragraph()

remerciements = [
    "Au terme de ce travail, je tiens à exprimer ma profonde gratitude et "
    "mes sincères remerciements à toutes les personnes qui ont contribué, "
    "de près ou de loin, à la réussite de ce projet.",

    "Je tiens tout d'abord à adresser mes plus vifs remerciements à mon "
    "encadrant académique, pour son encadrement rigoureux, ses conseils "
    "avisés, sa disponibilité constante et la pertinence de ses orientations "
    "tout au long de la réalisation de ce projet. Son expertise et sa patience "
    "ont été un véritable soutien à chaque étape de ce travail.",

    "Mes remerciements s'adressent également à l'ensemble du corps "
    "professoral de l'École Supérieure des Sciences Appliquées et de Management "
    "(SESAME), pour la qualité de l'enseignement dispensé et pour les efforts "
    "consentis afin de nous offrir une formation solide et adaptée aux exigences "
    "du marché du travail.",

    "Je remercie également les membres du jury qui m'ont fait l'honneur "
    "d'accepter d'évaluer ce travail. Qu'ils trouvent ici l'expression de "
    "ma respectueuse considération.",

    "Enfin, je n'oublie pas de remercier ma famille et mes amis pour leur "
    "soutien moral indéfectible et leurs encouragements qui ont été pour "
    "moi une source de motivation tout au long de mon parcours.",
]
for r_ in remerciements:
    add_par(r_)

add_page_break()

# ═══════════════════════════════════════════════════════════════
# RÉSUMÉ
# ═══════════════════════════════════════════════════════════════
add_par("Résumé", bold=True, center=True, justify=False, size=22,
        color=RGBColor(0x1F, 0x3A, 0x5F))
doc.add_paragraph()

add_par(
    "Le présent rapport décrit la conception et la réalisation de la plateforme "
    "web « Car Factory », une solution digitale complète dédiée au secteur "
    "automobile. Le projet vise à centraliser, au sein d'une même application, "
    "les principaux services proposés par un concessionnaire moderne : la "
    "vente de véhicules neufs et d'occasion, la location automobile, la gestion "
    "des demandes de réparation, ainsi que la commercialisation en ligne "
    "d'accessoires et de pièces de rechange. Le paiement final est effectué "
    "en main propre afin de préserver la confiance et la relation directe avec "
    "le client. La plateforme s'appuie sur une architecture client-serveur "
    "découplée, mettant en œuvre Django et Django REST Framework côté backend, "
    "PostgreSQL comme système de gestion de bases de données, ainsi qu'un "
    "front-end construit avec HTML5, CSS3, JavaScript et Bootstrap 5. "
    "L'ensemble est conteneurisé via Docker et expose des notifications en "
    "temps réel grâce à Django Channels.")
add_par("Mots-clés : ", bold=True)
p = doc.paragraphs[-1]
p.add_run("plateforme web automobile, Django, REST API, PostgreSQL, Docker, "
          "vente, location, réparation, accessoires, pièces de rechange.").italic = True

doc.add_paragraph()
add_par("Abstract", bold=True, center=True, justify=False, size=16,
        color=RGBColor(0x1F, 0x3A, 0x5F))
add_par(
    "This report describes the design and implementation of the « Car Factory » "
    "web platform, a comprehensive digital solution dedicated to the automotive "
    "sector. The project aims to centralize, within a single application, the "
    "main services offered by a modern dealership: sales of new and used "
    "vehicles, car rental, management of repair requests, and online sale of "
    "accessories and spare parts. Final payment is made in person, preserving "
    "trust and direct customer relationship. The platform relies on a decoupled "
    "client–server architecture using Django and Django REST Framework on the "
    "backend, PostgreSQL as the database management system, and a front-end "
    "built with HTML5, CSS3, JavaScript and Bootstrap 5. The whole stack is "
    "containerized with Docker and provides real-time notifications via Django "
    "Channels.")
add_par("Keywords: ", bold=True)
doc.paragraphs[-1].add_run("automotive web platform, Django, REST API, "
                          "PostgreSQL, Docker, sales, rental, repair.").italic = True

add_page_break()

# ═══════════════════════════════════════════════════════════════
# TABLE DES MATIÈRES
# ═══════════════════════════════════════════════════════════════
add_par("Table des matières", bold=True, center=True, justify=False, size=22,
        color=RGBColor(0x1F, 0x3A, 0x5F))
doc.add_paragraph()

def toc_entry(text, page, level=0, bold=False):
    """Une ligne de TOC : titre à gauche, points de suite, n° de page à droite."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6 * level)
    p.paragraph_format.space_after = Pt(2)
    tab_stops = p.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Cm(15.5), alignment=2, leader=1)  # right align, dot leader
    run = p.add_run(text)
    run.font.size = Pt(11)
    if bold:
        run.bold = True
    run2 = p.add_run("\t" + str(page))
    run2.font.size = Pt(11)
    if bold:
        run2.bold = True

toc_entry("Dédicace",                                                   "i",  0, True)
toc_entry("Remerciements",                                              "ii", 0, True)
toc_entry("Résumé",                                                     "iii",0, True)
toc_entry("Liste des figures",                                          "iv", 0, True)
toc_entry("Liste des tableaux",                                         "v",  0, True)
toc_entry("Introduction générale",                                       1,  0, True)
toc_entry("Chapitre 1 : Cadre général du projet",                        2,  0, True)
toc_entry("1.1  Cadre du projet",                                        2,  1)
toc_entry("1.1.1  Contexte et problématique",                            2,  2)
toc_entry("1.1.2  Étude de l'existant",                                  3,  2)
toc_entry("1.1.3  Critiques de l'existant",                              4,  2)
toc_entry("1.1.4  Solution proposée",                                    5,  2)
toc_entry("1.2  Méthodologie de travail",                                6,  1)
toc_entry("Chapitre 2 : Analyse et spécification des besoins",           8,  0, True)
toc_entry("2.1  Identification des acteurs",                             8,  1)
toc_entry("2.2  Spécification des besoins fonctionnels",                 9,  1)
toc_entry("2.2.1  Besoins du visiteur",                                  9,  2)
toc_entry("2.2.2  Besoins du client",                                    9,  2)
toc_entry("2.2.3  Besoins de l'employé",                                10,  2)
toc_entry("2.2.4  Besoins de l'administrateur",                         10,  2)
toc_entry("2.3  Spécification des besoins non fonctionnels",            11,  1)
toc_entry("Chapitre 3 : Conception",                                    13,  0, True)
toc_entry("3.1  Langage de modélisation UML",                           13,  1)
toc_entry("3.2  Diagramme de cas d'utilisation global",                 14,  1)
toc_entry("3.3  Diagramme de classes",                                  15,  1)
toc_entry("3.4  Diagrammes de séquence",                                17,  1)
toc_entry("3.4.1  Scénario « S'authentifier »",                         17,  2)
toc_entry("3.4.2  Scénario « Passer une commande »",                    18,  2)
toc_entry("3.5  Architecture de la plateforme",                         19,  1)
toc_entry("Chapitre 4 : Réalisation et tests",                          21,  0, True)
toc_entry("4.1  Environnement de travail",                              21,  1)
toc_entry("4.1.1  Environnement matériel",                              21,  2)
toc_entry("4.1.2  Environnement logiciel",                              22,  2)
toc_entry("4.1.3  Langages et frameworks utilisés",                     23,  2)
toc_entry("4.1.4  Principales bibliothèques Python",                    25,  2)
toc_entry("4.2  Présentation des interfaces",                           26,  1)
toc_entry("4.2.1  Interfaces du visiteur et du client",                 26,  2)
toc_entry("4.2.2  Interfaces de l'administrateur",                      30,  2)
toc_entry("4.3  Tests et validation",                                   31,  1)
toc_entry("Conclusion générale",                                        33,  0, True)
toc_entry("Bibliographie et webographie",                               35,  0, True)

add_page_break()

# ═══════════════════════════════════════════════════════════════
# LISTE DES FIGURES
# ═══════════════════════════════════════════════════════════════
add_par("Liste des figures", bold=True, center=True, justify=False, size=20,
        color=RGBColor(0x1F, 0x3A, 0x5F))
doc.add_paragraph()
figures = [
    ("Figure 1.1", "Aperçu d'une plateforme automobile concurrente"),
    ("Figure 1.2", "Cycle en cascade — méthodologie adoptée"),
    ("Figure 2.1", "Représentation du langage UML"),
    ("Figure 2.2", "Diagramme de cas d'utilisation global"),
    ("Figure 2.3", "Diagramme de cas d'utilisation — Client"),
    ("Figure 2.4", "Diagramme de cas d'utilisation — Administrateur"),
    ("Figure 2.5", "Diagramme de classes"),
    ("Figure 2.6", "Diagramme de séquence — Authentification"),
    ("Figure 2.7", "Diagramme de séquence — Passer une commande"),
    ("Figure 2.8", "Architecture trois-tiers de Car Factory"),
    ("Figure 3.1", "Visual Studio Code"),
    ("Figure 3.2", "Logo Django"),
    ("Figure 3.3", "Logo PostgreSQL"),
    ("Figure 3.4", "Logo Docker"),
    ("Figure 3.5", "Logo Bootstrap 5"),
    ("Figure 4.1", "Page d'accueil"),
    ("Figure 4.2", "Page d'authentification"),
    ("Figure 4.3", "Page d'inscription"),
    ("Figure 4.4", "Catalogue des véhicules"),
    ("Figure 4.5", "Fiche détaillée d'un véhicule"),
    ("Figure 4.6", "Panier et commande"),
    ("Figure 4.7", "Location d'un véhicule"),
    ("Figure 4.8", "Demande de réparation"),
    ("Figure 4.9", "Tableau de bord administrateur"),
    ("Figure 4.10", "Gestion des commandes — Admin"),
]
for code, lib in figures:
    p = doc.add_paragraph()
    p.add_run(code + " — ").bold = True
    p.add_run(lib)
add_page_break()

# ═══════════════════════════════════════════════════════════════
# LISTE DES TABLEAUX
# ═══════════════════════════════════════════════════════════════
add_par("Liste des tableaux", bold=True, center=True, justify=False, size=20,
        color=RGBColor(0x1F, 0x3A, 0x5F))
doc.add_paragraph()
tableaux = [
    ("Table 2.1", "Acteurs en interaction avec la plateforme Car Factory"),
    ("Table 2.2", "Description des classes du diagramme de classes"),
    ("Table 3.1", "Environnement matériel"),
    ("Table 3.2", "Principales bibliothèques Python utilisées"),
]
for code, lib in tableaux:
    p = doc.add_paragraph()
    p.add_run(code + " — ").bold = True
    p.add_run(lib)
add_page_break()

# ═══════════════════════════════════════════════════════════════
# INTRODUCTION GÉNÉRALE
# ═══════════════════════════════════════════════════════════════
add_heading("Introduction générale", level=1)

add_par(
    "Le secteur automobile connaît, depuis une dizaine d'années, une mutation "
    "profonde portée par la transformation numérique. Les concessionnaires, "
    "les agences de location et les ateliers de réparation se trouvent "
    "désormais confrontés à des clients de plus en plus connectés, "
    "exigeant rapidité, transparence et disponibilité permanente de l'information. "
    "Dans ce contexte, disposer d'une plateforme web fédérant l'ensemble des "
    "services automobiles devient un véritable avantage concurrentiel, "
    "permettant à la fois d'élargir l'audience commerciale et d'optimiser la "
    "gestion interne."
)

add_par(
    "Pourtant, sur le marché tunisien et plus largement maghrébin, l'offre "
    "logicielle reste fragmentée : les sites de vente automobile coexistent "
    "avec des plateformes de location indépendantes, tandis que les ateliers "
    "de mécanique gèrent encore très souvent leurs rendez-vous par téléphone "
    "ou sur des fichiers tableurs. Cette dispersion engendre des pertes de "
    "temps pour les clients, des données difficiles à exploiter pour les "
    "gestionnaires et une expérience utilisateur globalement perfectible."
)

add_par(
    "C'est dans cette perspective que s'inscrit le projet « Car Factory », "
    "réalisé dans le cadre du Projet PPG. L'objectif est de concevoir et "
    "développer une plateforme web unifiée permettant la vente de voitures, "
    "la location de véhicules, la gestion des réparations automobiles, ainsi "
    "que la commercialisation d'accessoires et de pièces de rechange. Une "
    "particularité importante de la solution proposée réside dans le choix "
    "d'un règlement en main propre : aucune transaction électronique n'est "
    "effectuée sur la plateforme, ce qui répond aux usages encore largement "
    "majoritaires de la clientèle visée et renforce la confiance entre le "
    "concessionnaire et son client."
)

add_par(
    "Le présent rapport s'articule autour de quatre chapitres principaux. "
    "Le premier chapitre expose le cadre général du projet : sa problématique, "
    "l'étude critique de l'existant, la solution proposée et la méthodologie "
    "de travail adoptée. Le deuxième chapitre est consacré à l'analyse et à la "
    "spécification des besoins, qu'ils soient fonctionnels ou non fonctionnels, "
    "ainsi qu'aux acteurs du système. Le troisième chapitre détaille la phase "
    "de conception à travers les principaux diagrammes UML (cas d'utilisation, "
    "classes, séquence) et l'architecture logicielle retenue. Enfin, le "
    "quatrième chapitre présente l'environnement technique, les technologies "
    "mobilisées et les principales interfaces de l'application réalisée. "
    "Le rapport se clôt par une conclusion générale présentant le bilan du "
    "travail effectué et les perspectives d'évolution envisagées."
)

add_page_break()

# ═══════════════════════════════════════════════════════════════
# CHAPITRE 1
# ═══════════════════════════════════════════════════════════════
add_heading("Chapitre 1 : Cadre général du projet", level=1)
add_par("Introduction", bold=True)
add_par(
    "Ce premier chapitre a pour objectif de poser le décor du projet "
    "« Car Factory ». Nous y présentons successivement le contexte général "
    "dans lequel s'inscrit la solution, la problématique qu'elle ambitionne "
    "de résoudre, une analyse critique des plateformes concurrentes existantes, "
    "puis la solution proposée ainsi que la méthodologie de développement "
    "retenue pour mener à bien la réalisation."
)

add_heading("1.1  Cadre du projet", level=2)
add_par(
    "Le présent projet, intitulé « Conception et réalisation d'une plateforme "
    "web automobile — Car Factory », s'inscrit dans le cadre du Projet PPG "
    "(Projet Personnel de Génie logiciel) du cycle ingénieur. Il a pour "
    "objectif d'appliquer, sur un cas réel et complet, les connaissances "
    "théoriques et pratiques acquises tout au long du cursus : analyse des "
    "besoins, modélisation UML, conception orientée objet, développement web "
    "full-stack, intégration continue et déploiement conteneurisé."
)

add_heading("1.1.1  Contexte et problématique", level=3)
add_par(
    "L'écosystème automobile traditionnel repose encore largement sur des "
    "processus manuels. Lorsqu'un client souhaite acquérir un véhicule, "
    "louer une voiture ou prendre rendez-vous pour une réparation, il doit "
    "généralement se rendre physiquement chez le concessionnaire, téléphoner "
    "à plusieurs intervenants ou consulter des sites différents pour chaque "
    "service. Du côté du gestionnaire, le suivi des stocks, des locations en "
    "cours, des demandes de réparation et des commandes d'accessoires "
    "s'effectue souvent dans des outils hétérogènes (registres papiers, "
    "fichiers Excel, applications de bureautique non spécialisées)."
)
add_par(
    "Cette fragmentation génère plusieurs difficultés structurelles : "
    "perte d'informations, erreurs de double saisie, lenteur du service "
    "rendu au client, manque de visibilité sur les indicateurs d'activité, "
    "et faible exploitation des données accumulées. Les jeunes acheteurs, "
    "habitués aux expériences digitales fluides, perçoivent ce décalage et "
    "se tournent vers les acteurs les plus modernes."
)
add_par("Problématique :", bold=True)
add_par(
    "Comment concevoir et mettre en œuvre une plateforme web unifiée, "
    "intuitive et sécurisée, capable de centraliser la vente, la location, "
    "la réparation, ainsi que la vente d'accessoires et de pièces de rechange "
    "automobiles, tout en s'adaptant aux pratiques locales — notamment "
    "un règlement en main propre — et en offrant aux gestionnaires un "
    "tableau de bord complet pour piloter leur activité ?",
    italic=True,
)

add_heading("1.1.2  Étude de l'existant", level=3)
add_par(
    "Avant d'entamer la conception de notre solution, il était essentiel de "
    "réaliser un état des lieux des plateformes existantes proposant tout ou "
    "partie des services envisagés. Cette étape permet d'identifier les bonnes "
    "pratiques à reprendre et, surtout, les insuffisances auxquelles notre "
    "projet entend répondre."
)
add_par(
    "Notre étude s'est portée principalement sur quatre catégories d'acteurs : "
    "les sites de petites annonces automobiles (Tayara, Automobile.tn, "
    "AutoScout24), les sites institutionnels de concessionnaires officiels, "
    "les plateformes spécialisées dans la location de véhicules (Hertz, "
    "Europcar, Locauto) et enfin les sites de vente d'accessoires et de "
    "pièces détachées (Mister-Auto, Oscaro, Norauto)."
)

add_heading("1.1.3  Critiques de l'existant", level=3)
add_par("• Sites de petites annonces — Tayara, Automobile.tn :", bold=True)
add_par(
    "Ces sites jouent le rôle d'intermédiaires neutres entre vendeurs et "
    "acheteurs. Bien que populaires, ils présentent plusieurs limites : "
    "absence totale de service de location ou de réparation, fiabilité "
    "variable des annonces (informations incomplètes, photos absentes), "
    "interface peu adaptée à la navigation mobile, et aucune fonction de "
    "panier ou de réservation."
)
add_par("• Sites officiels de concessionnaires :", bold=True)
add_par(
    "Très orientés vitrine commerciale, ces sites se limitent au catalogue "
    "et à la prise de contact. Ils n'autorisent pratiquement jamais la "
    "réservation en ligne, la gestion d'un panier ou la consultation d'un "
    "historique client. Le suivi après-vente (réparations, rendez-vous) y "
    "est généralement absent."
)
add_par("• Plateformes de location — Hertz, Europcar :", bold=True)
add_par(
    "Si l'expérience de réservation est généralement de qualité, ces sites "
    "ne couvrent que la location et imposent fréquemment un paiement "
    "électronique préalable obligatoire, peu adapté aux habitudes locales. "
    "Ils restent par ailleurs onéreux et orientés vers une clientèle "
    "internationale."
)
add_par("• Plateformes d'accessoires et pièces — Mister-Auto, Oscaro :", bold=True)
add_par(
    "Riches en références, ces sites sont en revanche complexes pour un "
    "utilisateur non spécialiste, ne prennent pas en charge l'assistance "
    "à la réparation et n'ont aucun lien avec la vente ou la location "
    "de véhicules."
)
add_par(
    "Ces constats mettent en évidence un manque flagrant : aucune des "
    "plateformes étudiées ne propose une offre véritablement intégrée "
    "couvrant la vente, la location, la réparation et la vente d'accessoires "
    "et de pièces, tout en conservant un mode de règlement adapté aux "
    "usages locaux. C'est précisément ce vide que « Car Factory » entend "
    "combler."
)

add_heading("1.1.4  Solution proposée", level=3)
add_par(
    "À la lumière des limites identifiées dans l'analyse de l'existant, "
    "nous proposons la conception et le développement de « Car Factory », "
    "une plateforme web tout-en-un dédiée aux services automobiles. Cette "
    "solution se veut accessible, intuitive et adaptée aux usages locaux. "
    "Elle regroupe en une interface unique :"
)
add_bullets([
    "Un catalogue de véhicules à la vente, illustré et filtrable selon plusieurs critères (marque, modèle, année, prix, carburant).",
    "Un service de location avec calendrier de disponibilité, sélection de la période et calcul automatique du tarif.",
    "Un module de prise de rendez-vous et de demande de réparation avec suivi du statut en temps réel.",
    "Une boutique en ligne d'accessoires automobiles avec gestion du panier et des commandes.",
    "Une boutique de pièces de rechange compatible avec les principales marques.",
    "Un règlement en main propre lors du retrait ou de la livraison, conformément aux habitudes des clients ciblés.",
    "Un espace personnel pour le client (commandes, locations, demandes, avis) et un tableau de bord complet pour l'administrateur.",
])
add_par("Objectifs visés par la solution :", bold=True)
add_bullets([
    "Centraliser au sein d'un même outil l'ensemble des services automobiles.",
    "Améliorer l'expérience utilisateur grâce à une interface moderne et responsive.",
    "Réduire les délais de traitement administratif des commandes, locations et réparations.",
    "Offrir aux gestionnaires des indicateurs clés (KPI) en temps réel pour piloter leur activité.",
    "Garantir la sécurité des données et la confidentialité des informations clients.",
])

add_heading("1.2  Méthodologie de travail", level=2)
add_par(
    "Afin de garantir le bon déroulement des phases de développement, de "
    "test et de déploiement, nous avons opté pour la méthode de "
    "développement en cascade (Waterfall). Ce choix s'explique par la nature "
    "même du projet : les besoins ont pu être recueillis et stabilisés dès "
    "le départ, ce qui se prête particulièrement bien à une approche séquentielle "
    "et structurée."
)
add_image(CASCADE_DIAGRAM, "Figure 1.2 — Cycle de développement en cascade",
          width_cm=14)

add_par("Les phases de la méthodologie en cascade :", bold=True)
add_bullets([
    "Analyse : recueil et formalisation des besoins fonctionnels et non fonctionnels exprimés par les futurs utilisateurs.",
    "Conception : modélisation UML (cas d'utilisation, classes, séquence), définition de l'architecture logicielle et du schéma de base de données.",
    "Implémentation : développement du code conformément aux modèles établis, en suivant les bonnes pratiques d'ingénierie logicielle.",
    "Tests : vérification du bon fonctionnement de la plateforme à travers des tests unitaires, fonctionnels et d'intégration.",
    "Déploiement et exploitation : mise en production de la plateforme via Docker, suivi et maintenance corrective et évolutive.",
])
add_par("Avantages de la méthode en cascade pour notre projet :", bold=True)
add_bullets([
    "Structure claire et séquentielle facilitant le suivi du projet par l'encadrant.",
    "Définition précise des livrables attendus à chaque étape.",
    "Documentation systématique facilitant la rédaction du présent rapport.",
    "Réduction des risques de dérive grâce à une planification rigoureuse.",
])

add_par("Conclusion", bold=True)
add_par(
    "Ce premier chapitre a permis de poser les fondations du projet. Nous avons "
    "mis en évidence la problématique à laquelle « Car Factory » apporte une "
    "réponse, identifié les limites des solutions existantes, présenté la "
    "solution proposée et justifié notre choix méthodologique. Le chapitre "
    "suivant est consacré à l'analyse détaillée et à la spécification des "
    "besoins fonctionnels et non fonctionnels."
)
add_page_break()

# ═══════════════════════════════════════════════════════════════
# CHAPITRE 2
# ═══════════════════════════════════════════════════════════════
add_heading("Chapitre 2 : Analyse et spécification des besoins", level=1)
add_par("Introduction", bold=True)
add_par(
    "Ce chapitre constitue une étape déterminante du cycle de développement. "
    "Il permet d'identifier précisément les acteurs qui interagissent avec "
    "la plateforme et de formaliser, sous forme de besoins fonctionnels et "
    "non fonctionnels, l'ensemble des attentes auxquelles « Car Factory » "
    "devra répondre. Cette analyse servira de référence tout au long de la "
    "phase de conception et de réalisation."
)

add_heading("2.1  Identification des acteurs", level=2)
add_par(
    "Un acteur représente toute entité — humaine ou logicielle — qui "
    "interagit avec le système pour atteindre un objectif. Dans le cas de "
    "« Car Factory », quatre acteurs principaux ont été identifiés."
)
add_table(
    ["Acteur", "Description"],
    [
        ["Visiteur",
         "Internaute non authentifié. Il peut consulter le catalogue de "
         "véhicules, les accessoires et les pièces, puis s'inscrire ou se "
         "connecter pour accéder à l'ensemble des services."],
        ["Client",
         "Utilisateur inscrit. Il peut acheter un véhicule, louer une voiture, "
         "déposer une demande de réparation, prendre un rendez-vous, gérer "
         "son panier, ses commandes, ses favoris et son profil."],
        ["Employé",
         "Membre du personnel technique (mécanicien, conseiller, agent location). "
         "Il consulte les dossiers qui lui sont assignés, met à jour le statut "
         "des interventions et gère ses créneaux de disponibilité."],
        ["Administrateur",
         "Responsable de la plateforme. Il gère le catalogue, les comptes "
         "(clients et employés), les commandes, les locations, les réparations, "
         "les rendez-vous, les paiements, modère les avis et consulte les "
         "statistiques globales."],
    ],
    col_widths=[3.5, 11.5],
)
add_caption("Table 2.1 — Acteurs en interaction avec la plateforme Car Factory")

add_heading("2.2  Spécification des besoins fonctionnels", level=2)
add_par(
    "Les besoins fonctionnels décrivent les services attendus du système, "
    "ce que celui-ci doit faire pour satisfaire les attentes de ses utilisateurs."
)

add_heading("2.2.1  Besoins du visiteur", level=3)
add_bullets([
    "Consulter le catalogue de véhicules disponibles à la vente et à la location.",
    "Visualiser la fiche détaillée d'un véhicule (photos, caractéristiques, prix).",
    "Consulter le catalogue d'accessoires et de pièces de rechange.",
    "Créer un compte client via un formulaire d'inscription.",
    "Se connecter à un compte existant.",
])

add_heading("2.2.2  Besoins du client", level=3)
add_bullets([
    "Gérer son panier d'achats (ajout, modification de quantité, suppression).",
    "Passer une commande (vente d'un véhicule, accessoires, pièces).",
    "Consulter l'historique de ses commandes et leur statut.",
    "Réserver et louer un véhicule sur une période donnée.",
    "Consulter l'historique de ses locations.",
    "Déposer une demande de réparation en décrivant la panne.",
    "Prendre un rendez-vous pour une intervention.",
    "Gérer ses véhicules favoris.",
    "Rédiger et publier un avis sur un véhicule ou un service.",
    "Gérer son profil personnel (informations, mot de passe, adresse).",
    "Recevoir des notifications en temps réel sur l'avancement de ses dossiers.",
])

add_heading("2.2.3  Besoins de l'employé", level=3)
add_bullets([
    "Consulter les dossiers d'intervention qui lui sont assignés.",
    "Mettre à jour le statut d'avancement d'une réparation.",
    "Gérer ses créneaux de disponibilité pour les rendez-vous.",
])

add_heading("2.2.4  Besoins de l'administrateur", level=3)
add_bullets([
    "Gérer le catalogue complet : voitures, accessoires, pièces de rechange.",
    "Gérer les commandes clients (validation, suivi, annulation).",
    "Gérer les locations (réservations, retours, états des lieux).",
    "Gérer les demandes de réparation et leur assignation aux employés.",
    "Gérer le planning et les rendez-vous.",
    "Gérer les comptes clients et employés (création, modification, désactivation).",
    "Suivre les paiements et générer les factures.",
    "Modérer les avis clients (validation, signalement, suppression).",
    "Consulter les statistiques et indicateurs clés (KPI) de la plateforme.",
])

add_heading("2.3  Spécification des besoins non fonctionnels", level=2)
add_par(
    "Les besoins non fonctionnels traduisent les contraintes de qualité et "
    "de performance que la plateforme doit respecter en plus des "
    "fonctionnalités attendues."
)
add_par("• Sécurité :", bold=True)
add_par(
    "Authentification robuste basée sur les tokens JWT, gestion fine des "
    "rôles et des permissions, protection contre les vulnérabilités OWASP "
    "Top 10 (injection SQL, XSS, CSRF), chiffrement des mots de passe et "
    "transport sécurisé via HTTPS."
)
add_par("• Performance :", bold=True)
add_par(
    "Temps de réponse moyen inférieur à deux secondes pour les pages les "
    "plus consultées, utilisation d'un cache Redis pour les requêtes "
    "fréquentes et pagination systématique des listes volumineuses."
)
add_par("• Ergonomie :", bold=True)
add_par(
    "Interface intuitive, claire et accessible, conçue selon les principes "
    "du responsive design pour s'adapter aux écrans des ordinateurs, "
    "tablettes et smartphones. Les parcours utilisateurs doivent rester "
    "courts et explicites."
)
add_par("• Fiabilité :", bold=True)
add_par(
    "Disponibilité élevée, gestion centralisée des erreurs et messages "
    "explicites pour l'utilisateur. Mécanismes de sauvegarde réguliers de "
    "la base de données."
)
add_par("• Maintenabilité :", bold=True)
add_par(
    "Code structuré, documenté et organisé en modules (apps Django). "
    "Utilisation de Docker pour garantir la reproductibilité de "
    "l'environnement, et de Git pour la gestion des versions."
)
add_par("• Évolutivité :", bold=True)
add_par(
    "Architecture découplée et exposition d'API REST permettant à terme "
    "d'envisager des clients mobiles (Android, iOS) ou des intégrations "
    "tierces sans modification majeure du backend."
)

add_par("Conclusion", bold=True)
add_par(
    "Ce chapitre a précisé l'ensemble des exigences fonctionnelles et "
    "non fonctionnelles auxquelles « Car Factory » devra répondre. "
    "Ces spécifications constituent la base sur laquelle s'appuiera la "
    "phase de conception, présentée dans le chapitre suivant."
)
add_page_break()

# ═══════════════════════════════════════════════════════════════
# CHAPITRE 3 — CONCEPTION
# ═══════════════════════════════════════════════════════════════
add_heading("Chapitre 3 : Conception", level=1)
add_par("Introduction", bold=True)
add_par(
    "La phase de conception traduit les besoins identifiés au chapitre "
    "précédent en modèles formels et en choix d'architecture logicielle. "
    "Nous présentons dans ce chapitre le langage de modélisation utilisé, "
    "les principaux diagrammes UML produits, puis l'architecture trois-tiers "
    "retenue pour notre plateforme."
)

add_heading("3.1  Langage de modélisation UML", level=2)
add_par(
    "Le langage UML (Unified Modeling Language) est un langage de "
    "modélisation graphique normalisé, devenu un standard de fait dans "
    "le domaine de l'ingénierie logicielle. Il propose un ensemble de "
    "diagrammes destinés à représenter les différentes facettes d'un "
    "système d'information : structure statique, comportement dynamique, "
    "interactions entre objets, déploiement physique, etc."
)
add_par("Dans le cadre de ce projet, nous avons retenu trois familles de diagrammes :")
add_bullets([
    "Les diagrammes de cas d'utilisation, qui décrivent les interactions entre les acteurs et le système.",
    "Le diagramme de classes, qui formalise la structure statique de la base de données et des entités métier.",
    "Les diagrammes de séquence, qui détaillent l'enchaînement temporel des messages échangés entre les objets pour un scénario donné.",
])
add_image(UML_DIAGRAM, "Figure 2.1 — Représentation du langage UML",
          width_cm=14)

add_heading("3.2  Diagramme de cas d'utilisation global", level=2)
add_par(
    "Le diagramme de cas d'utilisation global, présenté ci-dessous, "
    "synthétise l'ensemble des fonctionnalités offertes par la plateforme "
    "ainsi que les acteurs qui les déclenchent. Chaque cas d'utilisation "
    "« authentifiée » étend le cas générique « S'authentifier »."
)
add_image_placeholder("Figure 2.2 — Diagramme de cas d'utilisation global", height_cm=14)

add_heading("3.3  Diagramme de classes", level=2)
add_par(
    "Le diagramme de classes décrit la structure statique du système. Il "
    "présente les entités principales manipulées par l'application, leurs "
    "attributs, ainsi que les relations qu'elles entretiennent entre elles."
)
add_image(CLASS_DIAGRAM, "Figure 2.5 — Diagramme de classes", width_cm=15)

add_par(
    "Les principales classes du modèle objet sont décrites dans le tableau "
    "ci-dessous."
)
add_table(
    ["Classe", "Description"],
    [
        ["Utilisateur",
         "Classe générique regroupant les attributs communs à tous les "
         "comptes (identifiant, nom, e-mail, mot de passe)."],
        ["Client",
         "Hérite de Utilisateur. Représente un client inscrit pouvant "
         "acheter, louer ou demander une réparation."],
        ["Employe",
         "Hérite de Utilisateur. Représente un membre du personnel "
         "(mécanicien, conseiller)."],
        ["Admin",
         "Hérite de Utilisateur. Dispose d'un niveau d'accès complet."],
        ["Voiture",
         "Représente un véhicule du catalogue (marque, modèle, année, prix, "
         "statut : à vendre, à louer, vendu, en location)."],
        ["Produit",
         "Classe parent des accessoires et des pièces de rechange."],
        ["Accessoire / PieceRechange",
         "Spécialisations de Produit, avec respectivement une catégorie et "
         "une référence constructeur."],
        ["Panier",
         "Conteneur temporaire d'articles avant validation de la commande."],
        ["Commande",
         "Représente une commande passée par un client (date, montant, statut)."],
        ["Vente / Location",
         "Modélisent respectivement l'acquisition définitive et la location "
         "temporaire d'un véhicule."],
        ["DemandeReparation",
         "Demande d'intervention déposée par un client, donnant lieu à un "
         "rendez-vous et à l'assignation d'un employé."],
        ["RendezVous",
         "Plage horaire planifiée pour une intervention (date, durée, coût)."],
        ["Facture / Paiement",
         "Représentent l'édition d'une facture et le règlement effectif "
         "(en main propre)."],
    ],
    col_widths=[3.8, 11.2],
)
add_caption("Table 2.2 — Description des classes du diagramme de classes")

add_heading("3.4  Diagrammes de séquence", level=2)
add_par(
    "Les diagrammes de séquence illustrent l'enchaînement temporel des "
    "messages échangés entre les objets pour réaliser un scénario précis. "
    "Nous présentons ici les deux scénarios les plus représentatifs de "
    "« Car Factory »."
)

add_heading("3.4.1  Scénario « S'authentifier »", level=3)
add_par(
    "L'utilisateur saisit ses identifiants dans le formulaire de connexion. "
    "Le client web envoie ces informations au backend Django via une requête "
    "POST. Le serveur vérifie les identifiants dans la base PostgreSQL et, "
    "en cas de succès, génère un couple de jetons JWT (access + refresh) "
    "qu'il retourne au client. Ces jetons sont ensuite stockés côté "
    "navigateur et joints à toutes les requêtes ultérieures."
)
add_image_placeholder("Figure 2.6 — Diagramme de séquence « Authentification »",
                     height_cm=10)

add_heading("3.4.2  Scénario « Passer une commande »", level=3)
add_par(
    "Le client constitue son panier en y ajoutant un ou plusieurs articles. "
    "Lors de la validation, le backend vérifie la disponibilité des stocks, "
    "calcule le montant total, crée une commande en statut « En attente » "
    "et génère une facture. Une notification temps réel est diffusée à "
    "l'administrateur via Django Channels. Le paiement effectif est "
    "enregistré ultérieurement, lors de la remise des articles au client, "
    "en main propre."
)
add_image_placeholder("Figure 2.7 — Diagramme de séquence « Passer une commande »",
                     height_cm=10)

add_heading("3.5  Architecture de la plateforme", level=2)
add_par(
    "L'architecture retenue pour « Car Factory » est une architecture "
    "trois-tiers, organisée autour des couches suivantes :"
)
add_bullets([
    "Couche présentation (Frontend) : pages HTML5 servies par Django et enrichies de JavaScript ES2022 et Bootstrap 5 pour la mise en page responsive.",
    "Couche application (Backend) : Django et Django REST Framework exposent des endpoints REST consommés par le frontend. Les tâches asynchrones (envoi d'e-mails, notifications planifiées) sont confiées à Celery.",
    "Couche données (Persistance) : PostgreSQL héberge les données métier, tandis que Redis sert à la fois de courtier de messages pour Celery et de cache applicatif.",
])
add_par(
    "L'ensemble de ces composants est conteneurisé via Docker Compose, "
    "ce qui garantit la reproductibilité de l'environnement et facilite "
    "le déploiement en production derrière un serveur Nginx."
)
add_image_placeholder("Figure 2.8 — Architecture trois-tiers de Car Factory",
                     height_cm=9)

add_par("Conclusion", bold=True)
add_par(
    "Ce chapitre a présenté les principaux artefacts de conception de "
    "« Car Factory » : diagrammes de cas d'utilisation, diagramme de classes, "
    "diagrammes de séquence et architecture trois-tiers. Ces modèles "
    "constituent le socle qui sera mis en œuvre dans le chapitre suivant, "
    "consacré à la réalisation et aux tests."
)
add_page_break()

# ═══════════════════════════════════════════════════════════════
# CHAPITRE 4 — RÉALISATION
# ═══════════════════════════════════════════════════════════════
add_heading("Chapitre 4 : Réalisation et tests", level=1)
add_par("Introduction", bold=True)
add_par(
    "Ce chapitre est consacré à la phase de réalisation de la plateforme. "
    "Nous y présentons l'environnement matériel et logiciel utilisé, les "
    "technologies et bibliothèques retenues, puis un échantillon des "
    "principales interfaces produites, accompagnées d'une description de "
    "leur fonctionnement."
)

add_heading("4.1  Environnement de travail", level=2)
add_heading("4.1.1  Environnement matériel", level=3)
add_par(
    "Le développement s'est appuyé sur une machine de développement "
    "personnelle dont les caractéristiques sont récapitulées dans le "
    "tableau ci-dessous."
)
add_table(
    ["Fabricant", "Processeur", "Mémoire vive", "Stockage", "Système"],
    [
        ["HP / Dell", "Intel Core i5 / i7", "16 Go", "SSD 512 Go", "Windows 11"],
    ],
    col_widths=[3, 4, 3, 3, 3],
)
add_caption("Table 3.1 — Environnement matériel")

add_heading("4.1.2  Environnement logiciel", level=3)
add_par(
    "Plusieurs outils ont été mobilisés tout au long du cycle de "
    "développement, de la modélisation à la mise en production."
)
add_par("• Visual Studio Code :", bold=True)
add_par(
    "Éditeur de code open source édité par Microsoft. Léger, extensible "
    "et multiplateforme, il a constitué notre principal environnement de "
    "développement grâce à ses extensions Python, Django, Docker et Git."
)
add_par("• PyCharm :", bold=True)
add_par(
    "Utilisé ponctuellement pour le débogage avancé et le profilage des "
    "requêtes ORM Django."
)
add_par("• StarUML :", bold=True)
add_par(
    "Outil de modélisation UML utilisé pour produire les diagrammes de "
    "cas d'utilisation, de classes et de séquence."
)
add_par("• Git et GitHub :", bold=True)
add_par(
    "Système de gestion de versions distribué pour le suivi du code "
    "source et la collaboration."
)
add_par("• Docker et Docker Compose :", bold=True)
add_par(
    "Pour la conteneurisation des différents services (PostgreSQL, Redis, "
    "Django, Daphne, Celery, Nginx) et la reproductibilité de l'environnement."
)
add_par("• Postman :", bold=True)
add_par(
    "Pour le test des endpoints REST exposés par Django REST Framework."
)
add_par("• pgAdmin :", bold=True)
add_par(
    "Interface graphique d'administration de la base de données PostgreSQL."
)

add_heading("4.1.3  Langages et frameworks utilisés", level=3)
add_par("• Python 3.11 et Django 4.2 :", bold=True)
add_par(
    "Python est un langage de haut niveau, polyvalent et lisible. Django "
    "est un framework web open source qui suit le pattern MTV "
    "(Modèle-Template-Vue) et propose un ORM puissant, un système "
    "d'administration auto-généré, un moteur de templates, ainsi que de "
    "nombreuses fonctionnalités de sécurité prêtes à l'emploi."
)
add_par("• Django REST Framework :", bold=True)
add_par(
    "Sur-couche de Django spécialisée dans la construction d'API REST. "
    "Elle a permis d'exposer l'ensemble des fonctionnalités de la "
    "plateforme sous forme d'endpoints JSON, consommés par le frontend."
)
add_par("• Django Channels :", bold=True)
add_par(
    "Extension de Django permettant de gérer les WebSockets, utilisée pour "
    "diffuser les notifications en temps réel aux clients et administrateurs."
)
add_par("• PostgreSQL 16 :", bold=True)
add_par(
    "Système de gestion de bases de données relationnel, robuste et "
    "open source. Il accueille l'ensemble des données métier de la "
    "plateforme et garantit la cohérence transactionnelle (propriétés ACID)."
)
add_par("• Redis 7 :", bold=True)
add_par(
    "Base de données en mémoire utilisée à la fois comme courtier de messages "
    "pour Celery et Channels, et comme cache applicatif pour accélérer les "
    "requêtes les plus fréquentes."
)
add_par("• Celery :", bold=True)
add_par(
    "Système de file de tâches distribué permettant l'exécution asynchrone "
    "et planifiée (envoi d'e-mails, rappels de rendez-vous, génération "
    "de factures PDF)."
)
add_par("• HTML5, CSS3, JavaScript ES2022 :", bold=True)
add_par(
    "Technologies de référence du Web, utilisées pour la construction de "
    "l'interface utilisateur. Le JavaScript moderne assure les interactions "
    "dynamiques (panier, calendrier, notifications)."
)
add_par("• Bootstrap 5 :", bold=True)
add_par(
    "Framework CSS open source offrant un système de grille responsive et "
    "une bibliothèque de composants prêts à l'emploi, qui ont permis de "
    "concevoir rapidement une interface moderne et adaptable."
)
add_par("• JWT (JSON Web Token) :", bold=True)
add_par(
    "Standard ouvert pour l'authentification des API. Mis en œuvre via "
    "la bibliothèque SimpleJWT, il permet une authentification sans état "
    "et adaptée aux architectures REST."
)
add_par("• Nginx :", bold=True)
add_par(
    "Serveur web et reverse proxy de haute performance utilisé en façade "
    "pour la diffusion des fichiers statiques et la répartition de charge."
)

add_heading("4.1.4  Principales bibliothèques Python", level=3)
add_table(
    ["Bibliothèque", "Version", "Rôle"],
    [
        ["Django", "4.2", "Framework web principal"],
        ["djangorestframework", "3.14", "Construction des API REST"],
        ["djangorestframework-simplejwt", "5.3", "Authentification JWT"],
        ["channels", "4.0", "Gestion des WebSockets"],
        ["celery", "5.3", "Tâches asynchrones et planifiées"],
        ["psycopg2-binary", "2.9", "Connecteur PostgreSQL"],
        ["redis", "5.0", "Client Redis"],
        ["pillow", "10.1", "Traitement des images"],
        ["reportlab", "4.0", "Génération de factures PDF"],
        ["gunicorn", "21.2", "Serveur WSGI de production"],
        ["daphne", "4.0", "Serveur ASGI pour WebSockets"],
    ],
    col_widths=[5, 2.5, 7.5],
)
add_caption("Table 3.2 — Principales bibliothèques Python utilisées")

add_heading("4.2  Présentation des interfaces", level=2)
add_par(
    "Après avoir réalisé les phases d'analyse, de conception et de "
    "modélisation, nous avons procédé au développement des différentes "
    "interfaces de la plateforme. Nous présentons dans cette section, "
    "à travers une sélection de captures d'écran, les principaux écrans "
    "destinés à chaque acteur."
)

add_heading("4.2.1  Interfaces du visiteur et du client", level=3)
add_par("Page d'accueil :", bold=True)
add_par(
    "La page d'accueil constitue la porte d'entrée de la plateforme. Elle "
    "met en avant les véhicules vedettes, les promotions en cours et "
    "donne accès, depuis la barre de navigation principale, à l'ensemble "
    "des services."
)
add_image_placeholder("Figure 4.1 — Page d'accueil")

add_par("Page d'authentification :", bold=True)
add_par(
    "Cette interface permet à un client déjà inscrit de se connecter à son "
    "espace personnel via son adresse e-mail et son mot de passe. "
    "L'authentification s'appuie sur le standard JWT."
)
add_image_placeholder("Figure 4.2 — Page d'authentification")

add_par("Page d'inscription :", bold=True)
add_par(
    "Le formulaire d'inscription collecte les informations indispensables "
    "à la création d'un compte client : nom, prénom, e-mail, téléphone, "
    "adresse et mot de passe."
)
add_image_placeholder("Figure 4.3 — Page d'inscription")

add_par("Catalogue des véhicules :", bold=True)
add_par(
    "Le catalogue présente les véhicules disponibles à la vente et à la "
    "location sous forme de cartes illustrées. Les utilisateurs peuvent "
    "filtrer les résultats par marque, modèle, année, fourchette de prix "
    "et type de carburant."
)
add_image_placeholder("Figure 4.4 — Catalogue des véhicules")

add_par("Fiche détaillée d'un véhicule :", bold=True)
add_par(
    "La fiche détaillée affiche les caractéristiques complètes du véhicule, "
    "une galerie de photos, le prix et propose au client d'ajouter le "
    "véhicule au panier ou de le réserver pour une location."
)
add_image_placeholder("Figure 4.5 — Fiche détaillée d'un véhicule")

add_par("Panier et passation de commande :", bold=True)
add_par(
    "Le panier récapitule les articles sélectionnés par le client et "
    "affiche le total à régler. La validation de la commande génère "
    "automatiquement une facture, le règlement étant ensuite effectué en "
    "main propre lors du retrait."
)
add_image_placeholder("Figure 4.6 — Panier et commande")

add_par("Location d'un véhicule :", bold=True)
add_par(
    "L'interface de location propose un calendrier interactif permettant "
    "de sélectionner la période souhaitée ; le tarif total est calculé en "
    "temps réel selon la durée choisie."
)
add_image_placeholder("Figure 4.7 — Location d'un véhicule")

add_par("Demande de réparation :", bold=True)
add_par(
    "Le client renseigne la nature de la panne, la date souhaitée pour "
    "l'intervention et joint éventuellement des photos. Le statut du "
    "dossier est ensuite consultable en temps réel depuis son espace "
    "personnel."
)
add_image_placeholder("Figure 4.8 — Demande de réparation")

add_heading("4.2.2  Interfaces de l'administrateur", level=3)
add_par("Tableau de bord :", bold=True)
add_par(
    "Le tableau de bord administrateur centralise les indicateurs clés de "
    "l'activité : nombre de ventes, locations en cours, demandes de "
    "réparation, chiffre d'affaires du mois, et derniers paiements. Des "
    "graphiques dynamiques offrent une vue d'ensemble immédiate."
)
add_image_placeholder("Figure 4.9 — Tableau de bord administrateur")

add_par("Gestion des commandes :", bold=True)
add_par(
    "Cette interface permet à l'administrateur de consulter, filtrer et "
    "mettre à jour les commandes : validation, préparation, livraison, "
    "annulation."
)
add_image_placeholder("Figure 4.10 — Gestion des commandes — Admin")

add_heading("4.3  Tests et validation", level=2)
add_par(
    "La phase de tests s'est appuyée sur plusieurs niveaux complémentaires :"
)
add_bullets([
    "Tests unitaires : vérification du comportement de chaque vue, sérialiseur et modèle Django via le framework de tests intégré.",
    "Tests fonctionnels : validation des principaux parcours utilisateurs (inscription, achat, location, demande de réparation) en environnement local.",
    "Tests d'intégration : vérification de la bonne communication entre les services conteneurisés (backend, base de données, Redis, Celery).",
    "Tests d'API : utilisation de Postman pour valider l'ensemble des endpoints REST (authentification, codes de retour, gestion des erreurs).",
    "Tests de sécurité : revue des dépendances, vérification des protections CSRF, XSS et SQL injection, contrôle des permissions par rôle.",
])

add_par("Conclusion", bold=True)
add_par(
    "Ce chapitre a détaillé l'environnement technique mis en place pour "
    "la réalisation de « Car Factory », les technologies utilisées et un "
    "échantillon représentatif des interfaces de la plateforme. La phase "
    "de tests a permis de valider la conformité du système aux besoins "
    "exprimés en début de projet."
)
add_page_break()

# ═══════════════════════════════════════════════════════════════
# CONCLUSION GÉNÉRALE
# ═══════════════════════════════════════════════════════════════
add_heading("Conclusion générale", level=1)
add_par(
    "Le projet « Car Factory » a permis de concevoir et de développer une "
    "plateforme web complète dédiée aux services automobiles, regroupant "
    "en une interface unique la vente et la location de véhicules, la "
    "gestion des demandes de réparation, ainsi que la commercialisation "
    "d'accessoires et de pièces de rechange. Le choix d'un règlement en "
    "main propre, conforme aux usages locaux, constitue l'une des "
    "spécificités fortes de la solution proposée et la différencie nettement "
    "des plateformes concurrentes."
)
add_par(
    "Tout au long de ce projet, nous avons mis en application un large "
    "ensemble de compétences acquises au cours de notre formation : "
    "recueil et analyse des besoins, modélisation UML, conception orientée "
    "objet, développement backend avec Django et Django REST Framework, "
    "construction d'interfaces responsives, gestion d'une base de données "
    "relationnelle et conteneurisation Docker. Le suivi d'une méthodologie "
    "rigoureuse en cascade a facilité le pilotage du projet et la "
    "documentation des livrables."
)
add_par(
    "Au-delà de l'aspect purement technique, ce travail nous a permis de "
    "développer des compétences transverses essentielles : autonomie dans "
    "la résolution de problèmes, esprit de synthèse, rigueur dans la "
    "rédaction de la documentation et capacité à communiquer avec un "
    "encadrant. Il a également mis en évidence l'importance d'une bonne "
    "architecture logicielle pour absorber les évolutions futures d'un produit."
)

add_heading("Perspectives", level=2)
add_par("Plusieurs pistes d'amélioration peuvent être envisagées pour enrichir la plateforme :")
add_bullets([
    "Développement d'une application mobile native (Android et iOS) consommant les API REST existantes.",
    "Intégration d'un module de comparaison de véhicules permettant de positionner plusieurs modèles côte à côte.",
    "Mise en place d'un système de recommandation basé sur les préférences et l'historique du client.",
    "Ajout d'un module d'assistance en ligne (chat ou chatbot) pour répondre aux questions des visiteurs.",
    "Intégration éventuelle, en option, d'un module de paiement électronique sécurisé, tout en maintenant le règlement en main propre comme mode principal.",
    "Mise en place d'un système d'analyses avancées (BI) pour assister l'administrateur dans ses décisions commerciales.",
])
add_par(
    "« Car Factory » constitue ainsi une première étape solide vers la "
    "digitalisation complète de la gestion automobile, ouverte à de "
    "nombreuses évolutions futures."
)
add_page_break()

# ═══════════════════════════════════════════════════════════════
# BIBLIOGRAPHIE / WEBOGRAPHIE
# ═══════════════════════════════════════════════════════════════
add_heading("Bibliographie et webographie", level=1)

biblio = [
    "[1]  Documentation officielle de Django — https://docs.djangoproject.com/",
    "[2]  Documentation officielle de Django REST Framework — https://www.django-rest-framework.org/",
    "[3]  Documentation officielle de Django Channels — https://channels.readthedocs.io/",
    "[4]  Documentation officielle de PostgreSQL — https://www.postgresql.org/docs/",
    "[5]  Documentation officielle de Redis — https://redis.io/docs/",
    "[6]  Documentation officielle de Celery — https://docs.celeryq.dev/",
    "[7]  Documentation officielle de Docker — https://docs.docker.com/",
    "[8]  Documentation officielle de Bootstrap 5 — https://getbootstrap.com/docs/5.0/",
    "[9]  Documentation officielle de Nginx — https://nginx.org/en/docs/",
    "[10] Mozilla Developer Network (MDN) — https://developer.mozilla.org/",
    "[11] Page Wikipédia consacrée au langage UML — https://fr.wikipedia.org/wiki/UML_(informatique)",
    "[12] Page Wikipédia consacrée à l'architecture trois-tiers — https://fr.wikipedia.org/wiki/Architecture_trois_tiers",
    "[13] Page Wikipédia consacrée au modèle en cascade — https://fr.wikipedia.org/wiki/Cycle_en_cascade",
    "[14] Page Wikipédia consacrée à JSON Web Token — https://fr.wikipedia.org/wiki/JSON_Web_Token",
    "[15] OWASP Top 10 — https://owasp.org/Top10/",
]
for entry in biblio:
    p = doc.add_paragraph(entry)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(4)

# ═══════════════════════════════════════════════════════════════
# Footer page numbers
# ═══════════════════════════════════════════════════════════════
section = doc.sections[0]
footer = section.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Insertion d'un champ PAGE
run = fp.add_run()
fldChar1 = OxmlElement('w:fldChar')
fldChar1.set(qn('w:fldCharType'), 'begin')
instrText = OxmlElement('w:instrText')
instrText.set(qn('xml:space'), 'preserve')
instrText.text = 'PAGE'
fldChar2 = OxmlElement('w:fldChar')
fldChar2.set(qn('w:fldCharType'), 'end')
run._r.append(fldChar1)
run._r.append(instrText)
run._r.append(fldChar2)

# Sauvegarde
doc.save(OUTPUT)
print(f"OK -> {OUTPUT}")
print(f"Taille: {os.path.getsize(OUTPUT) / 1024:.1f} Ko")
