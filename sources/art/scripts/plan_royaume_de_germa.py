"""Royaume de Germa — plan de masse (vue de dessus) depuis gm_plan.py : plateformes sur coquilles (ville de brique, laboratoires,
casernes, mâts abaissés), château central (niveau 4), passerelles, badges. → art/out/royaume_de_germa/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, gm_plan as P

Z = {'interstice': (58, 74, 82), 'chateau': (184, 166, 140), 'labo': (154, 164, 172), 'ville': (168, 148, 128), 'caserne': (150, 120, 100), 'mats': (190, 170, 140)}


def extra(d, X):
    for a, b in P.passerelles(): d.line((X(a[0]), X(a[1]), X(b[0]), X(b[1])), fill=(90, 80, 70), width=6)
    cx, cy = P.CHATEAU[:2]; d.ellipse((X(cx - 3), X(cy - 3), X(cx + 3), X(cy + 3)), fill=(64, 80, 190), outline=(30, 30, 30))


km = [k for k in range(len(P.CELLS)) if P.role(k) == 'mats'][0]; kl = [k for k in range(len(P.CELLS)) if P.role(k) == 'labo'][0]
kc = [k for k in range(len(P.CELLS)) if P.role(k) == 'caserne'][0]; kv = [k for k in range(len(P.CELLS)) if P.role(k) == 'ville'][0]
lab = [('1', *P.CHATEAU[:2], 'Château royal sur plateformes, niveau 4 [C]'), ('2', *P.CELLS[kv], 'Plateforme de ville en brique [C]'),
       ('3', *P.CELLS[kl], 'Laboratoires de métal [C]'), ('4', *P.CELLS[kc], 'Casernes [I]'), ('5', *P.CELLS[km], 'Mâts et voiles abaissés [C]'),
       ('6', -3.5, 14.5, 'Passerelles entre navires [I]')]
RI.plan_image(P, 'royaume_de_germa', 'Royaume de Germa', Z, lab, extra)
