"""Île de Drum — plan de masse et plan de production (île 36 de la production, 34e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/ile_de_drum.json. Sources (consultées le 06/12/2026) : Sportskeeda Wiki, « Drum Island in One Piece »
et « Drum Rockies in One Piece ».
  [C] froid glacial et neige abondante toute l'année ; montagnes en forme de tambour, les Drum Rockies, qui dominent le paysage.
  [C] Drum Rock est la plus haute (plateau sommital à plus de 5 000 m d'après Kureha) ; le château de Drum est à son sommet, au centre
      de l'île ; un téléphérique (Drum Ropeway) relie le château au reste du royaume.
  [C] villages : Bighorn, Cocoa Weed, Gyasta, Robelle ; on circule en traîneau ; une rivière traverse l'île.
  [C?] Gyasta au bord d'un lac (de mémoire).
  [I] emplacements, hauteurs (échelle du jeu, pas 5 000 m), formes et couleurs ; château décalé un peu à l'est du centre pour dégager
      le badge 3D ; forêts de sapins enneigés ; port à Bighorn.
Exclus : personnages, animaux identifiables, emblèmes (aucun insigne royal), inscriptions, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Île de Drum'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

DRUM_ROCK = (7.0, 1.0, 5.2, 19.0)     # [C] la plus haute, château au sommet ; (x, y, rayon, hauteur) [I]
ROCKIES = [(-12.0, -13.0, 3.6, 12.0), (-17.0, 3.0, 3.0, 9.0), (18.0, -13.0, 3.3, 11.0), (17.0, 13.5, 2.8, 8.0), (-3.0, -21.0, 2.7, 9.5)]   # [C] Drum Rockies ; [I]
VILLES = {'bighorn': (-19.0, 13.0, 4.8), 'cocoa_weed': (7.0, 21.0, 4.5), 'gyasta': (20.0, 1.0, 4.2), 'robelle': (-22.0, -6.0, 4.0)}   # [C] noms ; [I] places
LAC = (24.0, -4.5, 3.3)               # [C?] lac de Gyasta
PORT_A = D(148)                       # [I] port de Bighorn
GARE_BAS = (-5.0, 6.5)                # [C] téléphérique ; gare basse [I]
RIVIERE = [(10.0, -6.0), (8.0, -11.0), (5.0, -16.0), (6.0, -22.0), (7.5, -29.5)]   # [C] rivière ; tracé [I]


def _drum(x, y, c):
    cx, cy, cr, ch = c; d = math.hypot(x - cx, y - cy)
    a = math.atan2(y - cy, x - cx); rr = cr * (1 + .05 * math.sin(a * 5 + cx))
    if d > rr + 1.6: return 0
    return ch * (1 - ss(rr - .25, rr + .15, d)) + .9 * (1 - ss(rr, rr + 1.6, d))           # flancs presque verticaux, pied en éboulis


def _driv(x, y):
    best = 99
    for (ax, ay), (bx, by) in zip(RIVIERE, RIVIERE[1:]):
        vx, vy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
        best = min(best, math.hypot(x - ax - vx * t, y - ay - vy * t))
    return best


def relief(x, y): return max([_drum(x, y, c) for c in [DRUM_ROCK] + ROCKIES])


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.4 + .5 * math.sin(x * .25 + .4) * math.cos(y * .22) + .25 * math.sin(x * .6 - y * .45)
    h = max(h, relief(x, y) + (.2 * math.sin(x * 2) * math.cos(y * 2) if relief(x, y) > 3 else 0))
    lx, ly, lr = LAC; dl = math.hypot(x - lx, y - ly)
    if dl < lr: h = min(h, -.5 * ss(0, .8, lr - dl) + h * (1 - ss(0, .8, lr - dl)))
    dr = _driv(x, y)
    if dr < .9 and relief(x, y) < 1: h = min(h, -.4 * ss(0, .5, .9 - dr) + h * (1 - ss(0, .5, .9 - dr)))
    port = angd(th, PORT_A) < .25
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def ville(x, y):
    for n, (vx, vy, vr) in VILLES.items():
        if math.hypot(x - vx, y - vy) < vr: return n
    return None


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .25 and q > .84: return 'port'
    rel = relief(x, y)
    for c in [DRUM_ROCK] + ROCKIES:
        if _drum(x, y, c) >= c[3] - .3: return 'sommet'
    if rel > 1.2: return 'roc'
    lx, ly, lr = LAC
    if math.hypot(x - lx, y - ly) < lr or _driv(x, y) < .8: return 'eau'
    if ville(x, y): return 'ville'
    if q > .9: return 'rivage'
    return 'neige'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'port', 'neige'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if _driv(x, y) < 1.3 or math.hypot(x - GARE_BAS[0], y - GARE_BAS[1]) < 1.8: return True
    return False


def batiments(seed=3636):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(16000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ == 'neige' and rnd.random() < .995: continue
        t = {'ville': 'maison', 'port': 'maison', 'neige': 'ferme'}.get(z_)
        if t is None: continue
        if z_ == 'ville' and rnd.random() < .12: t = 'longue'
        s = {'maison': .58, 'longue': .8, 'ferme': .7}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        v = ville(x, y) or ('bighorn' if z_ == 'port' else None)
        if v:
            vx, vy, vr = VILLES[v]; lv = 1 if (v == 'bighorn' and math.hypot(x - vx, y - vy) < 3) else 2; ang = math.atan2(vy - y, vx - x)
        else:
            lv = 3; ang = rnd.uniform(0, 6.28)
        ang = round(ang / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1, niveau=lv, zone=z_, ville=v))
    return out


def arbres(seed=3606):
    """[I] forêts de sapins enneigés au pied des Drum Rockies et dans la plaine"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(12000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('neige', 'ville', 'roc'): continue
        if z_ == 'roc' and relief(x, y) > 2.2: continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if _driv(x, y) < 1.0 or math.hypot(x - GARE_BAS[0], y - GARE_BAS[1]) < 2: continue
        f = .5 + .5 * math.sin(x * .3 + 1.1) * math.cos(y * .27 - .4)                     # massifs forestiers [I]
        p = {'neige': .095 * f + .008, 'ville': .01, 'roc': .06}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .6 * rnd.random(), 'sapin', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)), dict(Counter(b['ville'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'rock', zone(*DRUM_ROCK[:2]), round(height(*DRUM_ROCK[:2]), 1), 'lac', zone(*LAC[:2]),
          'gare', zone(*GARE_BAS), [zone(*c[:2]) for c in ROCKIES], {n: zone(*v[:2]) for n, v in VILLES.items()})
