"""Amazon Lily — plan de masse (vue de dessus) depuis al_plan_amazon.py : anneau de falaises, village Kuja, château suspendu,
arène, brèche et portique, port, jungle, pagode de guet (niveau 4), badges. → art/out/amazon_lily/presentation/plan_de_masse.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import rk_ile as RI, al_plan_amazon as P

Z = {'port': (216, 200, 160), 'village': (216, 200, 160), 'arene': (200, 168, 120), 'falaise': (150, 134, 104), 'breche': (210, 196, 160), 'plage': (239, 224, 176), 'jungle': (46, 122, 52)}


def extra(d, X):
    vx, vy = P.VILLAGE; cx, cy = vx + math.cos(P.CHATEAU_A) * (P.RI_ - .6), vy + math.sin(P.CHATEAU_A) * (P.RI_ - .6)
    d.rectangle((X(cx - 4), X(cy - 1), X(cx + 4), X(cy + 1)), fill=(184, 50, 42), outline=(224, 176, 48), width=4)
    ax, ay, ar = P.ARENE; d.ellipse((X(ax - ar), X(ay - ar), X(ax + ar), X(ay + ar)), outline=(184, 50, 42), width=10)
    gx, gy = P.at_coast(P.GUET_A, .88); d.ellipse((X(gx - 1.2), X(gy - 1.2), X(gx + 1.2), X(gy + 1.2)), fill=(64, 80, 190))


vx, vy = P.VILLAGE; cx, cy = vx + math.cos(P.CHATEAU_A) * (P.RI_ - .6), vy + math.sin(P.CHATEAU_A) * (P.RI_ - .6)
lab = [('1', cx, cy - 2.4, 'Château suspendu à la falaise [C]'), ('2', vx - 2, vy + 2, 'Village Kuja, style chinois ancien [C ; disposition I]'), ('3', *P.ARENE[:2], 'Arène [C?]'),
       ('4', vx + 12.5, vy - 3, 'Anneau de falaises [C?]'), ('5', vx - P.RE_ - 2, vy - 1.8, 'Brèche et portique, port [I]'), ('6', 14, 4, 'Jungle [C?]'), ('7', *P.at_coast(P.GUET_A, .78), 'Pagode de guet, niveau 4 [I]')]
RI.plan_image(P, 'amazon_lily', 'Amazon Lily', Z, lab, extra)
