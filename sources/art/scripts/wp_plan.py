"""Whisky Peak — plan de masse et plan de production (île 49 de la production, 48e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/whisky_peak.json. Sources (consultées le 06/12/2026) : Sportskeeda Wiki, « Whisky Peak in One Piece »
et « Cactus Island in One Piece ».
  [C] Whisky Peak est la seule ville de Cactus Island (Paradise) ; elle ressemble à une ville pueblo ; elle n'est habitée que par des
      chasseurs de primes. Le cimetière de Sapoten s'étend sur plusieurs montagnes énormes en forme de cactus : les nombreuses tombes
      posées sur elles les font ressembler à des épines de cactus ; on peut les escalader.
  [C?] (de mémoire) on entre en ville par une rivière qui vient de la mer ; grande taverne de la fête d'accueil ; lanternes.
  [I] cinq montagnes-cactus au nord, ville pueblo en terrasses au sud de part et d'autre de la rivière, taverne (niveau 4),
      quais, couleur des montagnes, cactus et broussailles.
Exclus : personnages, emblèmes (aucun signe de Baroque Works), inscriptions, symboles religieux (tombes en simples stèles, sans croix).
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Whisky Peak'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

CACTUS = [(-18.0, -13.0, 3.6, 17.0), (-7.0, -21.0, 4.2, 21.0), (7.5, -21.5, 3.8, 18.5), (19.0, -12.5, 3.4, 15.5), (-23.0, 3.0, 2.8, 12.0)]   # (x, y, r, h) [C] [positions I]
TAVERNE = (-4.5, 8.0)            # [C?] grande taverne ; [I] place
VILLE = (0.0, 9.0)               # centre de la ville pueblo [C]
RIV = [(8.5, 34.0), (8.0, 24.0), (6.5, 16.0), (6.0, 9.0), (7.5, 2.5)]   # [C?] rivière d'entrée ; tracé [I]


def dist_riv(x, y):
    best = 99
    for (ax, ay), (bx, by) in zip(RIV, RIV[1:]):
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def riv_hw(y): return 1.6 + .5 * ss(20, 32, y)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.2 + .6 * math.sin(x * .25 + 1) * math.cos(y * .3) + 1.4 * ss(0, -12, y)                 # plateau qui monte vers les cactus
    h += .8 * ss(9, 4, math.hypot(x - VILLE[0], y - VILLE[1]) - 3) * (y < 9)                         # terrasses de la ville
    for cx, cy, cr, ch in CACTUS: h += 1.6 * ss(cr * 2.2, cr, math.hypot(x - cx, y - cy))             # pied évasé des montagnes
    dr = dist_riv(x, y); hw = riv_hw(y) if y > RIV[-1][1] else 1.6
    h = h - (h + .6) * ss(hw + .8, hw, dr) if y > RIV[-1][1] - 1 else h
    cote = ss(.99, .88, q)
    return h * cote + (-.5) * (1 - cote)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if height(x, y) < 0: return 'riviere'
    for cx, cy, cr, ch in CACTUS:
        if math.hypot(x - cx, y - cy) < cr * 1.9: return 'pied'
    if q > .9: return 'falaise'
    if math.hypot(x - VILLE[0], y - VILLE[1]) < 14 and y > -3: return 'ville'
    return 'desert'


def obstacle(x, y):
    if zone(x, y) not in ('ville', 'desert'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - TAVERNE[0], y - TAVERNE[1]) < 3.4 or dist_riv(x, y) < riv_hw(y) + 1.4: return True
    return False


def batiments(seed=4949):
    """[C] ville pueblo : maisons de terre en cubes et terrasses ; [I] répartition, quais, granges du désert"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(16000):
        if rnd.random() < .85: x, y = VILLE[0] + rnd.gauss(0, 5.5), VILLE[1] + rnd.gauss(0, 4.5)
        else: x, y = rnd.uniform(-28, 28), rnd.uniform(-8, 28)
        z_ = zone(x, y)
        if z_ not in ('ville', 'desert'): continue
        s = rnd.uniform(.6, .95) if z_ == 'ville' else .6
        if z_ == 'desert' and sum(1 for b in out if b['type'] == 'ferme') >= 10: continue
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s)); dm = math.hypot(x - TAVERNE[0], y - TAVERNE[1])
        lv = 1 if dm < 7 else (2 if dm < 11 else 3)
        ang = round(math.atan2(TAVERNE[1] - y, TAVERNE[0] - x) / (math.pi / 2)) * (math.pi / 2)
        et = 1 + (rnd.random() < (.5 if dm < 7 else .2))
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .85, type='pueblo' if z_ == 'ville' else 'ferme', etages=et, niveau=lv, zone=z_))
        if len(out) >= 70: break
    return out


def arbres(seed=4904):
    """[I] cactus et broussailles du désert ; [C] tombes (stèles) sur les montagnes — construites à part"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33)
        z_ = zone(x, y)
        if z_ not in ('desert', 'pied', 'ville', 'falaise'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - TAVERNE[0], y - TAVERNE[1]) < 3.2 or dist_riv(x, y) < riv_hw(y) + .8: continue
        p = rnd.random()
        if z_ == 'ville':
            if p < .01: out.append((x, y, .6, 'cactus', 1))
        elif p < .03: out.append((x, y, .6 + .5 * rnd.random(), 'cactus', 1))
        elif p < .06: out.append((x, y, .5 + .4 * rnd.random(), 'buisson', 1))
        elif p < .075: out.append((x, y, .4 + .4 * rnd.random(), 'rocher', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'taverne', zone(*TAVERNE), 'riv', [zone(*p) for p in RIV], [zone(c[0] + c[2] * 2.5, c[1]) for c in CACTUS])
