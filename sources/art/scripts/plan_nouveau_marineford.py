"""Nouveau Marineford — plan de masse (vue de dessus) depuis nm_plan.py : forteresse circulaire à trois étages, arches, tour-pagode,
entrée et quai nord, avenue, casernes, champ de manœuvre, port militaire, chantier naval (niveau 4), badges.
→ art/out/nouveau_marineford/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, nm_plan as P

Z = {'port': (200, 196, 186), 'quai_nord': (200, 196, 186), 'roche': (150, 146, 140), 'fort': (236, 236, 232), 'glacis': (190, 196, 170),
     'manoeuvre': (214, 196, 150), 'chantier': (170, 150, 120), 'ville': (206, 206, 196), 'lande': (140, 170, 110)}


def pt(x, y, z_):
    if z_ in ('ville', 'lande') and P.route_d(x, y) < 1.0: return (236, 230, 214)
    return None


def extra(d, X):
    fx, fy = P.FORT
    for r, h in P.TIERS: d.ellipse((X(fx - r), X(fy - r), X(fx + r), X(fy + r)), outline=(60, 80, 140), width=5)
    for s in (-1, 1): d.line((X(fx + s * 7.5), X(fy - 3), X(fx + s * 7.5), X(fy + 3)), fill=(40, 40, 60), width=12)
    d.rectangle((X(fx - 2), X(fy - 2), X(fx + 2), X(fy + 2)), fill=(64, 80, 190))
    x, y = P.CHANTIER; d.rectangle((X(x - 3), X(y - 2), X(x + 3), X(y + 2)), outline=(64, 80, 190), width=6)


lab = [('1', P.FORT[0], P.FORT[1] + 5.5, 'Forteresse circulaire à trois étages, canons [C]'), ('2', P.FORT[0] + 9.5, P.FORT[1], 'Arches géantes et petits bâtiments au sommet [C]'),
       ('3', P.FORT[0] - 3.4, P.FORT[1], 'Tour-pagode du QG [C]'), ('4', *P.at_coast(P.ENTREE_A, .86), 'Entrée près de la côte [C ; côté I]'),
       ('5', 0, 10, 'Avenue et casernes [I]'), ('6', P.MANOEUVRE[0], P.MANOEUVRE[1], 'Champ de manœuvre [I]'), ('7', *P.at_coast(P.PORT_A, .8), 'Port militaire [I]'),
       ('8', P.CHANTIER[0], P.CHANTIER[1] - 3, 'Chantier naval, niveau 4 [I]')]
RI.plan_image(P, 'nouveau_marineford', 'Nouveau Marineford', Z, lab, extra, pt)
