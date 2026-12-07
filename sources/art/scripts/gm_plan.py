"""Royaume de Germa — plan de masse et plan de production (île 37 de la production, 36e de la liste ; procédure art/PROCEDURE_ILE.md,
06/12/2026). Fiche canonique : art/data/fiches/royaume_de_germa.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki,
« Germa Kingdom in One Piece ».
  [C] « une nation sans sol » : le territoire est fait de plateformes à garde-corps bâties sur les coquilles d'escargots géants ; les
      navires se déplacent seuls et s'assemblent pour donner au royaume sa « forme correcte » ; mâts et voiles sont abaissés pour que
      les bâtiments se raccordent.
  [C] le château royal est le repère central, autour duquel les autres bâtiments s'assemblent ; il repose sur 36 plateformes.
  [C] bâtiments d'allure de châteaux : tours, tourelles, donjons, murs arrondis, flèches coniques ; brique ; quelques salles de métal
      et laboratoires d'aspect futuriste. Ancienne capitale de l'empire de Germa (North Blue), aujourd'hui dans le Nouveau Monde.
  [I] disposition en nid d'abeille des plateformes, passerelles, nombre de plateformes, couleurs ; des coquilles on ne montre que la
      spirale au ras de l'eau (aucune tête, aucun œil) ; le château est sur une grande plateforme ronde (les 36 plateformes fondues).
Exclus : personnages, animaux identifiables (pas d'escargot visible), emblèmes (aucun « 66 »), inscriptions, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Royaume de Germa'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

CHATEAU = (5.0, 2.0, 8.5)              # [C] château central ; grande plateforme ronde [I]
PAS, RP = 7.4, 3.35                    # [I] maille des plateformes et rayon d'une plateforme
ZP = 1.6                               # altitude des ponts des plateformes


def _cells():
    out = [BADGE3D]                                              # [I] une plateforme sous le badge 3D
    for j in range(-6, 7):
        for i in range(-6, 7):
            x = i * PAS + (j % 2) * PAS / 2 - 1.0; y = j * PAS * .866 + .5
            if math.hypot(x - CHATEAU[0], y - CHATEAU[1]) < CHATEAU[2] + RP - .5: continue
            if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2 * RP + .5: continue
            r, th, q = pol(x, y)
            if q < .8: out.append((x, y))
    return out


CELLS = _cells()


def cellule(x, y):
    """rend (index, distance au centre) de la plateforme sous (x, y), index -1 pour le château, None hors plateforme"""
    if math.hypot(x - CHATEAU[0], y - CHATEAU[1]) < CHATEAU[2]: return -1
    for k, (cx, cy) in enumerate(CELLS):
        if math.hypot(x - cx, y - cy) < RP: return k
    return None


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    if cellule(x, y) is not None: return ZP
    d = min([math.hypot(x - cx, y - cy) - RP for cx, cy in CELLS] + [math.hypot(x - CHATEAU[0], y - CHATEAU[1]) - CHATEAU[2]])
    return ZP - (ZP + 1.2) * ss(0, .25, d)                       # bord à pic : la mer du jeu remplit les interstices


def role(k):
    """[I] fonction d'une plateforme : ville de brique, laboratoire, caserne, mâts abaissés (bord)"""
    if k == -1: return 'chateau'
    cx, cy = CELLS[k]; r, th, q = pol(cx, cy)
    if q > .66 and k % 3 == 0: return 'mats'
    return ('labo', 'ville', 'caserne', 'ville', 'ville')[k % 5]


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    k = cellule(x, y)
    if k is None: return 'interstice'
    return role(k)


def obstacle(x, y):
    k = cellule(x, y)
    if k is None or k == -1: return True
    cx, cy = CELLS[k]
    if math.hypot(x - cx, y - cy) > RP - .6: return True           # garde-corps
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if role(k) == 'mats' and math.hypot(x - cx, y - cy) < 1.2: return True
    return False


def batiments(seed=3737):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        t = {'ville': 'maison', 'labo': 'labo', 'caserne': 'caserne', 'mats': 'maison'}.get(z_)
        if t is None: continue
        if z_ == 'mats' and rnd.random() < .7: continue
        s = {'maison': .6, 'labo': .85, 'caserne': .8}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s)); k = cellule(x, y); cx, cy = CELLS[k]
        dc = math.hypot(cx - CHATEAU[0], cy - CHATEAU[1])
        lv = 1 if dc < 15 else (2 if dc < 22 else 3)
        ang = round(math.atan2(cy - y, cx - x) / (math.pi / 2)) * (math.pi / 2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .5), niveau=lv, zone=z_))
    return out


def passerelles():
    """[C] les navires se raccordent ; [I] passerelles entre plateformes voisines et vers le château"""
    out = []; pts = CELLS + [CHATEAU[:2]]
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            (ax, ay), (bx, by) = pts[a], pts[b]; d = math.hypot(bx - ax, by - ay)
            ra = CHATEAU[2] if a == len(pts) - 1 else RP; rb = CHATEAU[2] if b == len(pts) - 1 else RP
            if d - ra - rb < 1.4 and (a + b) % 2 == 0:
                ux, uy = (bx - ax) / d, (by - ay) / d
                out.append(((ax + ux * (ra - .3), ay + uy * (ra - .3)), (bx - ux * (rb - .3), by - uy * (rb - .3))))
    return out


def arbres(seed=3707):
    """[I] petits arbres en bac sur les plateformes de ville"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(5000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33)
        if zone(x, y) != 'ville' or obstacle(x, y): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if rnd.random() < .12: out.append((x, y, .55 + .3 * rnd.random(), 'rond', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(CELLS), 'plateformes', dict(Counter(role(k) for k in range(len(CELLS)))), len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    print(len(arbres()), 'arbres', len(passerelles()), 'passerelles', 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25))
