"""Skypiea — plan de masse (vue de dessus) depuis sk_plan.py : mer blanche, Upper Yard et jungle géante, Giant Jack, ruines de
Shandora, cloche d'or, autel, route lactée, île des Anges, village shandia, Porte du Ciel (niveau 4), badges.
→ art/out/skypiea/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, sk_plan as P

Z = {'bord': (230, 238, 246), 'mer_blanche': (214, 230, 244), 'upper': (110, 150, 80), 'shandora': (200, 180, 140), 'autel': (150, 120, 90),
     'anges': (250, 250, 252), 'shandia': (240, 244, 250), 'route': (255, 250, 230)}


def extra(d, X):
    x, y = P.JACK; d.ellipse((X(x - 1.6), X(y - 1.6), X(x + 1.6), X(y + 1.6)), fill=(60, 130, 50), outline=(20, 60, 20), width=3)
    d.ellipse((X(x + 1), X(y - 4), X(x + 4), X(y - 1)), fill=(240, 190, 40), outline=(120, 90, 20), width=3)
    x, y = P.at_coast(P.PORTE, .86); d.rectangle((X(x - 2.5), X(y - .8), X(x + 2.5), X(y + .8)), fill=(64, 80, 190))


lab = [('1', P.JACK[0] + 2.5, P.JACK[1] + 2.5, 'Giant Jack, haricot géant [C]'), ('2', P.JACK[0] + 4.5, P.JACK[1] - 3, 'Cloche d\'or sur un nuage [C ; hauteur I]'),
       ('3', P.SHANDORA[0] - 4, P.SHANDORA[1] + 3, 'Ruines de Shandora [C]'), ('4', P.AUTEL[0], P.AUTEL[1] + 2.5, 'Autel sacrificiel [C]'),
       ('5', 2, -16, 'Upper Yard : jungle géante [C]'), ('6', 6, 5, 'Route lactée [C]'), ('7', P.ANGES[0], P.ANGES[1], 'Île des Anges, maisons de nuage [C ; C?]'),
       ('8', P.SHANDIA[0], P.SHANDIA[1], 'Village shandia : tipis, totems [C]'), ('9', *P.at_coast(P.PORTE, .8), 'Porte du Ciel, niveau 4 [C ; niveau I]')]
RI.plan_image(P, 'skypiea', 'Skypiea', Z, lab, extra)
