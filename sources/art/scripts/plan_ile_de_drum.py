"""Île de Drum — plan de masse (vue de dessus) depuis dm_plan.py : Drum Rock et château (niveau 4), Drum Rockies, téléphérique,
villages Bighorn, Cocoa Weed, Gyasta, Robelle, lac, rivière, forêts, port, badges. → art/out/ile_de_drum/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, dm_plan as P

Z = {'port': (206, 210, 218), 'sommet': (250, 252, 255), 'roc': (150, 152, 166), 'eau': (110, 170, 200), 'ville': (214, 218, 226),
     'rivage': (232, 236, 242), 'neige': (238, 242, 248)}


def extra(d, X):
    cx, cy = P.DRUM_ROCK[:2]; gx, gy = P.GARE_BAS
    d.line((X(cx), X(cy), X(gx), X(gy)), fill=(60, 60, 70), width=3)
    d.ellipse((X(cx - 2.6), X(cy - 2.2), X(cx + 2.6), X(cy + 2.2)), fill=(64, 80, 190), outline=(30, 30, 30))


V = P.VILLES
lab = [('1', *P.DRUM_ROCK[:2], 'Drum Rock et château, niveau 4 [C]'), ('2', *P.ROCKIES[0][:2], 'Drum Rockies [C]'), ('3', *P.GARE_BAS, 'Téléphérique, gare basse [C]'),
       ('4', *V['bighorn'][:2], 'Bighorn [C], port [I]'), ('5', *V['cocoa_weed'][:2], 'Cocoa Weed [C]'), ('6', *V['gyasta'][:2], 'Gyasta [C]'),
       ('7', *V['robelle'][:2], 'Robelle [C]'), ('8', *P.LAC[:2], 'Lac [C?]'), ('9', *P.RIVIERE[2], 'Rivière [C]')]
RI.plan_image(P, 'ile_de_drum', 'Île de Drum', Z, lab, extra)
