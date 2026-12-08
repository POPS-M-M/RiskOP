"""Weatheria — plan de masse (vue de dessus) depuis we_plan.py : socle de nuages, jardin des Weather Balls, centre de recherche
(niveau 4), village de maisons rondes, labos, mâts d'anémomètres, quai des navires à ballon, badges.
→ art/out/weatheria/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, we_plan as P

Z = {'nuage': (240, 244, 250), 'jardin': (122, 170, 90), 'centre': (220, 216, 204), 'quai': (220, 216, 204), 'village': (204, 216, 164), 'pre': (154, 196, 106)}


def extra(d, X):
    cx, cy = P.CENTRE; d.ellipse((X(cx - 2.4), X(cy - 2.4), X(cx + 2.4), X(cy + 2.4)), fill=(64, 80, 190), outline=(30, 30, 30))
    for mx, my in P.MATS: d.ellipse((X(mx - .5), X(my - .5), X(mx + .5), X(my + .5)), fill=(74, 76, 84))


lab = [('1', *P.CENTRE, 'Centre de recherche du temps, niveau 4 [C étude ; I bâtiment]'), ('2', *P.JARDIN[:2], 'Jardin des Weather Balls [C]'),
       ('3', *P.VILLAGE[:2], 'Village [I]'), ('4', *P.at_coast(P.QUAI_A, .82), 'Quai des navires à ballon [C]'), ('5', *P.MATS[0], 'Mâts d\'anémomètres [I]'),
       ('6', *P.at_coast(math.radians(200), .95), 'Socle de nuages [I]')]
RI.plan_image(P, 'weatheria', 'Weatheria', Z, lab, extra)
