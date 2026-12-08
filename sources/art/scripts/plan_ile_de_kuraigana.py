"""Île de Kuraigana — plan de masse (vue de dessus) depuis kg_plan.py : butte et château (niveau 4), ruines de Shikkearu, collines
à volute, potager, forêt sombre, débarcadère, badges. → art/out/ile_de_kuraigana/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, kg_plan as P

Z = {'port': (138, 132, 120), 'chateau': (106, 106, 88), 'butte': (96, 96, 80), 'volute': (74, 90, 62), 'potager': (106, 80, 56),
     'ruines': (122, 116, 104), 'rivage': (138, 132, 120), 'foret': (78, 90, 64)}


def extra(d, X):
    bx, by = P.BUTTE[:2]; d.rectangle((X(bx - 3), X(by - 2.8), X(bx + 3), X(by + 2.8)), fill=(64, 80, 190), outline=(30, 30, 30))
    for c in P.VOLUTES: d.arc((X(c[0] - 1.6), X(c[1] - 1.6), X(c[0] + 1.6), X(c[1] + 1.6)), 0, 300, fill=(30, 40, 26), width=4)


lab = [('1', *P.BUTTE[:2], 'Château, niveau 4 [C]'), ('2', *P.RUINES[:2], 'Ruines du royaume de Shikkearu [C]'), ('3', *P.VOLUTES[0][:2], 'Collines à volute [C]'),
       ('4', *P.POTAGER[:2], 'Terre remise en culture [C], potager [I]'), ('5', -18, -4, 'Forêt sombre [C]'), ('6', *P.at_coast(P.PORT_A, .8), 'Débarcadère [I]')]
RI.plan_image(P, 'ile_de_kuraigana', 'Île de Kuraigana', Z, lab, extra)
