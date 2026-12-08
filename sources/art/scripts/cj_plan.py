"""Cap des Jumeaux — plan de masse et plan de production (île 45 de la production, 44e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/cap_des_jumeaux.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki, « Twin Cape in One Piece ».
  [C] au pied de Reverse Mountain, là où la Red Line rencontre Grand Line : premier endroit atteint en descendant la montagne ;
      un phare y est tenu par Crocus depuis 52 ans.
  [C?] (de mémoire) deux caps rocheux de part et d'autre de la sortie du canal ; le phare sur un cap, avec un petit jardin
      (parasol, chaise longue) et une maisonnette ; l'immense falaise rouge de la Red Line en arrière-plan.
  [I] le canal de descente creusé dans la falaise au nord, le cap ouest habité (mouillage de marins qui attendent de repartir),
      les rochers rouges des caps (comme l'aperçu 2.5D « redrock + phare »).
Exclus : personnages, animaux (la baleine n'est pas reprise, ni les marques qu'elle laisse sur la falaise), emblèmes, inscriptions.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Cap des Jumeaux'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

MUR_Y = -19.0                 # [C] pied de la Red Line (falaise au nord) [position I]
MUR_H = 17.0                  # hauteur de la falaise [I]
PHARE = (21.0, 19.0)          # [C] phare de Crocus ; [C?] sur le cap est ; position [I]
JARDIN = (18.5, 14.0)         # [C?] jardin au parasol près du phare
MOUILLAGE = (-3.5, 7.0)       # [I] hameau de marins du cap ouest
JETEE = ((2.0, 11.0), (6.8, 12.5))


def canal_x(y): return 10.0 + .7 * math.sin(y * .16)


def canal_hw(y):
    if y < MUR_Y: return 2.4
    if y < 8: return 2.8
    return 2.8 + (y - 8) * .26              # baie entre les deux caps


def _mur(x, y):
    return MUR_Y + .9 * math.sin(x * .35) + .6 * math.sin(x * .9 + 1)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    dc = abs(x - canal_x(y)) / canal_hw(y); ym = _mur(x, y)
    if dc < 1:
        if y < ym - 1.5: return -.3 + MUR_H * .85 * ss(ym - 1.5, -R, y)   # [C] descente de Reverse Mountain : eau en pente
        return -.6 - .6 * (1 - dc)
    berge = ss(1, 1.6, dc)
    if y < ym:                                                   # Red Line : paroi presque verticale puis haut plateau
        t = ss(ym, ym - 3.2, y)
        return (1.6 + MUR_H * t + 1.2 * math.sin(x * .7) * t) * berge + (-.2) * (1 - berge)
    h = 1.3 + .7 * math.sin(x * .3 + y * .2) + 2.2 * ss(8, 0, abs(x + 14)) * ss(10, 2, abs(y + 2))   # croupe rocheuse du cap ouest
    h += 1.6 * ss(4, 0, math.hypot(x - PHARE[0], y - PHARE[1]) - 2)                                   # promontoire du phare
    h = h * ss(.985, .9, q) + (-.4) * (1 - ss(.985, .9, q))
    return h * berge + (-.2) * (1 - berge)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    dc = abs(x - canal_x(y)) / canal_hw(y); ym = _mur(x, y)
    if dc < 1: return 'cascade' if y < ym - 1.5 else 'canal'
    if y < ym: return 'falaise' if y > ym - 3.4 else 'redline'
    if q > .93: return 'roche'
    if math.hypot(x - JARDIN[0], y - JARDIN[1]) < 3.2: return 'jardin'
    return 'cap_est' if x > canal_x(y) else 'cap_ouest'


def obstacle(x, y):
    if zone(x, y) not in ('cap_ouest', 'cap_est'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - PHARE[0], y - PHARE[1]) < 3.4: return True
    if abs(x - canal_x(y)) < canal_hw(y) + 1.0: return True
    return False


def batiments(seed=4545):
    """[I] hameau de marins (maisons basses, entrepôts) au mouillage du cap ouest ; quelques cabanes de pêcheurs au cap est"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(14000):
        if rnd.random() < .75: x, y = MOUILLAGE[0] + rnd.gauss(0, 4.2), MOUILLAGE[1] + rnd.gauss(0, 3.6)
        else: x, y = rnd.uniform(13, 30), rnd.uniform(-16, 8)
        z_ = zone(x, y)
        if z_ not in ('cap_ouest', 'cap_est'): continue
        t = 'entrepot' if (z_ == 'cap_ouest' and rnd.random() < .25) else 'maison'
        s = {'entrepot': .85, 'maison': .6}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .4 for px, py, ps in pris): continue
        if z_ == 'cap_est' and sum(1 for b in out if b['zone'] == 'cap_est') >= 6: continue
        pris.append((x, y, s))
        dm = math.hypot(x - MOUILLAGE[0], y - MOUILLAGE[1])
        lv = 1 if dm < 4 else (2 if dm < 7 else 3)
        ang = round(math.atan2(JETEE[0][1] - y, JETEE[0][0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1, niveau=lv, zone=z_))
        if len(out) >= 34: break
    return out


def arbres(seed=4504):
    """[C?] quelques palmiers près du phare ; [I] palmiers et buissons épars, rochers rouges sur les caps"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-20, 33)
        z_ = zone(x, y)
        if z_ not in ('cap_ouest', 'cap_est', 'jardin', 'roche'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - PHARE[0], y - PHARE[1]) < 2.6 or math.hypot(x - JARDIN[0], y - JARDIN[1]) < 1.6: continue
        if abs(x - canal_x(y)) < canal_hw(y) + .6: continue
        p = rnd.random()
        if z_ == 'roche':
            if p < .05: out.append((x, y, .7 + .6 * rnd.random(), 'rocher', 1))
        elif p < .016: out.append((x, y, .8 + .4 * rnd.random(), 'palmier', 1))
        elif p < .04: out.append((x, y, .5 + .4 * rnd.random(), 'rocher', 1))
        elif p < .075: out.append((x, y, .4 + .3 * rnd.random(), 'buisson', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'phare', zone(*PHARE), 'jardin', zone(*JARDIN), 'mouillage', zone(*MOUILLAGE), 'jetee', [zone(*p) for p in JETEE])
