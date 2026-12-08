"""Cap des Jumeaux — plan de masse (vue de dessus) depuis cj_plan.py : Red Line et descente de Reverse Mountain, canal entre
les deux caps, phare (niveau 4) et jardin, hameau de marins du mouillage, badges. → art/out/cap_des_jumeaux/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, cj_plan as P

Z = {'redline': (168, 64, 44), 'falaise': (128, 44, 32), 'cascade': (170, 220, 240), 'canal': (90, 170, 210), 'roche': (196, 120, 90),
     'jardin': (130, 200, 100), 'cap_ouest': (170, 196, 110), 'cap_est': (180, 200, 120)}


def extra(d, X):
    x, y = P.PHARE; d.ellipse((X(x - 1.4), X(y - 1.4), X(x + 1.4), X(y + 1.4)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', 5, -27, 'Red Line, falaise rouge [C]'), ('2', P.canal_x(-24), -24, 'Descente de Reverse Mountain [C]'),
       ('3', P.canal_x(6), 6, 'Canal entre les deux caps [C?]'), ('4', *P.PHARE, 'Phare, niveau 4 [C]'), ('5', *P.JARDIN, 'Jardin au parasol [C?]'),
       ('6', *P.MOUILLAGE, 'Hameau de marins du mouillage [I]')]
RI.plan_image(P, 'cap_des_jumeaux', 'Cap des Jumeaux', Z, lab, extra)
