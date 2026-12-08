"""Île de Kuraigana — plan de masse et plan de production (île 38 de la production, 37e de la liste ; procédure art/PROCEDURE_ILE.md,
06/12/2026). Fiche canonique : art/data/fiches/ile_de_kuraigana.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki,
« Kuraigana Island in One Piece ».
  [C] île boisée, « sombre et lugubre » ; ancien royaume de Shikkearu, tombé, « désert, des ruines partout ».
  [C] un château, dont Mihawk a fait sa demeure ; il a ensuite, avec Perona, entrepris de remettre la terre en état.
  [C] collines étranges qui s'enroulent en volute (clin d'œil au film « L'Étrange Noël de monsieur Jack ») ; forêts.
  [I] emplacements, formes, couleurs : château de pierre sombre sur une butte, ville en ruine autour, collines à volute, forêt sombre,
      potager remis en culture près du château, petit débarcadère.
Exclus : personnages, animaux identifiables (aucun babouin), emblèmes, inscriptions, croix, navires identifiables (aucun cercueil-bateau).
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Île de Kuraigana'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

BUTTE = (7.0, -3.0, 6.5, 6.0)          # [I] butte du château (x, y, rayon, hauteur)
RUINES = (-4.0, 6.0, 9.0)              # [C] ruines du royaume de Shikkearu ; place [I]
POTAGER = (13.0, 4.0, 3.2)             # [C] terre remise en état ; [I] potager
VOLUTES = [(-14.0, -12.0, 3.6, 8.0, 0.4), (-20.0, 1.0, 3.0, 6.5, 2.0), (-8.0, -20.0, 2.8, 6.0, 4.1), (18.0, -14.0, 3.2, 7.0, 1.2),
           (20.0, 10.0, 2.6, 5.5, 3.0), (-15.0, 16.0, 2.6, 5.0, 5.0), (5.0, -21.0, 2.4, 5.0, .2)]   # [C] collines à volute ; [I] (x, y, r, h, sens)
PORT_A = D(140)


def _colline(x, y, c):
    cx, cy, cr, ch = c[:4]; d = math.hypot(x - cx, y - cy)
    return ch * (1 - ss(0, cr, d)) ** 1.4


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.1 + .45 * math.sin(x * .3 + .2) * math.cos(y * .27) + .25 * math.sin(x * .7 - y * .5)
    bx, by, br, bh = BUTTE; db = math.hypot(x - bx, y - by)
    h = max(h, 1.1 + bh * (1 - ss(br * .55, br, db)))                                        # butte à sommet plat
    for c in VOLUTES: h = max(h, 1.1 + _colline(x, y, c))
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 3: h = min(h, 1.4)
    port = angd(th, PORT_A) < .25
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .25 and q > .84: return 'port'
    bx, by, br, bh = BUTTE; db = math.hypot(x - bx, y - by)
    if db < br * .55: return 'chateau'
    if db < br: return 'butte'
    for c in VOLUTES:
        if math.hypot(x - c[0], y - c[1]) < c[2] * .8: return 'volute'
    if math.hypot(x - POTAGER[0], y - POTAGER[1]) < POTAGER[2]: return 'potager'
    if math.hypot(x - RUINES[0], y - RUINES[1]) < RUINES[2]: return 'ruines'
    if q > .9: return 'rivage'
    return 'foret'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ruines', 'port', 'foret', 'potager'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    return False


def batiments(seed=3838):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28); z_ = zone(x, y)
        if z_ == 'foret' and rnd.random() < .993: continue
        t = {'ruines': 'ruine', 'port': 'cabane', 'foret': 'ruine', 'potager': 'cabane'}.get(z_)
        if t is None: continue
        if z_ == 'ruines' and rnd.random() < .12: t = 'tour'
        if z_ == 'potager' and rnd.random() < .85: continue
        s = {'ruine': .62, 'cabane': .5, 'tour': .5}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - RUINES[0], y - RUINES[1])
        lv = 1 if (z_ in ('potager', 'port')) else (2 if d < 6 else 3)
        ang = round(math.atan2(RUINES[1] - y, RUINES[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1, niveau=lv, zone=z_))
    return out


def arbres(seed=3808):
    """[C] forêts ; [I] arbres morts et conifères sombres, quelques arbres dans les ruines"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(10000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28); z_ = zone(x, y)
        if z_ not in ('foret', 'ruines', 'butte'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        p = {'foret': .15, 'ruines': .03, 'butte': .05}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .5 * rnd.random(), 'mort' if rnd.random() < .45 else 'conifere', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    print(len(arbres()), 'arbres', 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'chateau', zone(*BUTTE[:2]), round(height(*BUTTE[:2]), 1),
          [zone(*c[:2]) for c in VOLUTES], 'port', zone(*at_coast(PORT_A, .9)))
