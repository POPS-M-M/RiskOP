"""Flevance — plan de masse et plan de production (île 41 de la production, 40e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/flevance.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki, « Flevance in One Piece ».
  [C] pays de North Blue, la « Ville blanche » : « un pays de neige sorti d'un conte, car les arbres et l'herbe étaient d'un blanc
      pur » ; la plupart des bâtiments sont blancs, les chemins pavés de carreaux blancs.
  [C] le plomb ambré, minerai rare découvert sous Flevance (la source suggère l'exploitation minière sans décrire de mine).
  [C] l'hôpital : grand bâtiment blanc « comme une immense maison de ville », clôturé de grilles en fer forgé ; il sert aussi d'école.
  [C] une famille royale (qui a fui) ; [C?] château royal : non décrit, rendu d'après l'aperçu 2.5D existant (château blanc).
  [I] relief, emplacements, formes ; entrées de mine sur la colline nord-est [C? mine] ; la ville est montrée avant sa destruction.
Exclus : personnages, emblèmes, inscriptions, symboles religieux, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Flevance'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

COLLINE = (11.0, -14.0, 9.0, 11.0)     # [C plomb ambré sous Flevance ; I] colline des mines
VILLE = (-3.0, 6.0, 11.0)              # [C] Ville blanche ; place [I]
HOPITAL = (-8.0, 1.0)                  # [C] hôpital ; place [I]
PALAIS = (-15.0, -11.0, 4.5, 3.5)      # [C?] château royal sur une butte ; (x, y, r, h) [I]
MINES = [D(150), D(190), D(230), D(100)]   # [C?] entrées de mine autour de la colline (angles depuis son centre) [I]
PORT_A = D(120)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.2 + .4 * math.sin(x * .28 + .4) * math.cos(y * .25) + .25 * math.sin(x * .7 - y * .5)
    cx, cy, cr, ch = COLLINE; d = math.hypot(x - cx, y - cy)
    h = max(h, 1.0 + ch * (1 - ss(0, cr * (1 + .1 * math.sin(math.atan2(y - cy, x - cx) * 3)), d)) ** 1.5)
    px, py, pr, ph = PALAIS; dp = math.hypot(x - px, y - py)
    h = max(h, 1.2 + ph * (1 - ss(pr * .6, pr * 1.3, dp)))
    if math.hypot(x - VILLE[0], y - VILLE[1]) < VILLE[2]: h = h * .3 + 1.3 * .7
    port = angd(th, PORT_A) < .25
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .25 and q > .84: return 'port'
    if math.hypot(x - PALAIS[0], y - PALAIS[1]) < PALAIS[2] * .75: return 'palais'
    cx, cy, cr, ch = COLLINE
    if math.hypot(x - cx, y - cy) < cr * .8: return 'colline'
    if math.hypot(x - HOPITAL[0], y - HOPITAL[1]) < 2.6: return 'hopital'
    if math.hypot(x - VILLE[0], y - VILLE[1]) < VILLE[2]: return 'ville'
    if q > .9: return 'rivage'
    return 'prairie'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'port', 'prairie'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - HOPITAL[0], y - HOPITAL[1]) < 3.4: return True
    return False


def batiments(seed=4141):
    rnd = random.Random(seed); out = []; pris = []
    out.append(dict(x=HOPITAL[0], y=HOPITAL[1], ang=math.pi / 2, w=3.6, d=2.4, type='hopital', etages=3, niveau=1, zone='hopital'))
    for essai in range(15000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ == 'prairie' and rnd.random() < .99: continue
        t = {'ville': 'maison', 'port': 'maison', 'prairie': 'ferme'}.get(z_)
        if t is None: continue
        s = {'maison': .6, 'ferme': .8}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - VILLE[0], y - VILLE[1])
        lv = 1 if d < 5 else (2 if z_ in ('ville', 'port') else 3)
        ang = round(math.atan2(VILLE[1] - y, VILLE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .5), niveau=lv, zone=z_))
    return out


def arbres(seed=4101):
    """[C] arbres d'un blanc pur ; [I] bosquets et alignements"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(10000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('prairie', 'ville', 'colline'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - HOPITAL[0], y - HOPITAL[1]) < 3.2: continue
        p = {'prairie': .07, 'ville': .012, 'colline': .025}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .5 * rnd.random(), 'blanc', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    print(len(arbres()), 'arbres', 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'palais', zone(*PALAIS[:2]), 'colline', zone(*COLLINE[:2]), 'hop', zone(*HOPITAL))
