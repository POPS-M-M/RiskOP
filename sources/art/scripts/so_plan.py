"""Royaume de Sorbet — plan de masse et plan de production (île 30 de la production, 27e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/royaume_de_sorbet.json. Sources (consultées le 06/12/2026) : Sportskeeda Wiki « Sorbet Kingdom in
One Piece » ; Sportskeeda, aperçu de l'épisode 1131.
  [C] royaume de South Blue ; « on sait peu de chose de sa géographie » ; son roi s'est retourné contre ses sujets et les a attaqués.
  [C?] (de mémoire) église où vivait un futur roi du pays ; palais royal.
  [I] tout le décor : collines douces, capitale aux maisons couleur sorbet (rose framboise, citron, menthe, abricot), palais sur une
      colline, église et maison d'enfants sur la colline ouest, villages, vignes et oliviers, port, phare au niveau 4.
Exclus : personnages, symboles religieux, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Royaume de Sorbet'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

PALAIS = (12.0, -15.0, 4.0)           # [C? palais] colline du palais [I]
EGLISE = (-15.0, -7.0)                # [C? église] colline ouest [I]
CAPITALE = (4.0, 5.0, 9.5)            # [I] capitale
VILLAGES = [(-13.0, 12.0, 4.0), (-4.0, -20.0, 3.5)]
PORT_A = D(60)                        # [I] port au sud-est
PHARE_A = D(-5)                       # [I] phare (niveau 4)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.4 + .9 * math.sin(x * .17 + .3) * math.cos(y * .15 + .2) + .35 * math.sin(x * .4 - y * .3)
    for cx, cy, a, rr in ((PALAIS[0], PALAIS[1], 5.0, 7.0), (EGLISE[0], EGLISE[1], 3.5, 5.5)):
        d = math.hypot(x - cx, y - cy); h += a * (1 - ss(0, rr, d)) ** 1.3
    if math.hypot(x - PALAIS[0], y - PALAIS[1]) < PALAIS[2]: h = 1.4 + 5.0 + .5
    port = angd(th, PORT_A) < .3
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .3 and q > .84: return 'port'
    if math.hypot(x - PALAIS[0], y - PALAIS[1]) < PALAIS[2]: return 'palais'
    if math.hypot(x - EGLISE[0], y - EGLISE[1]) < 2.6: return 'eglise'
    if q > .9: return 'rivage'
    if math.hypot(x - CAPITALE[0], y - CAPITALE[1]) < CAPITALE[2]: return 'capitale'
    for vx, vy, vr in VILLAGES:
        if math.hypot(x - vx, y - vy) < vr: return 'village'
    if math.sin(x * .35 + 1) * math.cos(y * .3) > .35: return 'vignes'
    return 'campagne'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('capitale', 'village', 'port', 'campagne', 'vignes'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - CAPITALE[0], y - CAPITALE[1]) < 1.8: return True                 # place et fontaine
    return False


def batiments(seed=3030):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(16000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ in ('campagne', 'vignes') and rnd.random() < .97: continue
        t = {'capitale': 'casa', 'village': 'casa', 'port': 'entrepot'}.get(z_, 'ferme')
        s = {'casa': .62, 'entrepot': .9, 'ferme': .9}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - CAPITALE[0], y - CAPITALE[1])
        lv = 1 if (z_ == 'capitale' and d < 6.5) or z_ == 'port' else (2 if z_ in ('capitale', 'village') else 3)
        cx, cy = (CAPITALE[0], CAPITALE[1]) if z_ == 'capitale' else (x + 1, y)
        ang = round(math.atan2(cy - y, cx - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (z_ == 'capitale' and rnd.random() < .6), niveau=lv, zone=z_))
    return out


def arbres(seed=3003):
    """[I] oliviers et pins parasols dans la campagne, cyprès près de l'église"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ not in ('campagne', 'rivage', 'capitale'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        p = {'campagne': .07, 'rivage': .02, 'capitale': .01}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .5 * rnd.random(), 'olivier' if rnd.random() < .6 else 'pin', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'palais', zone(*PALAIS[:2]), 'eglise', zone(*EGLISE), 'phare', zone(*at_coast(PHARE_A, .9)))
