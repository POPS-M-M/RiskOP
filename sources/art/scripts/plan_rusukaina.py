"""Rusukaina — plan de masse (vue de dessus) depuis ru_plan.py : quatre secteurs de saison, deux sommets, arbre-refuge
(niveau 4), ruines du village abandonné, campement, badges. → art/out/rusukaina/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, ru_plan as P

Z = {'hiver': (236, 240, 244), 'automne': (210, 160, 80), 'ete': (90, 168, 58), 'printemps': (160, 210, 110), 'sommet': (250, 250, 252),
     'clairiere': (170, 210, 120), 'ruines': (176, 166, 140), 'plage': (232, 216, 168), 'roche': (130, 124, 116)}


def extra(d, X):
    x, y = P.ARBRE; d.ellipse((X(x - 2), X(y - 2), X(x + 2), X(y + 2)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', *P.ARBRE, "Arbre que les animaux évitent, niveau 4 [C]"), ('2', -14, -2, 'Secteur hiver [I : 48 saisons C]'), ('3', 8, -3, 'Secteur automne [I]'),
       ('4', 17, 8, 'Secteur été [I]'), ('5', *P.RUINES, 'Ruines du village disparu [C habitants / I]'), ('6', *P.CAMP, "Campement d'entraînement [I]"),
       ('7', P.PICS[0][0], P.PICS[0][1], 'Sommets rocheux [I]')]
RI.plan_image(P, 'rusukaina', 'Rusukaina', Z, lab, extra)
