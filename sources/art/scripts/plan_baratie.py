"""Baratie — plan de masse (vue de dessus) depuis ba_plan.py : lagon, îlots de sable à palmiers, restaurant flottant au mouillage
(niveau 4) et ses deux annexes, pontons, badges. → art/out/baratie/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, ba_plan as P

Z = {'ilot': (200, 204, 140), 'plage': (240, 226, 184), 'lagon': (120, 190, 210)}


def extra(d, X):
    bx, by, bc = P.BARATIE; ca, sa = math.cos(bc), math.sin(bc)
    pts = [(bx + ca * 8.8 * math.cos(t) - sa * 4.6 * math.sin(t), by + sa * 8.8 * math.cos(t) + ca * 4.6 * math.sin(t)) for t in [k / 24 * 2 * math.pi for k in range(24)]]
    d.polygon([(X(x), X(y)) for x, y in pts], fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', *P.BARATIE[:2], 'Restaurant flottant au mouillage, niveau 4 [C]'), ('2', P.BARATIE[0] + 6.6, P.BARATIE[1] + 1.4, 'Bateaux annexes [C]'),
       ('3', *P.ILOTS[2][:2], 'Îlots : réserves du restaurant [I]'), ('4', *P.ILOTS[4][:2], 'Îlots : cabanes de pêcheurs [I]'), ('5', -6, 4, 'Lagon [I]')]
RI.plan_image(P, 'baratie', 'Baratie', Z, lab, extra)
