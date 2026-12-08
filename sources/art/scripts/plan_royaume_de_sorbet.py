"""Royaume de Sorbet — plan de masse (vue de dessus) depuis so_plan.py : capitale couleur sorbet, palais, église et maison
d'enfants, villages, vignes, port, phare (niveau 4), badges. → art/out/royaume_de_sorbet/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, so_plan as P

Z = {'port': (216, 200, 164), 'palais': (230, 210, 200), 'eglise': (200, 196, 180), 'rivage': (232, 216, 168), 'capitale': (216, 200, 164),
     'village': (210, 196, 160), 'vignes': (140, 160, 74), 'campagne': (154, 184, 90)}


def extra(d, X):
    px, py, pr = P.PALAIS; d.rectangle((X(px - 3), X(py - 2), X(px + 3), X(py + 2)), fill=(251, 232, 216), outline=(184, 90, 58), width=4)
    ex, ey = P.EGLISE; d.rectangle((X(ex - 1), X(ey - 1.6), X(ex + 1), X(ey + 2)), fill=(194, 185, 166), outline=(60, 60, 60), width=3)
    hx, hy = P.at_coast(P.PHARE_A, .92); d.ellipse((X(hx - 1.2), X(hy - 1.2), X(hx + 1.2), X(hy + 1.2)), fill=(64, 80, 190))


lab = [('1', *P.PALAIS[:2], 'Palais royal [C? ; forme I]'), ('2', *P.EGLISE, "Église et maison d'enfants [C? ; I]"), ('3', *P.CAPITALE[:2], 'Capitale couleur sorbet [I]'),
       ('4', *P.VILLAGES[0][:2], 'Villages [I]'), ('5', 16, 8, 'Vignes et oliviers [I]'), ('6', *P.at_coast(P.PORT_A, .8), 'Port [I]'), ('7', *P.at_coast(P.PHARE_A, .8), 'Phare, niveau 4 [I]')]
RI.plan_image(P, 'royaume_de_sorbet', 'Royaume de Sorbet', Z, lab, extra)
