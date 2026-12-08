"""Lodestar — plan de masse (vue de dessus) depuis ls_plan.py : piton de magnétite, mines, ville d'escale, place à rose des vents,
port, observatoire du cap (niveau 4), forêt, badges. → art/out/lodestar/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, ls_plan as P

Z = {'piton': (70, 72, 80), 'eboulis': (110, 112, 100), 'ville': (180, 172, 130), 'place': (232, 220, 192), 'port': (190, 182, 160),
     'cap': (140, 160, 110), 'rivage': (200, 186, 144), 'foret': (80, 128, 70)}


def extra(d, X):
    for mx, my in P.MINES: d.rectangle((X(mx - .8), X(my - .8), X(mx + .8), X(my + .8)), fill=(20, 20, 24))
    ox, oy = P.at_coast(P.OBS_A, .86); d.ellipse((X(ox - 2), X(oy - 2), X(ox + 2), X(oy + 2)), fill=(64, 80, 190))


px, py = P.PITON[:2]
lab = [('1', px, py, 'Piton de magnétite [I]'), ('2', *P.MINES[1], 'Mines au pied du piton [I]'), ('3', P.PLACE[0], P.PLACE[1], 'Place à rose des vents [I]'),
       ('4', -10, 12, "Ville d'escale [I]"), ('5', *P.at_coast(P.PORT_A, .8), 'Port, navires marchands [I]'),
       ('6', *P.at_coast(P.OBS_A, .72), 'Observatoire du cap, niveau 4 [I]'), ('7', -14, -14, 'Forêt de pins [I]')]
RI.plan_image(P, 'lodestar', 'Lodestar', Z, lab, extra)
