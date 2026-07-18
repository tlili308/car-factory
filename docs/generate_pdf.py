"""
Generate a PDF report containing the Car Factory simplified UML class diagram.
- Renders the .puml file via the public PlantUML web service (PNG).
- Builds a professional PDF (textual description + image) with ReportLab.
"""

import base64
import os
import zlib
from io import BytesIO

import requests
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

DOCS_DIR = os.path.dirname(os.path.abspath(__file__))
PUML_PATH = os.path.join(DOCS_DIR, "class-diagram-simple.puml")
PNG_PATH = os.path.join(DOCS_DIR, "class-diagram-simple.png")
PDF_PATH = os.path.join(DOCS_DIR, "CarFactory-DiagrammeClasses.pdf")


# ---------- 1. Render PlantUML -> PNG ---------------------------------------

def plantuml_encode(text: str) -> str:
    """Encode PlantUML source for the public web service."""
    plantuml_alphabet = (
        "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
    )
    base64_alphabet = (
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    )
    trans = bytes.maketrans(base64_alphabet.encode(), plantuml_alphabet.encode())

    compressed = zlib.compress(text.encode("utf-8"))[2:-4]
    return base64.b64encode(compressed).translate(trans).decode("ascii")


def render_diagram() -> str:
    with open(PUML_PATH, "r", encoding="utf-8") as f:
        source = f.read()
    encoded = plantuml_encode(source)
    url = f"https://www.plantuml.com/plantuml/png/{encoded}"
    print(f"[+] Fetching diagram: {url[:80]}...")
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    with open(PNG_PATH, "wb") as f:
        f.write(r.content)
    print(f"[+] PNG saved -> {PNG_PATH}")
    return PNG_PATH


# ---------- 2. Build PDF -----------------------------------------------------

def build_pdf(image_path: str) -> str:
    doc = SimpleDocTemplate(
        PDF_PATH,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Car Factory - Diagramme de classes",
        author="Car Factory",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleC", parent=styles["Title"], fontSize=22,
        textColor=colors.HexColor("#1B2631"), spaceAfter=6, alignment=TA_CENTER,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle", parent=styles["Normal"], fontSize=12,
        textColor=colors.HexColor("#566573"), alignment=TA_CENTER, spaceAfter=20,
    )
    h1 = ParagraphStyle(
        "H1", parent=styles["Heading1"], fontSize=15,
        textColor=colors.HexColor("#1A5276"), spaceBefore=12, spaceAfter=8,
    )
    h2 = ParagraphStyle(
        "H2", parent=styles["Heading2"], fontSize=12,
        textColor=colors.HexColor("#2874A6"), spaceBefore=8, spaceAfter=4,
    )
    body = ParagraphStyle(
        "Body", parent=styles["Normal"], fontSize=10.5,
        leading=14, alignment=TA_JUSTIFY,
    )

    story = []

    # ---- Cover ----
    story.append(Spacer(1, 3 * cm))
    story.append(Paragraph("Car Factory", title_style))
    story.append(Paragraph("Diagramme de classes UML", subtitle_style))
    story.append(Spacer(1, 1 * cm))

    intro = (
        "Ce document presente le diagramme de classes UML de la plateforme "
        "<b>Car Factory</b> couvrant la vente de voitures, la location, la "
        "gestion des reparations realisees par les employes, la boutique en "
        "ligne d'accessoires et de pieces de rechange, ainsi que le tunnel "
        "commande / facture / paiement (uniquement <i>main a main</i>)."
    )
    story.append(Paragraph(intro, body))
    story.append(PageBreak())

    # ---- Section 1 : Modules ----
    story.append(Paragraph("1. Organisation par modules", h1))
    modules = [
        ["Module", "Classes", "Role"],
        ["1. Utilisateurs", "Utilisateur, Client, Admin, Employe",
         "Authentification et roles"],
        ["2. Voitures", "Voiture", "Catalogue (vente / location)"],
        ["3. Vente / Location", "Vente, Location",
         "Transactions sur les vehicules"],
        ["4. Reparations", "DemandeReparation, RendezVous",
         "Cycle de reparation gere par un employe"],
        ["5. Boutique", "Produit, Accessoire, PieceRechange",
         "Catalogue e-commerce"],
        ["6. Commandes", "Panier, Commande, Facture, Paiement",
         "Tunnel d'achat - paiement main a main"],
    ]
    t = Table(modules, colWidths=[3.5 * cm, 7 * cm, 6.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A5276")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#AEB6BF")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F4F6F7")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.6 * cm))

    # ---- Section 2 : Relations ----
    story.append(Paragraph("2. Relations principales", h1))
    rels = [
        ["Origine", "Relation", "Cible", "Mult."],
        ["Client", "Effectue", "Location", "1 - *"],
        ["Client", "Achete", "Vente", "1 - *"],
        ["Client", "Demande", "DemandeReparation", "1 - *"],
        ["Client", "Possede", "Panier", "1 - 0..1"],
        ["Client", "Passe", "Commande", "1 - *"],
        ["Vente", "Concerne", "Voiture", "* - 1"],
        ["Location", "Concerne", "Voiture", "* - 1"],
        ["DemandeReparation", "Genere", "RendezVous", "1 - 0..1"],
        ["Employe", "Assigne a", "RendezVous", "1 - *"],
        ["Panier (composition)", "Contient", "Produit", "1 - *"],
        ["Commande (agregation)", "Issue de", "Panier", "1 - 1"],
        ["Commande", "Produit", "Facture", "1 - 1"],
        ["Facture (dependance)", "Reglee par", "Paiement", "1 - 1"],
        ["Admin", "Gere", "Voiture / Produit", "1 - *"],
    ]
    t2 = Table(rels, colWidths=[4.5 * cm, 3.5 * cm, 5 * cm, 2.5 * cm])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A5276")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("ALIGN", (3, 1), (3, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#AEB6BF")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F4F6F7")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t2)
    story.append(PageBreak())

    # ---- Section 3 : Diagram image ----
    story.append(Paragraph("3. Diagramme de classes", h1))
    note = (
        "Diagramme genere a partir du fichier <b>class-diagram-simple.puml</b>. "
        "Style epure inspire de la maquette fournie : attributs uniquement, "
        "relations nommees par un verbe, multiplicites explicites."
    )
    story.append(Paragraph(note, body))
    story.append(Spacer(1, 0.4 * cm))

    # Fit image to page width while keeping ratio.
    from PIL import Image as PILImage
    with PILImage.open(image_path) as im:
        iw, ih = im.size
    max_w = 17 * cm
    max_h = 22 * cm
    ratio = min(max_w / iw, max_h / ih) * 72 / 72  # px-to-pt 1:1 baseline
    # ReportLab Image takes width/height in points (1 cm ~ 28.35 pt)
    target_w = iw * ratio
    target_h = ih * ratio
    # Recompute using cm-based bound to be safe
    scale = min(max_w / iw, max_h / ih)
    img = Image(image_path, width=iw * scale, height=ih * scale)
    img.hAlign = "CENTER"
    story.append(img)

    # ---- Footer page ----
    story.append(PageBreak())
    story.append(Paragraph("4. Notes UML", h1))
    notes = [
        ("Heritage", "Utilisateur est specialise en Client, Admin et Employe. "
                     "Produit est specialise en Accessoire et PieceRechange."),
        ("Composition", "Panier contient ses lignes de produits ; les lignes "
                        "n'existent pas sans le panier."),
        ("Agregation", "Une Commande est issue d'un Panier ; le panier peut "
                       "preexister puis etre converti en commande."),
        ("Dependance", "La Facture est <i>reglee par</i> un Paiement (lien "
                       "ponctuel, pas de possession)."),
        ("Paiement", "Mode unique : main a main. Aucun paiement en ligne."),
    ]
    for title, text in notes:
        story.append(Paragraph(title, h2))
        story.append(Paragraph(text, body))

    doc.build(story)
    print(f"[+] PDF saved -> {PDF_PATH}")
    return PDF_PATH


if __name__ == "__main__":
    img = render_diagram()
    build_pdf(img)
