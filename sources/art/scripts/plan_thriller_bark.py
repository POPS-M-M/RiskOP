"""Thriller Bark — plan de masse (vue de dessus) depuis th_plan.py : rempart extérieur et porte, forêt morte, douve, mur intérieur
en ruine, cour, manoir gothique, tour-mât et pont-jardin, chaînes, cimetière, badges. → art/out/thriller_bark/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, th_plan as P

Z = {'rempart': (78, 68, 60), 'entree': (106, 96, 82), 'douve': (70, 110, 120), 'pont': (110, 106, 98), 'mur': (110, 106, 98),
     'cour': (124, 118, 108), 'cimetiere': (100, 104, 76), 'foret': (82, 78, 60)}


def extra(d, X):
    tx, ty = P.MAT
    for a in P.CHAINES:
        cx, cy = P.at_coast(a, .965); d.line((X(tx), X(ty), X(cx), X(cy)), fill=(40, 40, 46), width=3)
    mx, my = P.MANOIR; d.line((X(mx), X(my), X(tx), X(ty)), fill=(150, 146, 136), width=7)
    d.rectangle((X(mx - 4), X(my - 2), X(mx + 4), X(my + 2)), fill=(96, 90, 104), outline=(40, 40, 46))
    d.ellipse((X(tx - 2.3), X(ty - 2.3), X(tx + 2.3), X(ty + 2.3)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', *P.MAT, 'Tour-mât, niveau 4 [C]'), ('2', *P.MANOIR, 'Manoir gothique [C]'), ('3', 1, -4.5, 'Pont-jardin [C]'),
       ('4', -1, 13.8, 'Douve et mur en ruine [C]'), ('5', -20, -6, 'Forêt morte [C]'), ('6', *P.CIMETIERE[:2], 'Cimetière [C]'),
       ('7', *P.at_coast(P.PORTE_A, .82), 'Porte du rempart [C]'), ('8', *P.at_coast(P.CHAINES[0], .8), 'Chaînes [C]')]
RI.plan_image(P, 'thriller_bark', 'Thriller Bark', Z, lab, extra)
