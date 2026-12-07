"""Karai Bari — plan de masse (vue de dessus) depuis kb_plan.py : chapiteau-QG, arène, ville de tentes et de casernes, collines
rouges, port, flotte de la Marine (niveau 4), badges. → art/out/karai_bari/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, kb_plan as P

Z = {'qg': (216, 196, 154), 'arene': (224, 200, 144), 'colline': (180, 96, 58), 'port': (216, 196, 154), 'rivage': (224, 204, 154), 'ville': (200, 164, 106)}


def extra(d, X):
    qx, qy, qr = P.QG; d.ellipse((X(qx - qr), X(qy - qr), X(qx + qr), X(qy + qr)), fill=(216, 58, 46), outline=(246, 240, 226), width=6)
    ax, ay, ar = P.ARENE; d.ellipse((X(ax - ar), X(ay - ar), X(ax + ar), X(ay + ar)), outline=(138, 96, 64), width=12)
    for k in range(6):
        a = k / 6 * 2 * math.pi + .3
        if abs(((a - P.PORT_A) + math.pi) % (2 * math.pi) - math.pi) < .4: continue
        x, y = P.at_coast(a, 1.22); d.rectangle((X(x - 1.4), X(y - 1.4), X(x + 1.4), X(y + 1.4)), fill=(64, 80, 190))


lab = [('1', *P.QG[:2], 'Chapiteau du quartier général [C : QG ; C? cirque ; I]'), ('2', *P.ARENE[:2], 'Arène des mercenaires [I]'), ('3', -9, 11, 'Ville de tentes et casernes [I]'),
       ('4', *P.COLLINES[0][:2], 'Collines rouges [I]'), ('5', *P.at_coast(P.PORT_A, .8), 'Port [I]'), ('6', *P.at_coast(.3, 1.08), 'Flotte de la Marine, niveau 4 [C ; I]')]
RI.plan_image(P, 'karai_bari', 'Karai Bari', Z, lab, extra, N=int(P.R + 10))
