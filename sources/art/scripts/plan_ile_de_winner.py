"""Île de Winner — plan de masse (vue de dessus) depuis wi_plan.py : montagne coupée à plat, sommet tranché couché, rochers fendus,
bois, lande, village de pêcheurs et port, phare (niveau 4), badges. → art/out/ile_de_winner/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, wi_plan as P

Z = {'port': (200, 184, 144), 'coupe': (168, 156, 136), 'montagne': (122, 114, 104), 'village': (200, 184, 144), 'rivage': (216, 200, 152), 'bois': (62, 106, 58), 'lande': (122, 154, 82)}


def extra(d, X):
    sx, sy = P.SOMMET; d.polygon([(X(sx - 1.2), X(sy - 4)), (X(sx + 1.2), X(sy - 4)), (X(sx + 3.5), X(sy + 4)), (X(sx - 3.5), X(sy + 4))], fill=(168, 156, 136), outline=(90, 84, 76))
    hx, hy = P.at_coast(P.PHARE_A, .9); d.ellipse((X(hx - 1.2), X(hy - 1.2), X(hx + 1.2), X(hy + 1.2)), fill=(64, 80, 190))


lab = [('1', *P.MONT[:2], 'Montagne coupée à plat [C]'), ('2', *P.SOMMET, 'Sommet tranché couché [I]'), ('3', 8, -10, 'Bois [I]'),
       ('4', *P.VILLAGE[:2], 'Village de pêcheurs [I]'), ('5', *P.at_coast(P.PORT_A, .8), 'Port [I]'), ('6', *P.at_coast(P.PHARE_A, .78), 'Phare, niveau 4 [I]')]
RI.plan_image(P, 'ile_de_winner', 'Île de Winner', Z, lab, extra)
