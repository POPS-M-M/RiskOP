"""Shells Town — plan de masse et plan de production (île 52 de la production, 52e de la liste ; procédure art/PROCEDURE_ILE.md, 07/12/2026).
Fiche canonique : art/data/fiches/shells_town.json. Sources (consultées le 07/12/2026) :
  TV Tropes, « Recap / One Piece Romance Dawn Arc » ; daddyjim.com, « 153rd Branch ».
  [C] île d'East Blue avec une base de la Marine (153e division) ; un mur entoure la base, et par-dessus on voit une cour avec un poteau
      (où un prisonnier est attaché) ; la base a une tour avec un balcon en haut ; une statue géante du capitaine y est installée
      (personnage : NON représentée) ; la ville de Shells Town autour.
  [C?] (de mémoire) ville portuaire aux maisons à toits colorés, petit restaurant, port.
  [I] base au nord (enceinte rectangulaire, bâtiment principal blanc à toits bleus, tour à balcon, niveau 4), cour au poteau,
      ville au sud autour d'une place, port et jetées au sud-est, arbres ronds (aperçu 2.5D : forteresse, toits bleus et rouges).
Exclus : personnages, statue, emblèmes de la Marine, inscriptions, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Shells Town'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

BASE = (3.0, -18.5, 7.5, 4.2)      # enceinte [C] (cx, cy, demi-largeur, demi-profondeur) [I]
TOUR = (7.0, -20.0)                # [C] tour à balcon
POTEAU = (-2.8, -16.4)              # [C] cour au poteau
PLACE = (-2.0, 7.0)                # [I] place de la ville
PORT = (14.0, 14.0)                # [C?] port
JETEES = [((12.5, 16.0), (16.5, 20.5)), ((16.0, 12.0), (21.0, 15.0))]


def dans_base(x, y, marge=0.0):
    cx, cy, hw, hh = BASE; return abs(x - cx) < hw + marge and abs(y - cy) < hh + marge


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.0 + .5 * math.sin(x * .3) * math.cos(y * .25) + 1.2 * ss(-4, -16, y)          # légère butte au nord sous la base
    if dans_base(x, y, 1.0): h = 2.2 + .05 * math.sin(x)                                 # plate-forme de la base
    cote = ss(.99, .88, q)
    port = ss(6, 2, math.hypot(x - PORT[0] - 3, y - PORT[1] - 3))                        # anse du port
    return (h * (1 - port) + (-.6) * port) * cote + (-.5) * (1 - cote)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if height(x, y) < 0: return 'anse'
    if dans_base(x, y): return 'cour' if math.hypot(x - POTEAU[0], y - POTEAU[1]) < 2.2 else 'base'
    if dans_base(x, y, 1.0): return 'glacis'
    if q > .9: return 'plage'
    if math.hypot(x - PLACE[0], y - PLACE[1]) < 2.4: return 'place'
    return 'ville' if y > -11 else 'pre'


def obstacle(x, y):
    if zone(x, y) not in ('ville', 'pre'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    return False


def batiments(seed=5252):
    """[C] ville ; [C?] maisons à toits colorés, restaurant ; [I] répartition autour de la place"""
    rnd = random.Random(seed); out = []; pris = []
    out.append(dict(x=PLACE[0] + 3.2, y=PLACE[1] - .6, ang=math.pi, w=2.2, d=1.6, type='restaurant', etages=2, niveau=1, zone='ville'))
    pris.append((PLACE[0] + 3.2, PLACE[1] - .6, 1.2))
    for essai in range(16000):
        x, y = PLACE[0] + rnd.gauss(0, 7.5), PLACE[1] + rnd.gauss(0, 6.5)
        if obstacle(x, y): continue
        s = rnd.uniform(.6, .9)
        if any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .45 for px, py, ps in pris): continue
        pris.append((x, y, s)); dp = math.hypot(x - PLACE[0], y - PLACE[1])
        lv = 1 if dp < 5.5 else (2 if dp < 9.5 else 3)
        ang = round(math.atan2(PLACE[1] - y, PLACE[0] - x) / (math.pi / 2)) * (math.pi / 2)
        t = 'entrepot' if math.hypot(x - PORT[0], y - PORT[1]) < 6 else 'maison'
        out.append(dict(x=x, y=y, ang=ang, w=2 * s, d=2 * s * .8, type=t, etages=1 + (rnd.random() < (.5 if lv == 1 else .2)), niveau=lv, zone='ville'))
        if len(out) >= 62: break
    return out


def arbres(seed=5204):
    """[I] arbres ronds (aperçu 2.5D), haies"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-29, 29), rnd.uniform(-29, 29)
        z_ = zone(x, y)
        if z_ not in ('ville', 'pre', 'plage'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .35 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        p = rnd.random(); dens = .06 if z_ == 'pre' else (.025 if z_ == 'ville' else .015)
        if p < dens: out.append((x, y, .7 + .5 * rnd.random(), 'rond', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'tour', zone(*TOUR), 'poteau', zone(*POTEAU), 'place', zone(*PLACE), 'port', zone(*PORT), [zone(*j[1]) for j in JETEES])
