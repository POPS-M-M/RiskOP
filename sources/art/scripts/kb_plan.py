"""Karai Bari — plan de masse et plan de production (île 29 de la production, 26e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/karai_bari.json. Source (consultée le 06/12/2026) : DaddyJim, « Buggy's Delivery » (aucune page
décrivant le décor de l'île n'a été trouvée ; Beebom « Cross Guild » ne parle pas de l'île).
  [C] île du Nouveau Monde où l'entreprise de mercenaires d'un équipage pirate a installé son quartier général pendant l'ellipse ;
      une flotte de la Marine a encerclé ce quartier général.
  [C?] (de mémoire) l'équipage en question est une troupe de cirque : thème du chapiteau.
  [I] tout le décor : grand chapiteau-QG rayé (sans visage ni emblème), tentes de cirque, casernes de mercenaires, arène
      d'entraînement, panneaux d'affichage vierges, port, collines rouges et sèches ; flotte de la Marine (navires génériques) au niveau 4.
Exclus : personnages et toute statue de personnage, Jolly Roger, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Karai Bari'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

QG = (-1.0, 2.5, 4.2)                 # [C : quartier général] chapiteau [C? thème ; I]
ARENE = (13.0, 0.0, 4.0)              # [I] arène d'entraînement des mercenaires
COLLINES = [(-15.0, -13.0, 7.0, 7.0), (-20.0, 4.0, 5.0, 5.0), (9.0, -19.0, 5.0, 5.0)]   # [I] collines rouges
PORT_A = D(120)                       # [I] port au sud-ouest


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.3 + .35 * math.sin(x * .25 + .7) * math.cos(y * .2) + .2 * math.sin(x * .7 - y * .4)
    for cx, cy, cr, ch in COLLINES:
        d = math.hypot(x - cx, y - cy) / (cr * (1 + .15 * math.sin(math.atan2(y - cy, x - cx) * 3 + cx)))
        if d < 1.3: h += ch * (1 - ss(0, 1.2, d)) ** 1.4
    if math.hypot(x - ARENE[0], y - ARENE[1]) < ARENE[2] + .5: h = 1.2
    port = angd(th, PORT_A) < .3
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.4
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .3 and q > .84: return 'port'
    if math.hypot(x - QG[0], y - QG[1]) < QG[2] + .6: return 'qg'
    if math.hypot(x - ARENE[0], y - ARENE[1]) < ARENE[2]: return 'arene'
    for cx, cy, cr, ch in COLLINES:
        if math.hypot(x - cx, y - cy) < cr * .9: return 'colline'
    if q > .9: return 'rivage'
    return 'ville'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'port'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - QG[0], y - QG[1]) < QG[2] + 2.2: return True                    # parvis du chapiteau
    if abs(y - QG[1]) < .7 and x > QG[0]: return True                                    # allée vers l'arène
    return False


def batiments(seed=2929):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-31, 31), rnd.uniform(-31, 31); z_ = zone(x, y)
        if z_ not in ('ville', 'port'): continue
        r_ = rnd.random(); t = 'tente' if r_ < .3 else ('caserne' if r_ < .55 else 'maison')
        if z_ == 'port': t = 'entrepot'
        s = {'tente': .6, 'caserne': .85, 'maison': .6, 'entrepot': .9}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .35 for px, py, ps in pris): continue
        d = math.hypot(x - QG[0], y - QG[1])
        if d > 16 and rnd.random() < .5: continue
        pris.append((x, y, s))
        lv = 1 if (d < 11 or z_ == 'port') else (2 if d < 16 else 3)
        ang = round(math.atan2(QG[1] - y, QG[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .45), niveau=lv, zone=z_))
    return out


def arbres(seed=2992):
    """[I] arbustes secs et cactus-candélabres sur les collines, palmiers en ville"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(7000):
        x, y = rnd.uniform(-31, 31), rnd.uniform(-31, 31); z_ = zone(x, y)
        if z_ not in ('ville', 'colline', 'rivage'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3 or math.hypot(x - QG[0], y - QG[1]) < QG[2] + 1.5: continue
        p = {'ville': .02, 'colline': .06, 'rivage': .02}[z_]
        if rnd.random() < p: out.append((x, y, .7 + .5 * rnd.random(), 'palmier' if z_ != 'colline' else 'sec', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'qg', zone(*QG[:2]), 'arene', zone(*ARENE[:2]))
