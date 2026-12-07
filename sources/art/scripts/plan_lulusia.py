"""Lulusia — plan de masse (vue de dessus) depuis lu_plan.py : ville en terrasses et palais, grand escalier, rivière, forêt,
campagne, port, fort de guet (niveau 4), badges. → art/out/lulusia/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, lu_plan as P

Z = {'riviere': (58, 106, 138), 'port': (216, 208, 188), 'palais': (236, 230, 216), 'terrasse0': (216, 208, 188), 'terrasse1': (222, 214, 196), 'terrasse2': (228, 222, 206),
     'talus': (138, 160, 96), 'rivage': (224, 212, 168), 'foret': (62, 122, 58), 'campagne': (138, 176, 90)}


def extra(d, X):
    cx, cy = P.COLLINE[:2]
    for r, z in P.TERRASSES: d.ellipse((X(cx - r), X(cy - r), X(cx + r), X(cy + r)), outline=(150, 140, 120), width=4)
    d.ellipse((X(cx - 2.2), X(cy - 2.2), X(cx + 2.2), X(cy + 2.2)), fill=(90, 168, 138), outline=(40, 90, 70), width=3)
    fx, fy = P.at_coast(P.FORT_A, .88); d.rectangle((X(fx - 2), X(fy - 2), X(fx + 2), X(fy + 2)), fill=(64, 80, 190))


cx, cy = P.COLLINE[:2]
lab = [('1', cx, cy - 4, 'Palais à coupoles [I]'), ('2', cx + 7.5, cy + 3, 'Ville en terrasses [I]'), ('3', cx - 10, cy - 1.6, 'Grand escalier [I]'),
       ('4', -16, 6, 'Rivière [I]'), ('5', -14, -10, 'Forêt [I]'), ('6', *P.at_coast(P.PORT_A, .8), 'Port [I]'), ('7', *P.at_coast(P.FORT_A, .76), 'Fort de guet, niveau 4 [I]')]
RI.plan_image(P, 'lulusia', 'Lulusia', Z, lab, extra)
