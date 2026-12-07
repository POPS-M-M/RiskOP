"""Punk Hazard — plan de masse (vue de dessus) depuis ph_plan.py : moitié glacée (laboratoire, base clôturée, montagnes de glace,
port des navires capturés), lac central et faille, moitié brûlante (volcan, base fondue, mer de feu), badges.
→ art/out/punk_hazard/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, ph_plan as P

Z = {'lac': (42, 74, 90), 'port': (220, 232, 240), 'labo': (200, 204, 208), 'volcan': (80, 50, 40), 'base_fondue': (110, 70, 50), 'feu': (100, 64, 46),
     'rivage_feu': (120, 70, 46), 'montagne_glace': (200, 226, 240), 'glace': (238, 244, 250), 'rivage_glace': (226, 236, 244)}


def extra(d, X):
    lx, ly = P.LABO; d.ellipse((X(lx - 3), X(ly - 3), X(lx + 3), X(ly + 3)), fill=(240, 240, 236), outline=(90, 90, 96), width=4)
    d.ellipse((X(lx - 9), X(ly - 9), X(lx + 9), X(ly + 9)), outline=(40, 40, 44), width=3)
    vx, vy = P.VOLCAN[:2]; d.ellipse((X(vx - 2.4), X(vy - 2.4), X(vx + 2.4), X(vy + 2.4)), fill=(255, 106, 26))


lx, ly = P.LABO
lab = [('1', lx, ly, 'Laboratoire [C : laboratoires côté glace]'), ('2', lx - 9, ly + 2, 'Clôture, panneau à rayures [C]'), ('3', P.LAC[0], P.LAC[1], 'Lac central [C], faille [I]'),
       ('4', *P.VOLCAN[:2], 'Volcan [C]'), ('5', *P.BASE_FONDUE[:2], 'Bâtiments fondus [C]'), ('6', 26, 4, 'Mer de feu [C]'),
       ('7', *P.GLACE[0][:2], 'Montagnes de glace [C]'), ('8', *P.at_coast(P.PORT_A, .8), 'Port, navires capturés, niveau 4 [C ; niveau I]')]
RI.plan_image(P, 'punk_hazard', 'Punk Hazard', Z, lab, extra)
