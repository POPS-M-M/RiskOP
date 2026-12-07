"""Baterilla — plan de masse et plan de production (île 53 de la production, 53e de la liste ; procédure art/PROCEDURE_ILE.md, 07/12/2026).
Fiche canonique : art/data/fiches/baterilla.json. Source (consultée le 07/12/2026) : One Piece Wiki (Fandom), « Baterilla ».
  [C] île de South Blue ; on y voit des palmiers et des cabanes de plage (« cabanas »), comme une île tropicale réelle ;
      « on sait peu de chose d'autre sur cette île ».
  [I] tout le reste : lagon et longue plage au sud, village de cabanes sur pilotis et paillotes, colline verte au nord-ouest avec
      une maison blanche isolée et son jardin (monument, niveau 4), petit port de pêche, cocoteraies.
Exclus : personnages, emblèmes, inscriptions, navires identifiables ; la fouille de l'île par le Gouvernement n'est pas montrée.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Baterilla'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

COLLINE = (-11.0, -12.0, 9.0, 5.5)   # [I] (x, y, rayon, hauteur)
MAISON = (-11.0, -12.5)              # [I] maison blanche de la colline (niveau 4)
VILLAGE = (6.0, 8.0)                 # [C : cabanes] village [I]
LAGON = (10.0, 22.0, 7.0)            # [I] lagon au sud-est (x, y, rayon)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    cx, cy, cr, ch = COLLINE
    h = .7 + ch * (1 - ss(0, 1, math.hypot(x - cx, y - cy) / cr)) ** 1.5 + .3 * math.sin(x * .5) * math.cos(y * .4)
    h *= 1 - .5 * ss(.75, .95, q)                                                   # plages basses
    dl = math.hypot(x - LAGON[0], y - LAGON[1]) / LAGON[2]
    h = h * ss(.8, 1.15, dl) + (-.5) * (1 - ss(.8, 1.15, dl))
    cote = ss(.99, .9, q)
    return h * cote + (-.4) * (1 - cote)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if height(x, y) < 0: return 'lagon'
    if q > .84 or (math.hypot(x - LAGON[0], y - LAGON[1]) < LAGON[2] * 1.35): return 'plage'
    if height(x, y) > 3.0: return 'colline'
    return 'herbe'


def obstacle(x, y):
    if zone(x, y) not in ('herbe', 'plage'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - MAISON[0], y - MAISON[1]) < 3.0: return True
    return False


def batiments(seed=5353):
    """[C] cabanes de plage ; [I] cases sur pilotis, paillotes, hangars de pêche"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(14000):
        if rnd.random() < .7: x, y = VILLAGE[0] + rnd.gauss(0, 5), VILLAGE[1] + rnd.gauss(0, 4.5)
        else: x, y = rnd.uniform(-28, 28), rnd.uniform(-10, 28)
        if obstacle(x, y): continue
        z_ = zone(x, y); t = 'paillote' if z_ == 'plage' else ('case' if rnd.random() < .7 else 'hangar')
        s = {'paillote': .5, 'case': .6, 'hangar': .7}[t]
        if any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .45 for px, py, ps in pris): continue
        pris.append((x, y, s)); dv = math.hypot(x - VILLAGE[0], y - VILLAGE[1])
        lv = 1 if dv < 4.5 else (2 if dv < 8 else 3)
        ang = round(math.atan2(VILLAGE[1] - y, VILLAGE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s, d=2 * s * .85, type=t, etages=1, niveau=lv, zone=z_))
        if len(out) >= 44: break
    return out


def arbres(seed=5304):
    """[C] palmiers ; [I] cocoteraies, buissons fleuris, arbres de la colline"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
        z_ = zone(x, y)
        if z_ not in ('herbe', 'plage', 'colline'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .35 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - MAISON[0], y - MAISON[1]) < 2.8: continue
        p = rnd.random()
        if z_ == 'plage':
            if p < .03: out.append((x, y, .8 + .4 * rnd.random(), 'palmier', 1))
        elif z_ == 'colline':
            if p < .05: out.append((x, y, .7 + .4 * rnd.random(), 'feuillu', 1))
        elif p < .05: out.append((x, y, .8 + .5 * rnd.random(), 'palmier', 1))
        elif p < .07: out.append((x, y, .5 + .3 * rnd.random(), 'fleurs', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'maison', zone(*MAISON), 'village', zone(*VILLAGE), 'lagon', zone(*LAGON[:2]))
