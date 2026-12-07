"""Onigashima — plan de masse (vue de dessus) depuis og_plan.py : crâne géant et château, épée plantée, allée de torii, ville wa,
quais, port du niveau 4, badges. → art/out/onigashima/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, og_plan as P

Z = {'crane': (110, 104, 96), 'epee': (110, 90, 74), 'roche': (70, 66, 62), 'port': (154, 148, 138), 'port4': (154, 148, 138), 'ville': (130, 140, 96)}


def extra(d, X):
    cx, cy, cr = P.CRANE; d.ellipse((X(cx - cr), X(cy - cr), X(cx + cr), X(cy + cr)), fill=(230, 220, 196), outline=(60, 50, 40), width=4)
    for s in (-1, 1): d.ellipse((X(cx + s * cr * .38 - 1.4), X(cy + cr * .5 - 1), X(cx + s * cr * .38 + 1.4), X(cy + cr * .5 + 1)), fill=(30, 26, 24))
    ex, ey = P.EPEE; d.line((X(ex), X(ey + 1.5), X(ex + 1.6), X(ey - 1.5)), fill=(200, 210, 220), width=10)


cx, cy, cr = P.CRANE
lab = [('1', cx, cy - cr * .4, 'Crâne géant [C], cornes [C?]'), ('2', cx, cy - 2, 'Château au sommet du crâne [C?]'), ('3', P.EPEE[0] + 2, P.EPEE[1], 'Épée immense plantée [C]'),
       ('4', cx - cr - 5, cy - 1.6, 'Allée de torii [C? ; I]'), ('5', 9, 10, 'Ville wa luxueuse [C : île luxueuse ; I]'), ('6', *P.at_coast(P.PORT_A, .8), 'Quais [I]'),
       ('7', *P.at_coast(P.PORT4_A, .8), 'Port du niveau 4 [I]')]
RI.plan_image(P, 'onigashima', 'Onigashima', Z, lab, extra)
