"""Tequila Wolf — plan de masse et plan de production (île 46 de la production, 45e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/tequila_wolf.json. Sources (consultées le 06/12/2026) :
  TVmaze, résumé de l'épisode « The Crew's Whereabouts! The Bridge That Connects Islands and Man-Eating Plants » ;
  ComicBook.com, « One Piece SBS 111 … Tequila Wolf ».
  [C] un pont immense, en construction depuis plus de 700 ans, dans East Blue ; construit pour le Gouvernement mondial par
      un travail forcé ; de la neige sur le pont (le résumé : « dans la neige, sur Tequila Wolf »).
  [C?] (de mémoire) pont de pierre très large et massif, sur de hautes arches, qui relie des îles ; chantier à son extrémité.
  [I] tracé est-ouest au nord du territoire (pour ne pas masquer les badges depuis la caméra sud), îlot enneigé où le pont
      prend appui, carrière, baraquements, postes de garde, bout inachevé avec échafaudages et grue.
Exclus : personnages (aucun ouvrier ni garde représenté), emblèmes du Gouvernement, inscriptions.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Tequila Wolf'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

BY = -18.5          # axe du pont [I]
DEMI = 3.2          # demi-largeur du tablier [C? très large]
DECK = 9.0          # hauteur du tablier [I]
X0, X1 = -27.0, 13.0   # le pont sort du territoire à l'ouest ; bout inachevé à l'est [C : en construction]
PILES = [X1 + 3.0, X1 + 6.0, X1 + 9.0]   # piles déjà montées au-delà du tablier [I]
ILOT = (0.0, 2.5, 16.5, 18.5)            # îlot enneigé principal (cx, cy, rx, ry) [I]
ILOTS = [(-21.0, -18.5, 4.6), (19.5, 8.0, 4.2), (-19.0, 14.0, 3.6), (9.0, -25.0, 2.6), (22.0, -6.0, 2.8)]   # [I]
CARRIERE = (-9.0, 11.0)                   # [I] carrière de pierre du chantier
RAMPE = (6.0, -13.0)                      # [I] rampe d'accès de l'îlot au tablier


def _ilot(x, y):
    cx, cy, rx, ry = ILOT; a = math.atan2(y - cy, x - cx)
    d = math.hypot((x - cx) / rx, (y - cy) / ry) / (1 + .08 * math.sin(a * 3 + 1) + .05 * math.sin(a * 7))
    best = (d, -1)
    for k, (ix, iy, ir) in enumerate(ILOTS):
        a = math.atan2(y - iy, x - ix); dd = math.hypot(x - ix, y - iy) / (ir * (1 + .12 * math.sin(a * 3 + k)))
        if dd < best[0]: best = (dd, k)
    return best


def sur_pont(x, y): return abs(y - BY) < DEMI and X0 <= x <= X1


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    d, k = _ilot(x, y)
    if d < 1:
        h = .5 + (1.6 if k < 0 else .9) * ss(1, .55, d) + .35 * math.sin(x * .6) * math.cos(y * .5)
        if k < 0:
            h += 2.4 * ss(9, 3, math.hypot(x - 8, y - 8))                       # butte enneigée [I]
            dc = math.hypot(x - CARRIERE[0], y - CARRIERE[1])
            h += 1.8 * ss(6.5, 4.8, dc) - 2.0 * ss(4.2, 2.5, dc)                  # carrière : rebord et fosse [I]
        return h
    return -.3 - 1.2 * ss(1, 1.5, d)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if sur_pont(x, y): return 'pont'
    d, k = _ilot(x, y)
    if d < 1:
        if k < 0 and math.hypot(x - CARRIERE[0], y - CARRIERE[1]) < 4.8: return 'carriere'
        return 'neige' if d < .85 else 'rive'
    return 'eau'


def obstacle(x, y):
    if zone(x, y) != 'neige': return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if abs(y - BY) < DEMI + 1.2 or math.hypot(x - RAMPE[0], y - RAMPE[1]) < 3: return True
    return False


def batiments(seed=4646):
    """[I] baraquements du chantier et postes de garde sur l'îlot ; maisons de chantier sur le tablier (ville du pont)"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(12000):
        x, y = rnd.uniform(-20, 20), rnd.uniform(-16, 22)
        if zone(x, y) != 'neige': continue
        t = 'guet' if rnd.random() < .12 else 'baraque'
        s = {'guet': .6, 'baraque': .8}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .45 for px, py, ps in pris): continue
        pris.append((x, y, s)); dc = math.hypot(x - RAMPE[0], y - RAMPE[1])
        lv = 1 if dc < 13.5 else 2
        ang = round(math.atan2(BY - y, 0) / (math.pi / 2)) * (math.pi / 2) if t == 'baraque' else 0
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * (1.3 if t == 'baraque' else .9), d=2 * s * .7, type=t, etages=1, niveau=lv, zone='neige', z=None))
        if len(out) >= 26: break
    x = X0 + 2.5                                                                # maisons serrées sur le tablier [I]
    while x < X1 - 3:
        for s in (-1, 1):
            if rnd.random() < .78:
                w = rnd.uniform(1.3, 2.0)
                out.append(dict(x=x + rnd.uniform(-.2, .2), y=BY + s * (DEMI - .85), ang=(math.pi / 2 if s > 0 else -math.pi / 2), w=w, d=1.3, type='maison_pont', etages=1 + (rnd.random() < .35),
                                niveau=3 if x < -6 else 2, zone='pont', z=DECK))
        x += 2.3
    return out


def arbres(seed=4604):
    """[I] sapins enneigés épars et rochers ; aucun sur le tablier ni dans la carrière"""
    rnd = random.Random(seed); out = []; Bt = [b for b in batiments() if b['zone'] == 'neige']
    for k in range(9000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
        z_ = zone(x, y)
        if z_ not in ('neige', 'rive'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if abs(y - BY) < DEMI + .8 or math.hypot(x - RAMPE[0], y - RAMPE[1]) < 3: continue
        p = rnd.random()
        if p < .06: out.append((x, y, .8 + .5 * rnd.random(), 'sapin', 1))
        elif p < .08: out.append((x, y, .4 + .4 * rnd.random(), 'rocher', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'carriere', zone(*CARRIERE), 'rampe', zone(*RAMPE), [zone(*i[:2]) for i in ILOTS], 'X1', zone(X1 - 1, BY))
