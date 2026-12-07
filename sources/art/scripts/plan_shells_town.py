"""Shells Town — plan de masse (vue de dessus) depuis st_plan.py : base de la Marine (enceinte, tour à balcon niveau 4, cour au poteau),
ville autour de la place, restaurant, port et jetées, badges. → art/out/shells_town/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, st_plan as P

Z = {'base': (200, 196, 184), 'cour': (224, 208, 168), 'glacis': (150, 190, 100), 'ville': (138, 184, 88), 'pre': (122, 176, 76), 'place': (200, 188, 164),
     'plage': (236, 220, 172), 'anse': (74, 154, 176)}


def extra(d, X):
    x, y = P.TOUR; d.ellipse((X(x - 1.5), X(y - 1.5), X(x + 1.5), X(y + 1.5)), fill=(64, 80, 190), outline=(30, 30, 30))
    cx, cy, hw, hh = P.BASE; d.rectangle((X(cx - hw), X(cy - hh), X(cx + hw), X(cy + hh)), outline=(64, 80, 190), width=6)


lab = [('1', *P.TOUR, 'Tour de la base avec balcon, niveau 4 [C]'), ('2', P.BASE[0] - 5, P.BASE[1] - 2, 'Base de la Marine et son mur [C]'), ('3', *P.POTEAU, 'Cour au poteau [C]'),
       ('4', *P.PLACE, 'Ville de Shells Town [C], place [I]'), ('5', P.PLACE[0] + 3.2, P.PLACE[1] - .6, 'Restaurant [C?]'), ('6', *P.PORT, 'Port et jetées [C?]')]
RI.plan_image(P, 'shells_town', 'Shells Town', Z, lab, extra)
