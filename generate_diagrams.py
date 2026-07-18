# -*- coding: utf-8 -*-
"""Génère deux diagrammes : cycle en cascade + représentation UML."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os

OUT_DIR = r"C:\Users\nadhe\Desktop\car-factory\docs"
os.makedirs(OUT_DIR, exist_ok=True)


# ── 1. CYCLE EN CASCADE ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
ax.set_xlim(0, 11)
ax.set_ylim(0, 6)
ax.axis('off')

phases = [
    ("Analyse\ndes besoins",      "#4E79A7"),
    ("Conception",                "#59A14F"),
    ("Implémentation",            "#F28E2B"),
    ("Tests",                     "#E15759"),
    ("Déploiement\n& Maintenance","#76B7B2"),
]

box_w, box_h = 1.9, 1.0
x_start, y_start = 0.4, 4.6
dx, dy = 2.0, -0.9

for i, (label, color) in enumerate(phases):
    x = x_start + i * dx
    y = y_start + i * dy
    box = FancyBboxPatch(
        (x, y), box_w, box_h,
        boxstyle="round,pad=0.05",
        linewidth=1.5, edgecolor="#222", facecolor=color, alpha=0.85,
    )
    ax.add_patch(box)
    ax.text(x + box_w / 2, y + box_h / 2, label,
            ha="center", va="center", fontsize=11, color="white", weight="bold")

    if i < len(phases) - 1:
        x2 = x_start + (i + 1) * dx
        y2 = y_start + (i + 1) * dy
        arrow = FancyArrowPatch(
            (x + box_w, y + 0.1),
            (x2, y2 + box_h - 0.1),
            arrowstyle="->", mutation_scale=20,
            color="#333", linewidth=2,
        )
        ax.add_patch(arrow)

ax.text(5.5, 5.7, "Cycle de développement en cascade",
        ha="center", fontsize=14, weight="bold", color="#1F3A5F")

plt.tight_layout()
cascade_path = os.path.join(OUT_DIR, "cascade.png")
plt.savefig(cascade_path, dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print("OK ->", cascade_path)


# ── 2. REPRÉSENTATION UML ────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 7))
ax.set_xlim(0, 11)
ax.set_ylim(0, 7)
ax.axis('off')

ax.text(5.5, 6.5, "Diagrammes UML 2.0",
        ha="center", fontsize=16, weight="bold", color="#1F3A5F")

# Bloc central UML
center = FancyBboxPatch(
    (4.3, 2.9), 2.4, 1.3,
    boxstyle="round,pad=0.1",
    linewidth=2, edgecolor="#1F3A5F", facecolor="#1F3A5F",
)
ax.add_patch(center)
ax.text(5.5, 3.55, "UML",
        ha="center", va="center", fontsize=22, color="white", weight="bold")

# Branches : structurels et comportementaux
structurels = [
    ("Diagramme\nde classes",         1.0, 5.0, "#4E79A7"),
    ("Diagramme\nd'objets",           1.0, 3.5, "#4E79A7"),
    ("Diagramme\nde composants",      1.0, 2.0, "#4E79A7"),
]
comportementaux = [
    ("Diagramme\nde cas d'utilisation", 8.5, 5.0, "#F28E2B"),
    ("Diagramme\nde séquence",          8.5, 3.5, "#F28E2B"),
    ("Diagramme\nd'activité",           8.5, 2.0, "#F28E2B"),
]

box_w, box_h = 1.7, 0.95
for items in (structurels, comportementaux):
    for label, x, y, color in items:
        box = FancyBboxPatch(
            (x, y - box_h / 2), box_w, box_h,
            boxstyle="round,pad=0.05",
            linewidth=1.5, edgecolor="#222", facecolor=color, alpha=0.85,
        )
        ax.add_patch(box)
        ax.text(x + box_w / 2, y, label,
                ha="center", va="center", fontsize=10, color="white", weight="bold")

        # Ligne vers le centre UML
        cx, cy = 5.5, 3.55
        sx = x + box_w if x < 5 else x
        arrow = FancyArrowPatch(
            (sx, y), (cx + (-1.2 if x < 5 else 1.2), cy),
            arrowstyle="-", linewidth=1.5, color="#666",
        )
        ax.add_patch(arrow)

# Légendes des familles
ax.text(1.85, 5.85, "Diagrammes structurels",
        ha="center", fontsize=11, weight="bold", color="#4E79A7")
ax.text(9.35, 5.85, "Diagrammes comportementaux",
        ha="center", fontsize=11, weight="bold", color="#F28E2B")

ax.text(5.5, 0.8,
        "Langage de modélisation unifié pour la conception orientée objet",
        ha="center", fontsize=10, style="italic", color="#555")

plt.tight_layout()
uml_path = os.path.join(OUT_DIR, "uml.png")
plt.savefig(uml_path, dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print("OK ->", uml_path)
