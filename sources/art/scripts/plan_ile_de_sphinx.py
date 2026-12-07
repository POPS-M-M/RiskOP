"""Île de Sphinx — plan de masse (vue de dessus) depuis sp_plan.py : plateau et falaise, cascade et vasque, rivière, village et
cabinet du médecin, quartier en ruine, champs, port, phare (niveau 4), badges. → art/out/ile_de_sphinx/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, sp_plan as P

Z = {'port': (208, 188, 148), 'falaise': (160, 138, 112), 'plateau': (124, 154, 78), 'eau': (90, 168, 192), 'village': (208, 188, 148),
     'ruines': (168, 154, 124), 'rivage': (224, 204, 156), 'champs': (176, 176, 92)}


def extra(d, X):
    cx, cy = P.CASCADE; d.rectangle((X(cx - 1.2), X(P._bord(cx) + .4), X(cx + 1.2), X(P._bord(cx) + 1.1)), fill=(230, 244, 248), outline=(60, 90, 110))
    hx, hy = P.at_coast(P.PHARE_A, .9); d.ellipse((X(hx - 1.2), X(hy - 1.2), X(hx + 1.2), X(hy + 1.2)), fill=(64, 80, 190))


lab = [('1', *P.CASCADE, 'Cascade [C]'), ('2', *P.VILLAGE[:2], 'Village derrière la cascade [C]'), ('3', P.VILLAGE[0] - 2.5, P.VILLAGE[1] + 1.5, 'Cabinet du médecin [C?]'),
       ('4', *P.RUINES[:2], 'Constructions en ruine [C]'), ('5', -10, 6, 'Champs et vergers [I]'), ('6', -8, -16, 'Plateau [I]'),
       ('7', *P.at_coast(P.PORT_A, .8), 'Port [I]'), ('8', *P.at_coast(P.PHARE_A, .75), 'Phare, niveau 4 [I]')]
RI.plan_image(P, 'ile_de_sphinx', 'Île de Sphinx', Z, lab, extra)
