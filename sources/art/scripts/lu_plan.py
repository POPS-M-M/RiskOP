"""Lulusia — plan de masse et plan de production (île 31 de la production, 28e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/lulusia.json. Sources (consultées le 06/12/2026) : ComicBook.com, « One Piece Anime Reveals the
Annihilation of Lulusia » ; DaddyJim, « Lulusia Kingdom ».
  [C] royaume de Paradise où se cachait un chef révolutionnaire ; le pays, couvert de nuages, a été anéanti par des rayons tombés
      du ciel et n'a laissé qu'un cratère géant au milieu de l'océan.
  [I] l'île est montrée AVANT sa destruction (même choix que God Valley) ; tout le décor : ville en terrasses sur une colline
      centrale, palais à coupoles de cuivre vert au sommet, escaliers, campagne et forêt à l'ouest, rivière, port au nord,
      fort de guet au niveau 4.
Exclus : personnages, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Lulusia'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

COLLINE = (9.0, 4.0, 12.0)             # [I] colline de la capitale (x, y, rayon)
TERRASSES = [(12.0, 1.6), (9.0, 3.6), (6.0, 5.6), (3.0, 7.6)]   # (rayon, altitude du palier) [I]
PORT_A = D(-70)                       # [I] port au nord
FORT_A = D(160)                       # [I] fort de guet (niveau 4)


def riviere(x, y):
    """[I] rivière de l'ouest qui descend vers la côte sud-ouest"""
    return abs(y - (-6 + .9 * (-x - 4) + 2.5 * math.sin(x * .25))) < .9 and x < -4


def d_col(x, y): return math.hypot(x - COLLINE[0], y - COLLINE[1])


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.3 + .45 * math.sin(x * .2 + .4) * math.cos(y * .23) + .25 * math.sin(x * .55 - y * .35)
    d = d_col(x, y)
    for rr, z in TERRASSES:
        if d < rr: h = max(h, z + .2 * (1 - ss(rr - .8, rr, d)) - .2)
        elif d < rr + .7: h = max(h, z * (1 - ss(rr, rr + .7, d)) + h * ss(rr, rr + .7, d))
    if riviere(x, y): h = -.6
    port = angd(th, PORT_A) < .3
    k = ss(.87, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def terrasse(x, y):
    d = d_col(x, y)
    for i, (rr, z) in enumerate(reversed(TERRASSES)):
        if d < rr - .4: return 3 - i
    return None


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if riviere(x, y): return 'riviere'
    if angd(th, PORT_A) < .3 and q > .84: return 'port'
    t = terrasse(x, y)
    if t == 3: return 'palais'
    if t is not None: return 'terrasse%d' % t
    if d_col(x, y) < COLLINE[2] + .8: return 'talus'
    if q > .9: return 'rivage'
    if x < -6: return 'foret'
    return 'campagne'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('terrasse0', 'terrasse1', 'terrasse2', 'port', 'campagne'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if abs(y - COLLINE[1]) < .8 and x < COLLINE[0]: return True                          # grand escalier ouest
    rr = d_col(x, y)
    for r0, z in TERRASSES:
        if abs(rr - r0) < .45: return True                                                  # bord des paliers
    return False


def batiments(seed=3131):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(16000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ == 'campagne' and rnd.random() < .93: continue
        t = {'port': 'entrepot', 'campagne': 'ferme'}.get(z_, 'maison')
        s = {'maison': .58, 'entrepot': .9, 'ferme': .8}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .28 for px, py, ps in pris): continue
        pris.append((x, y, s))
        lv = {'terrasse2': 1, 'terrasse1': 1, 'terrasse0': 2, 'port': 1, 'ferme': 3}.get(z_, 3)
        a = math.atan2(y - COLLINE[1], x - COLLINE[0])
        ang = a if t == 'maison' else round(a / (math.pi / 2)) * (math.pi / 2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .72, type=t, etages=1 + (rnd.random() < .6), niveau=lv, zone=z_))
    return out


def arbres(seed=3113):
    """[I] forêt de feuillus à l'ouest, arbres épars dans la campagne"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ not in ('foret', 'campagne', 'talus', 'rivage'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        p = {'foret': .2, 'campagne': .03, 'talus': .05, 'rivage': .015}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .5 * rnd.random(), 'feuillu' if rnd.random() < .75 else 'cypres', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'palais', zone(*COLLINE[:2]), round(height(*COLLINE[:2]), 1), 'fort', zone(*at_coast(FORT_A, .9)))
