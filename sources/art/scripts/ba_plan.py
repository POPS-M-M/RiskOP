"""Baratie — plan de masse et plan de production (île 44 de la production, 43e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/baratie.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki, « Baratie in One Piece ».
  [C] restaurant flottant : grand navire de forme ovale à fond rond, mâts ordinaires, une tête de poisson en proue (détachable) ;
      ailerons repliés sous la coque ; quatre niveaux : grande salle au pont inférieur, cuisine au pont du milieu, logements des
      cuisiniers au pont supérieur ; canons sur les flancs ; deux petits bateaux annexes (ravitaillement, courses).
  [C] mouillé dans la région de Sambas, East Blue, assez près de l'entrée de Grand Line.
  [I] le territoire de jeu : lagon entouré d'îlots de sable à palmiers (comme l'aperçu 2.5D), cabanes de pêcheurs, réserves et
      pontons ; le Baratie est au mouillage au milieu du lagon.
  Refonte du 08/12/2026 : restaurant-navire en forme de poisson, tête de poisson en proue [C] (rk_restaurant.baratie_poisson).
Exclus : personnages, animaux, emblèmes, inscriptions, navires identifiables autres que le restaurant.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Baratie'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

BARATIE = (5.0, 3.0, 0.15)             # [C] restaurant au mouillage ; (x, y, cap) [I]
ILOTS = [(0.0, -10.0, 5.2), (0.0, 16.5, 4.0), (-17.0, -5.0, 4.6), (-13.0, 12.0, 4.2), (17.0, -13.0, 4.4), (19.0, 11.0, 3.8), (-7.0, -21.0, 3.6), (9.0, -22.0, 3.0), (-22.0, 4.5, 2.8)]   # [I]


def _ilot(x, y):
    best = None
    for k, (cx, cy, cr) in enumerate(ILOTS):
        a = math.atan2(y - cy, x - cx); rr = cr * (1 + .14 * math.sin(a * 3 + k) + .06 * math.sin(a * 7 + 2 * k))
        d = math.hypot(x - cx, y - cy) / rr
        if best is None or d < best[0]: best = (d, k)
    return best


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    d, k = _ilot(x, y)
    if d < 1: return .35 + 1.0 * (1 - ss(.2, 1, d)) + .15 * math.sin(x * 1.3) * math.cos(y * 1.1)
    return -.25 - 1.0 * ss(1, 1.6, d)                                                       # lagon peu profond : la mer du jeu le remplit


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    d, k = _ilot(x, y)
    if d < .72: return 'ilot'
    if d < 1: return 'plage'
    return 'lagon'


def obstacle(x, y):
    if zone(x, y) != 'ilot': return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    return False


def batiments(seed=4444):
    """[I] cabanes de pêcheurs, réserves du restaurant et poissonneries sur les îlots"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(12000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28)
        if zone(x, y) != 'ilot': continue
        d, k = _ilot(x, y); cx, cy, cr = ILOTS[k]
        t = 'reserve' if k in (2, 3) else 'cabane'
        s = {'reserve': .75, 'cabane': .55}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .35 for px, py, ps in pris): continue
        pris.append((x, y, s))
        db = math.hypot(cx - BARATIE[0], cy - BARATIE[1])
        lv = 1 if db < 17 else (2 if db < 22 else 3)
        ang = round(math.atan2(BARATIE[1] - y, BARATIE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1, niveau=lv, zone='ilot', ilot=k))
    return out


def arbres(seed=4404):
    """[I] palmiers des îlots (aperçu 2.5D : île tropicale)"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(8000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28)
        if zone(x, y) not in ('ilot', 'plage'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if rnd.random() < .1: out.append((x, y, .8 + .4 * rnd.random(), 'palmier', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    print(len(arbres()), 'arbres', 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'baratie', zone(*BARATIE[:2]), [zone(*i[:2]) for i in ILOTS])
