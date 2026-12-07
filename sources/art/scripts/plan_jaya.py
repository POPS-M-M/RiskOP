"""Jaya — plan de masse (vue de dessus) depuis jy_plan.py : île en U et Mouth Bay, Mock Town et port, maison de Cricket et son
château de contreplaqué (niveau 4), South Grave, bois, badges. → art/out/jaya/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, jy_plan as P

Z = {'port': (228, 212, 172), 'ville': (228, 212, 172), 'cricket': (184, 168, 120), 'rivage': (232, 216, 168), 'jungle': (46, 90, 42), 'bois': (106, 154, 72)}


def extra(d, X):
    cx, cy = P.at_coast(P.CRICKET_A, .86); d.rectangle((X(cx - 1.5), X(cy - 3.2), X(cx + 1.5), X(cy + 3.2)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', *P.MOCK[:2], 'Mock Town [C]'), ('2', *P.at_coast(P.CRICKET_A, .75), 'Maison de Cricket et château de contreplaqué, niveau 4 [C]'),
       ('3', 8, -18, 'Mouth Bay entre les « mâchoires » [C]'), ('4', *P.SOUTH_GRAVE[:2], 'South Grave, forêt pluviale [C]'), ('5', *P.at_coast(P.PORT_A, .8), 'Port de Mock Town [I]')]
RI.plan_image(P, 'jaya', 'Jaya', Z, lab, extra)
