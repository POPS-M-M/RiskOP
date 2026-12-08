"""Archipel des Sabaody — plan de masse (vue de dessus) depuis sb_plan.py : groves numérotés et leurs quartiers, arbres Yarukiman,
ponts entre les racines, lagune, grande roue, maison des ventes, cales d'enduit, base de la Marine (niveau 4), badges.
→ art/out/sabaody/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, sb_plan as P

Z = {'lagune': (96, 170, 180), 'racines': (150, 120, 84), 'pont': (190, 150, 100), 'tronc': (110, 80, 50), 'encheres': (210, 180, 150),
     'sans_loi': (190, 170, 140), 'parc': (236, 200, 214), 'touristique': (236, 220, 170), 'port': (200, 196, 180), 'marine': (220, 226, 236),
     'hotels': (200, 226, 236)}


def extra(d, X):
    for g in P.GROVES:
        tx, ty = P.tronc(g); d.ellipse((X(tx - 5), X(ty - 5), X(tx + 5), X(ty + 5)), fill=(90, 160, 70, 60), outline=(40, 100, 40), width=3)
        d.ellipse((X(tx - 1.8), X(ty - 1.8), X(tx + 1.8), X(ty + 1.8)), fill=(110, 80, 50), outline=(50, 30, 20), width=3)
    n, gx, gy, *_ = P.grove(33); d.line((X(gx + 2.5 - 3.6), X(gy + 1), X(gx + 2.5 + 3.6), X(gy + 1)), fill=(200, 40, 120), width=8)   # grande roue
    d.ellipse((X(gx + 3.5), X(gy + 2.2), X(gx + 6.5), X(gy + 5.2)), outline=(200, 40, 120), width=4)                                     # Sabao Dome
    n, gx, gy, *_ = P.grove(1); d.rectangle((X(gx - 2.6), X(gy - .6), X(gx + 2.6), X(gy + 3.0)), fill=(170, 90, 60), outline=(60, 30, 20), width=3)   # maison des ventes
    n, gx, gy, *_ = P.grove(66); d.rectangle((X(gx - 2.4), X(gy - 2.4), X(gx + 2.4), X(gy + 2.4)), fill=(64, 80, 190), outline=(30, 30, 80), width=3)  # base Marine
    n, gx, gy, *_ = P.grove(55)
    for k in range(3): d.rectangle((X(gx + .6 + k * 1.4), X(gy - .8), X(gx + 1.4 + k * 1.4), X(gy + 4.4)), fill=(140, 110, 80), outline=(60, 40, 20))   # cales


lab = []
T = {1: 'Grove 1 : maison des ventes [C]', 13: 'Grove 13 : zone de non-droit, bar [C]', 24: 'Grove 24 : zone de non-droit (niveau 3) [C ; n° I]',
     33: 'Grove 33 : parc, grande roue, Sabao Dome [C]', 44: 'Grove 44 : zone touristique, boutiques [C]', 55: "Grove 55 : port, cales d'enduit [C]",
     66: 'Grove 66 : base de la Marine (niveau 4) [C]', 73: "Grove 73 : hôtels à bulles [C]"}
for i, g in enumerate(P.GROVES):
    lab.append((str(g[0]), g[1], g[2] + 2.5, T[g[0]]))
lab.append(('P', 7.5, -3.5, 'Ponts entre les racines [C ; tracé I]'))
RI.plan_image(P, 'sabaody', 'Archipel des Sabaody', Z, lab, extra)
