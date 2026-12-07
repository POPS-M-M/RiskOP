"""Baterilla — plan de masse (vue de dessus) depuis bt_plan.py : cocoteraies, village de cabanes, paillotes, lagon et pontons, colline et
maison blanche (niveau 4), badges. → art/out/baterilla/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, bt_plan as P

Z = {'herbe': (124, 192, 80), 'colline': (90, 160, 64), 'plage': (244, 228, 180), 'lagon': (74, 192, 200)}


def extra(d, X):
    x, y = P.MAISON; d.rectangle((X(x - 1.3), X(y - 1), X(x + 1.3), X(y + 1)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', *P.MAISON, 'Maison blanche de la colline, niveau 4 [I]'), ('2', *P.VILLAGE, 'Village de cabanes [C], plan [I]'), ('3', *P.LAGON[:2], 'Lagon et pontons [I]'),
       ('4', -14, 18, 'Plages, paillotes et palmiers [C]'), ('5', P.COLLINE[0] + 5, P.COLLINE[1] + 4, 'Colline [I]')]
RI.plan_image(P, 'baterilla', 'Baterilla', Z, lab, extra)
