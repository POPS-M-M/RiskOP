"""Little Garden — plan de masse et plan de production (île 40 de la production, 39e de la liste ; procédure art/PROCEDURE_ILE.md,
06/12/2026). Fiche canonique : art/data/fiches/little_garden.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki,
« Little Garden in One Piece ».
  [C] île circulaire ; à son bord, deux pics semblables (les Sea Mountains) ; jungle dense, chaleur humide ; plantes et faune de
      l'époque préhistorique.
  [C] le volcan « horaire » entre en éruption toutes les heures ; beaucoup d'autres volcans à éruptions irrégulières.
  [C] deux géants s'y battent chaque jour depuis un siècle ; chacun a un camp au pied d'une Sea Mountain, où il garde sa nourriture.
  [C] des rois des mers tués, il ne reste que les crânes.
  [C] Mr. 3 y a bâti son quartier général : une maison de cire.
  [I] emplacements, hauteurs, formes et couleurs ; clairière du duel cerclée de pierres (niveau 4) ; abris de branchages.
Exclus : personnages, dinosaures et animaux vivants, armes des géants, emblèmes, inscriptions, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Little Garden'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

MONTS = [(-23.0, 1.0, 5.0, 17.0), (23.0, -1.5, 5.0, 17.0)]           # [C] deux Sea Mountains au bord ; (x, y, r, h) [I]
VOLCAN = (9.0, -15.0, 6.5, 11.0)                                    # [C] volcan horaire ; place [I]
VOLCANS = [(-13.0, -18.0, 4.0, 6.0), (13.0, 15.0, 3.6, 5.0), (-14.0, 15.0, 3.0, 4.0)]   # [C] autres volcans ; [I]
DUEL = (0.0, 2.5, 6.0)                                               # [C] duel quotidien ; [I] clairière centrale
CAMPS = [(-16.5, 1.5), (16.5, -1.0)]                                 # [C] camps au pied des Sea Mountains
CIRE = (-6.0, 11.0)                                                  # [C] maison de cire ; place [I]
CRANES = [(-14.0, 6.0, .4), (15.0, 4.5, 2.6), (3.5, 7.5, 1.5), (-4.0, -2.0, 4.0)]   # [C] crânes de rois des mers ; [I] (x, y, orientation)
PORT_A = D(100)                                                      # [I] crique d'accostage au sud


def _cone(x, y, c, p=1.3):
    cx, cy, cr, ch = c; d = math.hypot(x - cx, y - cy)
    return ch * (1 - ss(0, cr, d)) ** p


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.3 + .5 * math.sin(x * .28 + .4) * math.cos(y * .25) + .3 * math.sin(x * .7 - y * .5)
    for c in MONTS: h = max(h, 1.0 + _cone(x, y, c, .8) * (1 + .12 * math.sin(math.atan2(y - c[1], x - c[0]) * 3)))
    for c in [VOLCAN] + VOLCANS:
        v = _cone(x, y, c, 1.1); d = math.hypot(x - c[0], y - c[1])
        v -= c[3] * .35 * (1 - ss(0, c[2] * .22, d))                                    # cratère
        h = max(h, 1.0 + v)
    dx, dy, dr = DUEL
    if math.hypot(x - dx, y - dy) < dr: h = h * .3 + 1.2 * .7                            # clairière piétinée
    port = angd(th, PORT_A) < .2
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    for c in MONTS:
        if math.hypot(x - c[0], y - c[1]) < c[2] * .9: return 'mont'
    for c in [VOLCAN] + VOLCANS:
        d = math.hypot(x - c[0], y - c[1])
        if d < c[2] * .22: return 'cratere'
        if d < c[2] * .85: return 'volcan'
    if math.hypot(x - DUEL[0], y - DUEL[1]) < DUEL[2]: return 'duel'
    for cx, cy in CAMPS:
        if math.hypot(x - cx, y - cy) < 3.6: return 'camp'
    if angd(th, PORT_A) < .2 and q > .84: return 'port'
    if q > .92: return 'rivage'
    return 'jungle'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('camp', 'jungle', 'port'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - CIRE[0], y - CIRE[1]) < 2.2: return True
    return False


def batiments(seed=4040):
    """[C] camps des géants (huttes à leur échelle), maison de cire ; [I] abris de branchages dans la jungle"""
    rnd = random.Random(seed); out = []; pris = [(CIRE[0], CIRE[1], 1.6)]
    out.append(dict(x=CIRE[0], y=CIRE[1], ang=math.pi / 2, w=2.6, d=2.0, type='cire', etages=2, niveau=2, zone='jungle'))
    for k, (cx, cy) in enumerate(CAMPS):
        out.append(dict(x=cx, y=cy - 1.2, ang=0 if k == 0 else math.pi, w=4.2, d=3.2, type='hutte_geant', etages=1, niveau=1, zone='camp'))
        pris.append((cx, cy - 1.2, 2.4))
    for essai in range(15000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ == 'jungle' and rnd.random() < .994: continue
        t = {'camp': 'reserve', 'jungle': 'abri', 'port': 'abri'}.get(z_)
        if t is None: continue
        s = {'reserve': .9, 'abri': .5}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        lv = 1 if z_ == 'camp' else (2 if z_ == 'port' else 3)
        out.append(dict(x=x, y=y, ang=rnd.choice((0, 1.57, 3.14, 4.71)), w=2 * s * .95, d=2 * s * .75, type=t, etages=1, niveau=lv, zone=z_))
    return out


def arbres(seed=4004):
    """[C] jungle dense préhistorique ; [I] arbres géants, cycas, fougères arborescentes"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(12000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('jungle', 'volcan', 'rivage', 'camp'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if any(math.hypot(x - c[0], y - c[1]) < 2.2 for c in CRANES): continue
        p = {'jungle': .038, 'volcan': .01, 'rivage': .015, 'camp': .008}[z_]
        if rnd.random() < p:
            u = rnd.random(); out.append((x, y, .8 + .5 * rnd.random(), 'geant' if u < .3 else ('fougere' if u < .65 else 'jungle'), 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'volcan', zone(*VOLCAN[:2]), round(height(VOLCAN[0] + 2, VOLCAN[1]), 1), [zone(*c[:2]) for c in MONTS],
          [round(height(*c[:2]), 1) for c in MONTS], 'cire', zone(*CIRE), [zone(*c[:2]) for c in CRANES])
