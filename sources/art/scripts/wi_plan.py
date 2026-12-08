"""Île de Winner — plan de masse et plan de production (île 33 de la production, 31e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/ile_de_winner.json. Source (consultée le 06/12/2026) : DaddyJim, « Épisode 1093 » (première
apparition du lieu « Île Winner »).
  [C] île du Nouveau Monde où deux équipages pirates se sont affrontés ; pendant le combat, une montagne entière a été soulevée puis
      découpée net.
  [C] aucune source consultée ne décrit le reste de l'île.
  [I] tout le décor : montagne coupée à plat, sommet tranché couché à côté, rochers fendus, landes et bois, petit village de
      pêcheurs à l'abri au sud-est, phare au niveau 4.
Exclus : personnages, sous-marin et navires identifiables, emblèmes, inscriptions, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Île de Winner'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

MONT = (-12.0, -5.0, 8.0, 18.0, 9.0)  # (x, y, rayon, hauteur pleine, altitude de la coupe) [C : montagne découpée] [I]
SOMMET = (-21.0, -6.0)               # [I] sommet tranché couché au nord-ouest
VILLAGE = (9.0, 9.0, 8.0)             # [I] village de pêcheurs
PORT_A = D(40)
PHARE_A = D(-35)                      # [I] phare (niveau 4)


def mont_h(x, y):
    mx, my, mr, mh, mc = MONT; a = math.atan2(y - my, x - mx)
    d = math.hypot(x - mx, y - my) / (mr * (1 + .12 * math.sin(a * 4 + .6)))
    if d > 1.3: return 0
    return min(mh * (1 - ss(0, 1.25, d)) ** 1.25, mc + .3 * math.sin(x * 3) * 0)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.3 + .6 * math.sin(x * .22 + .4) * math.cos(y * .2) + .3 * math.sin(x * .6 - y * .45)
    h += mont_h(x, y)
    if math.hypot(x - VILLAGE[0], y - VILLAGE[1]) < VILLAGE[2]: h = h * .4 + 1.3 * .6
    port = angd(th, PORT_A) < .28
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .28 and q > .84: return 'port'
    m = mont_h(x, y)
    if m >= MONT[4] - .05: return 'coupe'
    if m > 1.5: return 'montagne'
    if math.hypot(x - VILLAGE[0], y - VILLAGE[1]) < VILLAGE[2]: return 'village'
    if q > .9: return 'rivage'
    if x > -2 and y < 2: return 'bois'
    return 'lande'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('village', 'port', 'lande'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - VILLAGE[0], y - VILLAGE[1]) < 1.4: return True
    return False


def batiments(seed=3333):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-31, 31), rnd.uniform(-31, 31); z_ = zone(x, y)
        if z_ == 'lande' and rnd.random() < .975: continue
        t = {'village': 'maison', 'port': 'cabane', 'lande': 'ferme'}[z_] if z_ in ('village', 'port', 'lande') else None
        if t is None: continue
        s = {'maison': .58, 'cabane': .55, 'ferme': .8}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - VILLAGE[0], y - VILLAGE[1])
        lv = 1 if (d < 4 or z_ == 'port') else (2 if z_ == 'village' else 3)
        ang = round(math.atan2(VILLAGE[1] - y, VILLAGE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .3), niveau=lv, zone=z_))
    return out


def arbres(seed=3303):
    """[I] bois de conifères au nord-est, arbres épars sur la lande et les pentes"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(10000):
        x, y = rnd.uniform(-31, 31), rnd.uniform(-31, 31); z_ = zone(x, y)
        if z_ not in ('bois', 'lande', 'montagne', 'village'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - SOMMET[0], y - SOMMET[1]) < 6: continue
        p = {'bois': .16, 'lande': .025, 'montagne': .03, 'village': .01}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .5 * rnd.random(), 'pin' if z_ != 'village' and rnd.random() < .7 else 'feuillu', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'mont', zone(*MONT[:2]), round(height(*MONT[:2]), 1), 'sommet', zone(*SOMMET), 'phare', zone(*at_coast(PHARE_A, .9)))
