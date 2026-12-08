"""Dressrosa — plan de masse (vue de dessus) depuis dr_plan.py : plateau du Roi en couronne, palais, maison des Jouets, colline des
Fleurs, Colisée de la Corrida (Acacia), Sebio, Primula, Carta en ruines, rochers de bord, ports, pont de fer vers Green Bit, badges.
→ art/out/dressrosa/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, dr_plan as P

Z = {'plage': (240, 222, 180), 'port': (220, 200, 160), 'rochers': (150, 120, 96), 'plateau': (170, 140, 110), 'fleurs': (240, 210, 60),
     'colisee': (220, 190, 150), 'carta': (110, 160, 90), 'parvis': (236, 220, 190), 'ville': (232, 200, 160)}


def pt(x, y, z_):
    if z_ == 'ville' and P.rue_d(x, y) < 1.0: return (250, 240, 220)
    return None


def extra(d, X):
    x, y, r, h = P.PLATEAU; d.ellipse((X(x - r), X(y - r), X(x + r), X(y + r)), outline=(120, 60, 30), width=6)
    d.rectangle((X(x - 2), X(y - 2), X(x + 2), X(y + 2)), fill=(200, 60, 80))
    x, y, r = P.COLISEE; d.ellipse((X(x - r), X(y - r * .8), X(x + r), X(y + r * .8)), outline=(150, 80, 40), width=8)
    a = P.PONT_A; x0, y0 = P.at_coast(a, .9); x1, y1 = P.at_coast(a, 1.15); d.line((X(x0), X(y0), X(x1), X(y1)), fill=(64, 80, 190), width=14)


lab = [('1', P.PLATEAU[0], P.PLATEAU[1] - 3, 'Plateau du Roi en couronne, palais au sommet [C]'), ('2', P.PLATEAU[0], P.PLATEAU[1] + 7.5, 'Maison des Jouets à la base [C]'),
       ('3', P.FLEURS[0], P.FLEURS[1], 'Colline des Fleurs, tournesols [C]'), ('4', P.COLISEE[0], P.COLISEE[1], 'Colisée de la Corrida, Acacia [C]'),
       ('5', *P.VILLES['sebio'], 'Sebio, port du sud [C]'), ('6', *P.VILLES['primula'], 'Primula (nord-ouest) [C]'), ('7', P.CARTA[0], P.CARTA[1] + 4, 'Carta : forêt, ruines [C]'),
       ('8', 20, -24, 'Rochers de bord, ports entre eux [C]'), ('9', *P.at_coast(P.PONT_A, .86), 'Pont de fer vers Green Bit, niveau 4 [C ; niveau I]')]
RI.plan_image(P, 'dressrosa', 'Dressrosa', Z, lab, extra, pt)
