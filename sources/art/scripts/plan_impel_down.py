"""Impel Down — plan de masse (vue de dessus) depuis id_plan.py : tour émergée, porte des navires et canal, quais, garnison,
mur d'enceinte, tours de guet, cheminées d'aération, Portes de la Justice (niveau 4), badges.
→ art/out/impel_down/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, id_plan as P

Z = {'roche': (110, 114, 120), 'garnison': (150, 148, 138), 'parvis': (176, 172, 160), 'tour': (90, 94, 102), 'canal': (60, 100, 130), 'quai': (170, 166, 154)}


def extra(d, X):
    x, y = P.TOUR; r = P.TOUR_R0; d.ellipse((X(x - r), X(y - r), X(x + r), X(y + r)), fill=(90, 94, 102), outline=(30, 30, 36), width=4)
    for cx, cy in P.CHEMINEES: d.ellipse((X(cx - .7), X(cy - .7), X(cx + .7), X(cy + .7)), fill=(200, 80, 40))
    for gx, gy in P.tours_guet(): d.ellipse((X(gx - .8), X(gy - .8), X(gx + .8), X(gy + .8)), fill=(70, 74, 82))
    gx, gy = P.at_coast(P.PORTES, 1.22); d.rectangle((X(gx - 2), X(gy - 2), X(gx + 2), X(gy + 2)), fill=(64, 80, 190))


tx, ty = P.TOUR
lab = [('1', tx, ty, 'Tour de la prison [C ; forme C?]'), ('2', tx + 8.5, ty, 'Porte des navires, herse [C? ; forme I]'),
       ('3', tx + 16, ty, 'Canal, quais, navires de guerre [C ; I]'), ('4', -15, 9, 'Garnison des gardiens [I]'),
       ('5', *P.CHEMINEES[0], "Cheminées d'aération [I]"), ('6', *P.at_coast(math.radians(-100), .86), "Mur d'enceinte, tours de guet [I]"),
       ('7', *P.at_coast(P.PORTES, 1.12), 'Portes de la Justice, niveau 4 [C ; position I]')]
RI.plan_image(P, 'impel_down', 'Impel Down', Z, lab, extra, N=int(P.R + 10))
