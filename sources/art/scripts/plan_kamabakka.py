"""Royaume de Kamabakka — plan de masse (vue de dessus) depuis km_plan.py : palais sur sa colline, village de cottages, grande allée,
théâtre en plein air, lagon, forêt rose, champs de fleurs, port, base révolutionnaire (niveau 4), badges.
→ art/out/kamabakka/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, km_plan as P

Z = {'plage': (244, 222, 210), 'port': (226, 206, 190), 'lagon': (230, 120, 170), 'rive': (240, 180, 200), 'palais': (236, 190, 214),
     'theatre': (250, 220, 150), 'base': (170, 170, 170), 'village': (240, 206, 220), 'foret': (214, 120, 170), 'fleurs': (240, 160, 200)}
FL = [(250, 140, 190), (255, 220, 120), (250, 250, 250)]


def pt(x, y, z_):
    if z_ == 'fleurs': return FL[P.fleurs(x, y)]
    if z_ in ('village', 'palais', 'foret') and P.allee_d(x, y) < .8: return (250, 236, 210)
    return None


def extra(d, X):
    x, y, r = P.PALAIS; d.rectangle((X(x - 3), X(y - 2), X(x + 3), X(y + 2)), fill=(220, 60, 140), outline=(80, 20, 50), width=3)
    x, y, r = P.THEATRE; d.ellipse((X(x - r), X(y - r), X(x + r), X(y + r)), outline=(150, 90, 30), width=6)
    x, y = P.BASE; d.rectangle((X(x - 2.4), X(y - 2.4), X(x + 2.4), X(y + 2.4)), outline=(64, 80, 190), width=6)


lab = [('1', P.PALAIS[0], P.PALAIS[1] - 3.2, 'Palais royal sur sa colline [C? ; forme I]'), ('2', P.VILLAGE[0] - 3, P.VILLAGE[1] + 3, 'Village de cottages roses à froufrous [C : rose, froufrous ; I]'),
       ('3', P.THEATRE[0], P.THEATRE[1], 'Théâtre en plein air [I]'), ('4', P.LAGON[0], P.LAGON[1], 'Lagon rose [I]'), ('5', -20, -6, 'Forêt de plantes roses [C]'),
       ('6', 21, 5, 'Champs de fleurs [I]'), ('7', *P.at_coast(P.PORT_A, .8), 'Port [I]'), ('8', P.BASE[0], P.BASE[1] - 3.4, 'Base révolutionnaire, niveau 4 [C ; forme I]')]
RI.plan_image(P, 'kamabakka', 'Royaume de Kamabakka', Z, lab, extra, pt)
