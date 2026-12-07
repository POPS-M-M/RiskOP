"""Green Bit — plan de masse (vue de dessus) depuis gb_plan.py : jungle aux plantes géantes, pont de fer (niveau 4) sur la crique,
épave, petites portes ovales du royaume souterrain, badges. → art/out/green_bit/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, gb_plan as P

Z = {'jungle': (60, 120, 50), 'rive': (120, 130, 80), 'crique': (60, 122, 106)}


def extra(d, X):
    (ax, ay), (bx, by) = P.PONT_A, P.PONT_B; d.line((X(ax), X(ay), X(bx), X(by)), fill=(64, 80, 190), width=40)


lab = [('1', (P.PONT_A[0] + P.PONT_B[0]) / 2, (P.PONT_A[1] + P.PONT_B[1]) / 2, 'Pont de fer, niveau 4 [C?]'), ('2', *P.COLLINE[:2], 'Jungle aux plantes géantes [C]'),
       ('3', *P.EPAVE[:2], 'Bateau échoué dans la végétation [C], épave générique'), ('4', 6, 12, 'Portes ovales du royaume souterrain [C / I]'),
       ('5', 14, -17, 'Crique [I]')]
RI.plan_image(P, 'green_bit', 'Green Bit', Z, lab, extra)
