"""Enies Lobby — plan de masse (vue de dessus) depuis el_plan.py : île au-dessus du vide, anneau d'océan et cascade, pont de terre,
gare et porte principale, porte de l'île, ville d'argile, palais de justice de marbre, tribunal, pont-levis, tour de la Justice,
Portes de la Justice (niveau 4), badges. → art/out/enies_lobby/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, el_plan as P

Z = {'ville': (196, 150, 110), 'justice': (240, 240, 234), 'tribunal': (226, 232, 220), 'tour': (150, 146, 140), 'pont': (176, 160, 130),
     'ocean': (120, 190, 220), 'vide': (16, 20, 30)}


def pt(x, y, z_):
    if z_ == 'ville' and P.rue_d(x, y) < 1.0: return (230, 214, 186)
    return None


def extra(d, X):
    x, y = P.JUSTICE; d.rectangle((X(x - 3.2), X(y - 2), X(x + 3.2), X(y + 2)), fill=(240, 240, 234), outline=(60, 150, 110), width=4)
    x, y = P.TRIBUNAL; d.rectangle((X(x - 2.4), X(y - 1.8), X(x + 2.4), X(y + 1.8)), fill=(250, 250, 244), outline=(60, 150, 110), width=4)
    d.line((X(P.TRIBUNAL[0] + 2.4), X(P.TRIBUNAL[1] - 2), X(P.TOUR[0] - 2), X(P.TOUR[1])), fill=(120, 90, 60), width=10)
    x, y = P.TOUR; d.ellipse((X(x - 1.6), X(y - 1.6), X(x + 1.6), X(y + 1.6)), fill=(250, 250, 244), outline=(40, 40, 40), width=3)
    x, y = P.PORTES_J; d.rectangle((X(x - 3), X(y - .8), X(x + 3), X(y + .8)), fill=(64, 80, 190))
    for x, y, w in (P.PORTE + (3.4,), P.PORTE_ILE + (2.6,)): d.rectangle((X(x - w), X(y - .5), X(x + w), X(y + .5)), fill=(90, 70, 50))
    x, y = P.GARE; d.rectangle((X(x - 3), X(y - 1.2), X(x + 3), X(y + 1.2)), fill=(170, 120, 90), outline=(60, 40, 20), width=3)


lab = [('1', 0, -24.5, 'Cascade vers le vide noir sous l\'île [C]'), ('2', P.GARE[0] + 4.5, P.GARE[1], 'Gare du train des mers [C]'), ('3', P.PORTE[0] + 4.6, P.PORTE[1], 'Porte principale, pont de terre [C]'),
       ('4', P.PORTE_ILE[0] + 3.8, P.PORTE_ILE[1], 'Porte de l\'île principale [C]'), ('5', -9, 4, 'Ville d\'argile [C]'), ('6', P.JUSTICE[0], P.JUSTICE[1] - 3, 'Bâtiments de justice en marbre [C]'),
       ('7', P.TRIBUNAL[0], P.TRIBUNAL[1] + 3, 'Tribunal (sud-est) [C]'), ('8', P.TOUR[0], P.TOUR[1] + 3, 'Pont-levis et tour de la Justice [C]'),
       ('9', P.PORTES_J[0] - 4, P.PORTES_J[1] + 2, 'Portes de la Justice, niveau 4 [C ; position I]')]
RI.plan_image(P, 'enies_lobby', 'Enies Lobby', Z, lab, extra, pt)
