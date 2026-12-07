"""Tequila Wolf — plan de masse (vue de dessus) depuis tw_plan.py : pont immense (niveau 4) et son bout inachevé, maisons du
tablier, îlot enneigé (baraquements, tours de guet, carrière, tour d'escalier), îlots, badges.
→ art/out/tequila_wolf/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, tw_plan as P

Z = {'pont': (150, 146, 136), 'neige': (236, 240, 244), 'rive': (180, 186, 192), 'carriere': (130, 126, 118), 'eau': (110, 150, 170)}


def extra(d, X):
    for xp in P.PILES: d.rectangle((X(xp - 1), X(P.BY - P.DEMI), X(xp + 1), X(P.BY + P.DEMI)), fill=(64, 80, 190), outline=(30, 30, 30))
    d.rectangle((X(P.RAMPE[0] - 1.1), X(P.RAMPE[1] - 1.9), X(P.RAMPE[0] + 1.1), X(P.RAMPE[1] + .3)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', -12, P.BY, 'Pont immense en construction, niveau 4 [C]'), ('2', P.X1 + 5, P.BY - 5, 'Bout inachevé : piles, échafaudages, grue [I]'),
       ('3', *P.RAMPE, "Tour d'escalier vers le tablier [I]"), ('4', *P.CARRIERE, 'Carrière de pierre [I]'), ('5', 3, 4, 'Baraquements et tours de guet [I]'),
       ('6', *P.ILOTS[1][:2], 'Îlots enneigés [I]')]
RI.plan_image(P, 'tequila_wolf', 'Tequila Wolf', Z, lab, extra)
