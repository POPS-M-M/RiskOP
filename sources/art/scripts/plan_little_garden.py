"""Little Garden — plan de masse (vue de dessus) depuis lgd_plan.py : deux Sea Mountains, volcan horaire et autres volcans, clairière
du duel (niveau 4), camps des géants, crânes de rois des mers, maison de cire, jungle, crique, badges.
→ art/out/little_garden/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, lgd_plan as P

Z = {'mont': (122, 106, 90), 'cratere': (200, 80, 40), 'volcan': (96, 80, 66), 'duel': (154, 138, 90), 'camp': (154, 138, 90),
     'port': (224, 208, 160), 'rivage': (224, 208, 160), 'jungle': (58, 106, 42)}


def extra(d, X):
    for x, y, a in P.CRANES: d.ellipse((X(x - 1.2), X(y - 1.2), X(x + 1.2), X(y + 1.2)), fill=(236, 228, 208), outline=(90, 80, 60))
    cx, cy = P.CIRE; d.rectangle((X(cx - 1.3), X(cy - 1), X(cx + 1.3), X(cy + 1)), fill=(246, 244, 238), outline=(90, 90, 90))
    dx, dy, dr = P.DUEL; d.ellipse((X(dx - dr), X(dy - dr), X(dx + dr), X(dy + dr)), outline=(64, 80, 190), width=6)


lab = [('1', *P.MONTS[0][:2], 'Sea Mountain ouest [C]'), ('2', *P.MONTS[1][:2], 'Sea Mountain est [C]'), ('3', *P.VOLCAN[:2], 'Volcan horaire [C]'),
       ('4', *P.DUEL[:2], 'Clairière du duel, niveau 4 [C duel ; I cercle]'), ('5', *P.CAMPS[0], 'Camp d\'un géant [C]'), ('6', *P.CAMPS[1], 'Camp de l\'autre géant [C]'),
       ('7', *P.CIRE, 'Maison de cire [C]'), ('8', *P.CRANES[0][:2], 'Crânes de rois des mers [C]'), ('9', *P.VOLCANS[0][:2], 'Autres volcans [C]')]
RI.plan_image(P, 'little_garden', 'Little Garden', Z, lab, extra)
