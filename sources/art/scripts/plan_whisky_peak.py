"""Whisky Peak — plan de masse (vue de dessus) depuis wp_plan.py : montagnes-cactus à tombes (niveau 4), ville pueblo et taverne,
rivière d'entrée et quais, désert, badges. → art/out/whisky_peak/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, wp_plan as P

Z = {'ville': (226, 204, 150), 'desert': (212, 176, 122), 'pied': (176, 170, 120), 'falaise': (180, 130, 78), 'riviere': (74, 154, 176)}


def extra(d, X):
    for cx, cy, cr, ch in P.CACTUS: d.ellipse((X(cx - cr), X(cy - cr), X(cx + cr), X(cy + cr)), fill=(64, 80, 190), outline=(30, 30, 30))
    x, y = P.TAVERNE; d.rectangle((X(x - 2.8), X(y - 2.1), X(x + 2.8), X(y + 2.1)), fill=(64, 80, 190), outline=(30, 30, 30))


lab = [('1', P.CACTUS[1][0], P.CACTUS[1][1], 'Montagnes-cactus du cimetière de Sapoten [C]'), ('2', P.CACTUS[3][0], P.CACTUS[3][1], 'Tombes en épines [C], stèles sans croix'),
       ('3', *P.VILLE, 'Ville pueblo [C]'), ('4', *P.TAVERNE, 'Grande taverne, niveau 4 [C?]'), ('5', *P.RIV[1], "Rivière d'entrée et quais [C?]"),
       ('6', -18, 16, 'Désert à cactus [I]')]
RI.plan_image(P, 'whisky_peak', 'Whisky Peak', Z, lab, extra)
