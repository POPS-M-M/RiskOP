"""Zou — plan de masse (vue de dessus) depuis zu_plan.py : dos de Zunesha, muraille et Porte d'entrée près de la queue, Forêt de la
Baleine et arbre « la Baleine » près de la nuque, quartier des Gardiens, Kurau et ses aqueducs, Forêt de la croupe droite, Marais,
pattes, tête et trompe, badges. → art/out/zou/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, zu_plan as P

Z = {'muraille': (150, 140, 130), 'porte': (170, 150, 120), 'marais': (70, 80, 60), 'baleine': (90, 130, 70), 'gardiens': (200, 180, 130),
     'kurau': (196, 184, 160), 'foret_droite': (70, 120, 60), 'foret_baleine': (96, 150, 80), 'foret': (120, 165, 95)}


def pt(x, y, z_):
    if P.aqueduc_d(x, y) < .5 and z_ != 'muraille': return (90, 160, 210)
    return None


def extra(d, X):
    for x, y in P.PATTES: d.ellipse((X(x - P.R_PATTE), X(y - P.R_PATTE), X(x + P.R_PATTE), X(y + P.R_PATTE)), outline=(90, 90, 110), width=5)
    x, y, z = P.TETE; d.ellipse((X(x - 8), X(y - 4), X(x + 8), X(y + 7)), fill=(140, 140, 160), outline=(60, 60, 80), width=4)
    d.line((X(0), X(y + 6), X(0), X(y + 13)), fill=(140, 140, 160), width=40)
    for s in (-1, 1): d.polygon([(X(s * 7), X(y - 4)), (X(s * 17), X(y - 7)), (X(s * 18), X(y + 6)), (X(s * 8), X(y + 5))], fill=(150, 150, 170), outline=(60, 60, 80))
    d.line((X(0), X(-23), X(0), X(-28)), fill=(120, 120, 140), width=10)
    x, y = P.BALEINE; d.ellipse((X(x - 2), X(y - 2), X(x + 2), X(y + 2)), fill=(110, 80, 50), outline=(40, 30, 20), width=4)


lab = [('1', P.PORTE[0], P.PORTE[1] + 2.5, "Porte d'entrée, tours de guet et cloches, près de la queue [C]"), ('2', 12.5, -4, 'Muraille qui entoure le pays [C]'),
       ('3', P.BALEINE[0], P.BALEINE[1] - 3, 'Forêt de la Baleine, arbre « la Baleine » près de la nuque [C]'), ('4', P.GARDIENS[0] + 1.5, P.GARDIENS[1] + 1, 'Quartier des Gardiens à sa base [C]'),
       ('5', P.KURAU[0], P.KURAU[1], 'Kurau, maisons dans la roche, drains et aqueducs [C]'), ('6', P.FORET_D[0], P.FORET_D[1], 'Forêt de la croupe droite [C]'),
       ('7', P.MARAIS[0], P.MARAIS[1], 'Marais profond et sombre, arrière-train [C]'), ('8', P.TETE[0], P.TETE[1] + 2, 'Tête, oreilles déchirées, trompe dans la mer [C]'),
       ('9', P.PATTES[0][0] - 4, P.PATTES[0][1] + 4, 'Escalier autour de la patte avant droite [C? ; forme I]')]
RI.plan_image(P, 'zou', 'Zou', Z, lab, extra, pt)
