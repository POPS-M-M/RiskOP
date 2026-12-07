"""Île de Karakuri — plan de masse (vue de dessus) depuis kr_plan.py : montagne aux deux boulons géants, laboratoire de Vegapunk
(niveau 4), ville mécanique de Baldimore, ateliers, port, badges. → art/out/ile_de_karakuri/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, kr_plan as P

Z = {'port': (210, 214, 222), 'montagne': (200, 204, 212), 'labo': (196, 200, 208), 'ville': (214, 218, 226), 'rivage': (226, 230, 236), 'neige': (240, 242, 248)}


def extra(d, X):
    mx, my, mr, mh = P.MONT
    for a in P.BOULONS:
        x0, y0 = mx + math.cos(a) * mr * .42, my + math.sin(a) * mr * .42; x1, y1 = x0 + math.cos(a) * 4.5, y0 + math.sin(a) * 4.5
        d.line((X(x0), X(y0), X(x1), X(y1)), fill=(110, 118, 128), width=14)
    lx, ly = P.LABO; d.rectangle((X(lx - 3), X(ly - 2), X(lx + 3), X(ly + 2)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', *P.MONT[:2], 'Plus haute montagne et ses deux boulons géants [C]'), ('2', *P.LABO, 'Laboratoire de Vegapunk, niveau 4 [C]'),
       ('3', *P.VILLE[:2], 'Baldimore, ville mécanique [C pays ; I ville]'), ('4', *P.at_coast(P.PORT_A, .8), 'Port [I]'), ('5', 16, 10, 'Ateliers et sapins enneigés [I]')]
RI.plan_image(P, 'ile_de_karakuri', 'Île de Karakuri', Z, lab, extra)
