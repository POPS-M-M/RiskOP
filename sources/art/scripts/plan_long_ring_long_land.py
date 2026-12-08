"""Long Ring Long Land — plan de masse (vue de dessus) depuis ll_plan.py : anneau de dix îles, gués, lagon, maison-poteau
(niveau 4), campement et piste, yourtes, badges. → art/out/long_ring_long_land/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, ll_plan as P

Z = {'plaine': (160, 200, 100), 'plage': (236, 220, 172), 'gue': (216, 200, 160), 'lagon': (106, 180, 176), 'eau': (106, 180, 176)}


def extra(d, X):
    x, y = P.POTEAU; d.ellipse((X(x - 1.2), X(y - 1.2), X(x + 1.2), X(y + 1.2)), fill=(64, 80, 190), outline=(30, 30, 30))


g = ((P.centre_ile(0)[0] + P.centre_ile(1)[0]) / 2, (P.centre_ile(0)[1] + P.centre_ile(1)[1]) / 2)
lab = [('1', *P.CENTRE, 'Anneau de dix îles autour du lagon [C]'), ('2', *g, "Gué qui n'émerge qu'une fois par an [C]"), ('3', *P.POTEAU, 'Maison au sommet d\'un long poteau, niveau 4 [C?]'),
       ('4', *P.CAMP, 'Campement et piste de jeux [C?]'), ('5', *P.YOURTES, 'Yourtes de nomades [I]'), ('6', *P.centre_ile(1), 'Grandes plaines, peupliers élancés [C] / [I]')]
RI.plan_image(P, 'long_ring_long_land', 'Long Ring Long Land', Z, lab, extra)
