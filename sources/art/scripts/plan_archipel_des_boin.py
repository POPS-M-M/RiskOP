"""Archipel des Boin — plan de masse (vue de dessus) depuis bo_plan.py : cinq îles en forme de fleur, fleur géante du cœur
(niveau 4), forêt de la Gourmandise et sa rivière, cabane de l'habitant, abris, badges.
→ art/out/archipel_des_boin/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, bo_plan as P

Z = {'prairie': (130, 196, 90), 'foret': (62, 138, 48), 'riviere': (232, 200, 120), 'berge': (232, 216, 160), 'coeur': (240, 160, 192), 'canal': (90, 154, 138)}


def extra(d, X):
    x, y = P.COEUR; d.ellipse((X(x - 2.5), X(y - 2.5), X(x + 2.5), X(y + 2.5)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', *P.COEUR, 'Fleur géante du cœur, niveau 4 [I]'), ('2', P.FLEURS[1][0], P.FLEURS[1][1], 'Îles en forme de fleur [C]'),
       ('3', P.FORET[0] - 3, P.FORET[1] - 3, 'Forêt de la Gourmandise [C]'), ('4', *P.RIVIERE[3], 'Rivière de ramen [C]'),
       ('5', *P.CABANE, "Cabane de l'unique habitant [C / I]"), ('6', 9, -6, 'Plantes géantes [C], formes [I]')]
RI.plan_image(P, 'archipel_des_boin', 'Archipel des Boin', Z, lab, extra)
