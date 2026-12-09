"""Île de Dawn — plan de masse (vue de dessus) depuis dw_plan.py : capitale de Goa (château, Haute Ville, ville basse, mur),
Gray Terminal, mont Colubo et forêt, village de Fuchsia et moulin, champs, ports, badges.
→ art/out/ile_de_dawn/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, dw_plan as P
D_FAL = P.D(240)

Z = {'haute_ville': (220, 214, 200), 'ville_basse': (196, 184, 160), 'mur': (150, 140, 120), 'gray': (110, 104, 96), 'fuchsia': (210, 196, 150),
     'port_fuchsia': (200, 186, 150), 'port_goa': (200, 186, 150), 'champs': (196, 186, 100), 'rivage': (216, 200, 152), 'colubo': (60, 120, 54),
     'foret': (70, 130, 60), 'prairie': (110, 164, 80), 'falaise': (128, 116, 100), 'faubourg': (186, 172, 150)}


def extra(d, X):
    gx, gy = P.GOA; d.rectangle((X(gx - 2.6), X(gy - 2.2), X(gx + 2.6), X(gy + 2.2)), fill=(58, 90, 154), outline=(20, 30, 60), width=3)
    for r in (P.MUR_R, P.HAUTE_R): d.ellipse((X(gx - r), X(gy - r), X(gx + r), X(gy + r)), outline=(120, 110, 90), width=5)
    fx, fy = P.FUCHSIA[0] + 3.5, P.FUCHSIA[1] - 2.5; d.ellipse((X(fx - 1), X(fy - 1), X(fx + 1), X(fy + 1)), fill=(240, 240, 230), outline=(160, 60, 40), width=3)
    for (x, y) in (P.DADAN, P.CABANE_ARBRE): d.rectangle((X(x - .9), X(y - .9), X(x + .9), X(y + .9)), fill=(140, 96, 60))
    for a in P.JETEES:
        x0, y0 = P.at_coast(a, .95); x1, y1 = P.at_coast(a, 1.14); d.line((X(x0), X(y0), X(x1), X(y1)), fill=(120, 80, 50), width=6)
    pts = P.digue_pts(); d.line([(X(x), X(y)) for x, y in pts], fill=(150, 140, 125), width=9)
    px, py = pts[-1]; d.ellipse((X(px - .8), X(py - .8), X(px + .8), X(py + .8)), fill=(200, 60, 50))


gx, gy = P.GOA
lab = [('1', gx, gy - 3.5, 'Château de Goa [C : capitale ; C? château]'), ('2', gx + 3.5, gy + 3, 'Haute Ville [C?]'), ('3', gx - 8, gy + 4, 'Ville basse et mur [C?]'),
       ('4', P.GRAY[0], P.GRAY[1], 'Gray Terminal, décharge [C]'), ('5', P.COLUBO[0], P.COLUBO[1], 'Mont Colubo [C]'), ('6', -4, -6, 'Forêt du milieu [C]'),
       ('7', P.FUCHSIA[0], P.FUCHSIA[1], 'Village de Fuchsia, moulin [C ; C?]'), ('8', P.CHAMPS[0], P.CHAMPS[1], 'Terres agricoles [C]'),
       ('9', P.DADAN[0], P.DADAN[1] - 2, 'Cabane de montagne [C?]'), ('10', *P.at_coast(P.GOA_PORT, .8), 'Grand port : jetées, digue, phare [I]'), ('11', *P.at_coast(D_FAL, .9), 'Falaises [I]')]
RI.plan_image(P, 'ile_de_dawn', 'Île de Dawn', Z, lab, extra)
