"""Île de Sphinx — plan de masse et plan de production (île 35 de la production, 33e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/ile_de_sphinx.json. Sources (consultées le 06/12/2026) : DaddyJim, « Épisode 890 » ;
ComicBook.com, « One Piece anime : Whitebeard's treasure is his home island ».
  [C] île natale de Barbe Blanche dans le Nouveau Monde, longtemps très pauvre et pillée par les pirates ; il y a envoyé tout son
      trésor et l'île est aujourd'hui prospère (ComicBook.com).
  [C] « un petit village paisible, caché derrière une cascade », où Marco exerce la médecine (DaddyJim, ép. 890).
  [C] des constructions en ruine visibles depuis le rivage ; un quartier désert (ajout de l'anime) (DaddyJim, ép. 890).
  [I] tout le reste : plateau rocheux au nord d'où tombe la cascade, village en cirque au pied de la falaise derrière la cascade,
      rivière vers la mer, champs et vergers au sud (prospérité), quartier en ruine à l'est, port au sud-ouest, phare au niveau 4.
Exclus : personnages, animaux identifiables (aucun sphinx), emblèmes, inscriptions, tombes de personnages, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Île de Sphinx'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

PLATEAU_Y = -4.0                      # [I] bord sud de la falaise (ondulé)
PLATEAU_H = 8.5
CASCADE = (6.0, -4.6)                 # [C cascade ; I place] sommet de la chute, sur le bord de la falaise
BASSIN = (6.0, -1.8, 2.0)             # [I] vasque au pied de la chute
VILLAGE = (5.0, 3.5, 7.5)             # [C] village caché derrière la cascade ; place [I]
RUINES = (19.0, 7.0, 6.0)             # [C] constructions en ruine / quartier désert ; place [I]
PORT_A = D(125)                       # [I] port au sud-ouest
PHARE_A = D(-150)                     # [I] phare (niveau 4) sur le cap nord-ouest
RIVIERE = [(6.0, -1.8), (8.5, 2.0), (11.0, 6.5), (12.5, 11.0), (14.0, 16.0), (15.5, 22.0), (16.5, 28.0)]   # [I]


def _bord(x): return PLATEAU_Y + 1.2 * math.sin(x * .25 + .7) + .6 * math.sin(x * .6)


def _driv(x, y):
    best = 99
    for (ax, ay), (bx, by) in zip(RIVIERE, RIVIERE[1:]):
        vx, vy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
        best = min(best, math.hypot(x - ax - vx * t, y - ay - vy * t))
    return best


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.2 + .35 * math.sin(x * .3 + .2) * math.cos(y * .25) + .2 * math.sin(x * .7 - y * .5)
    e = _bord(x) - y                                                   # > 0 : sur le plateau
    p = ss(-.3, .9, e)
    hp = PLATEAU_H + .6 * math.sin(x * .35) * math.cos(y * .3) + .8 * ss(2, 12, e)
    h = h * (1 - p) + hp * p
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 3.2: h = PLATEAU_H + .8 * ss(2, 12, _bord(BADGE3D[0]) - BADGE3D[1])
    if y > _bord(x) - .4:
        dr = _driv(x, y); bx, by, br = BASSIN; db = math.hypot(x - bx, y - by)
        if db < br: h = min(h, -.5 * ss(0, .6, br - db) + h * (1 - ss(0, .6, br - db)))
        elif dr < .9: h = min(h, -.4 * ss(0, .5, .9 - dr) + h * (1 - ss(0, .5, .9 - dr)))
    port = angd(th, PORT_A) < .25
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .25 and q > .84: return 'port'
    e = _bord(x) - y
    if -.3 < e < 1.0: return 'falaise'
    if e >= 1.0: return 'plateau'
    bx, by, br = BASSIN
    if math.hypot(x - bx, y - by) < br or _driv(x, y) < .8: return 'eau'
    if math.hypot(x - VILLAGE[0], y - VILLAGE[1]) < VILLAGE[2]: return 'village'
    if math.hypot(x - RUINES[0], y - RUINES[1]) < RUINES[2]: return 'ruines'
    if q > .9: return 'rivage'
    return 'champs'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('village', 'port', 'champs', 'ruines'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if _driv(x, y) < 1.3 or math.hypot(x - BASSIN[0], y - BASSIN[1]) < BASSIN[2] + .8: return True
    return False


def batiments(seed=3535):
    rnd = random.Random(seed); out = []; pris = []
    cl = (VILLAGE[0] - 2.5, VILLAGE[1] - .5)                             # [C] Marco exerce la médecine au village : cabinet [I]
    out.append(dict(x=cl[0], y=cl[1], ang=math.pi / 2, w=1.9, d=1.4, type='clinique', etages=2, niveau=1, zone='village')); pris.append((cl[0], cl[1], 1.2))
    for essai in range(15000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ == 'champs' and rnd.random() < .985: continue
        t = {'village': 'maison', 'port': 'maison', 'champs': 'ferme', 'ruines': 'ruine'}.get(z_)
        if t is None: continue
        s = {'maison': .58, 'ferme': .85, 'ruine': .6}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - VILLAGE[0], y - VILLAGE[1])
        lv = 1 if d < 4 else (2 if z_ in ('village', 'port') else 3)
        ang = round(math.atan2(VILLAGE[1] - y, VILLAGE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .4), niveau=lv, zone=z_))
    return out


def arbres(seed=3505):
    """[I] vergers et haies dans les champs (prospérité), bosquets sur le plateau, arbres au bord de l'eau"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(10000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('champs', 'plateau', 'village', 'ruines'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 3.4 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if _driv(x, y) < 1.0: continue
        p = {'champs': .05, 'plateau': .07, 'village': .02, 'ruines': .03}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .5 * rnd.random(), 'verger' if z_ == 'champs' else ('pin' if z_ == 'plateau' else 'feuillu'), 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), round(height(*BADGE3D), 1), 'badge25', zone(*BADGE25), 'cascade', zone(*CASCADE), round(height(*CASCADE), 1),
          'village', zone(*VILLAGE[:2]), 'ruines', zone(*RUINES[:2]), 'phare', zone(*at_coast(PHARE_A, .9)), 'port', zone(*at_coast(PORT_A, .9)))
