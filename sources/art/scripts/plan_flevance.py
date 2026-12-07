"""Flevance — plan de masse (vue de dessus) depuis fl_plan.py : Ville blanche et hôpital, château royal (niveau 4), colline et
entrées de mine, prairies blanches, port, badges. → art/out/flevance/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, fl_plan as P

Z = {'port': (236, 238, 242), 'palais': (226, 228, 236), 'colline': (214, 218, 226), 'hopital': (250, 250, 252), 'ville': (240, 240, 244),
     'rivage': (226, 228, 232), 'prairie': (232, 234, 240)}


def extra(d, X):
    px, py = P.PALAIS[:2]; d.ellipse((X(px - 2.4), X(py - 2.4), X(px + 2.4), X(py + 2.4)), fill=(64, 80, 190), outline=(30, 30, 30))
    hx, hy = P.HOPITAL; d.rectangle((X(hx - 2.8), X(hy - 2.0), X(hx + 2.8), X(hy + 2.6)), outline=(30, 30, 36), width=3)
    cx, cy, cr, ch = P.COLLINE
    for a in P.MINES:
        x, y = cx + math.cos(a) * cr * .78, cy + math.sin(a) * cr * .78; d.rectangle((X(x - .6), X(y - .6), X(x + .6), X(y + .6)), fill=(30, 30, 30))


lab = [('1', *P.VILLE[:2], 'Ville blanche, carreaux blancs [C]'), ('2', *P.HOPITAL, 'Hôpital-école et grilles de fer forgé [C]'),
       ('3', *P.PALAIS[:2], 'Château royal, niveau 4 [C? / I]'), ('4', *P.COLLINE[:2], 'Colline du plomb ambré, mines [C? / I]'),
       ('5', 14, 8, 'Prairies et arbres blancs [C]'), ('6', *P.at_coast(P.PORT_A, .8), 'Port [I]')]
RI.plan_image(P, 'flevance', 'Flevance', Z, lab, extra)
