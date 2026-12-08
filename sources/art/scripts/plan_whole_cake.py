"""Whole Cake Island — plan de masse (vue de dessus) depuis wc_plan.py : Whole Cake Chateau, Sweet City et sa rivière de jus, collines,
Seducing Woods, cascade de jus de pomme et maison de Brûlée, rivière de jus de melon, lac Aprico et son port, rive de meringue,
baie de corail, bâtiment-gâteau sombre, badges. → art/out/whole_cake/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, wc_plan as P

Z = {'lac': (240, 170, 90), 'riv_jus': (250, 160, 60), 'riv_melon': (150, 210, 110), 'riv_lac': (240, 170, 90), 'meringue': (252, 250, 244),
     'corail': (250, 140, 150), 'port': (220, 190, 150), 'plage': (246, 226, 196), 'chateau': (240, 170, 200), 'parvis': (250, 236, 220),
     'bois': (120, 180, 110), 'city': (246, 214, 196), 'colline': (230, 190, 210), 'pres': (190, 226, 150)}


def pt(x, y, z_):
    if z_ == 'city' and P.rue_d(x, y) < .55: return (255, 248, 236)
    return None


def extra(d, X):
    x, y, r = P.CHATEAU; d.ellipse((X(x - r), X(y - r), X(x + r), X(y + r)), fill=(236, 140, 180), outline=(150, 60, 100), width=6)
    x, y = P.CASCADE; d.rectangle((X(x - .8), X(y - 1.5), X(x + .8), X(y + 1.5)), fill=(240, 200, 60))
    x, y = P.BRULEE; d.rectangle((X(x - 1), X(y - 1), X(x + 1), X(y + 1)), fill=(160, 100, 60))
    x, y = P.at_coast(P.SOMBRE_A, .82); d.rectangle((X(x - 2), X(y - 2), X(x + 2), X(y + 2)), fill=(70, 50, 60))


lab = [('1', P.CHATEAU[0], P.CHATEAU[1], 'Whole Cake Chateau, bougies au sommet [C]'), ('2', P.CITY[0], P.CITY[1], 'Sweet City, maisons de bonbons et biscuits [C]'),
       ('3', -13, -1, 'Rivière de jus qui traverse la ville [C ; tracé I]'), ('4', -17, -18, 'Collines (vivantes autour de la ville) [C ; sans visage]'),
       ('5', P.BOIS[0] - 2, P.BOIS[1] + 3, 'Seducing Woods [C]'), ('6', P.CASCADE[0], P.CASCADE[1] - 2.5, 'Cascade de jus de pomme, maison de Brûlée [C]'),
       ('7', P.LAC[0], P.LAC[1], 'Lac Aprico, port vers la mer [C]'), ('8', *P.at_coast(D := math.radians(135), .95), 'Rive de meringue (sud-ouest) [C]'),
       ('9', *P.at_coast(P.CORAIL_A, .9), 'Baie de corail (est) [C]'), ('10', *P.at_coast(P.SOMBRE_A, .72), 'Bâtiment-gâteau sombre (nord-ouest) [C]')]
RI.plan_image(P, 'whole_cake', 'Whole Cake Island', Z, lab, extra, pt)
