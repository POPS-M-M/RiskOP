"""Long Ring Long Land — plan de masse et plan de production (île 51 de la production, 51e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/long_ring_long_land.json. Source (consultée le 06/12/2026) : One Piece Wiki (Fandom), « Long Ring Long Land ».
  [C] chaîne de dix îles disposées en anneau, avec un chemin entre les îles qui n'émerge qu'une fois par an ; en réalité une seule
      grande île ; « les grandes plaines de cette île » ; animaux très longs (non représentés).
  [C?] (de mémoire) maison perchée en haut d'un très long poteau (le nomade qui y attend depuis dix ans) ; campement d'un équipage
      pirate et terrain de jeux (course, arène) ; arbres très hauts et minces.
  [I] anneau de dix îles allongées autour d'un lagon, gués de sable entre elles, maison-poteau (niveau 4), campement de tentes et
      piste ovale, yourtes, peupliers très élancés, prairie à herbes hautes.
Exclus : personnages, animaux, emblèmes (aucun pavillon), inscriptions.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Long Ring Long Land'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

CENTRE = (0.0, 3.0); RAYON = 15.5; DEMI_L = 4.6     # anneau [C], dimensions [I]
N = 10; PHASE = -math.pi / 2 + math.pi / N          # gués centrés entre les îles ; îles centrées sur −90° + k·36° + 18°… voir _ile
POTEAU = None                                        # calculé plus bas
CAMP = None


def _polaire(x, y):
    dx, dy = x - CENTRE[0], y - CENTRE[1]; return math.hypot(dx, dy), math.atan2(dy, dx)


def _ile(x, y):
    """(distance normalisée à l'axe de l'anneau, rang de l'île, position dans l'île 0…1 du milieu au bout)"""
    r, a = _polaire(x, y)
    t = (a + math.pi / 2) / (2 * math.pi) * N + .5             # île 0 centrée sur −90° (nord, badge 3D)
    k = int(math.floor(t)) % N; f = abs((t - math.floor(t)) - .5) * 2     # 0 au milieu de l'île, 1 au gué
    w = DEMI_L * (1 - .55 * ss(.55, 1, f)) * (1 + .1 * math.sin(a * 7 + k))
    return abs(r - RAYON) / w, k, f


def centre_ile(k, dr=0.0):
    a = -math.pi / 2 + k * 2 * math.pi / N; return (CENTRE[0] + math.cos(a) * (RAYON + dr), CENTRE[1] + math.sin(a) * (RAYON + dr))


POTEAU = centre_ile(3, .8)       # [C?] maison-poteau
CAMP = centre_ile(7)             # [C?] campement et piste
YOURTES = centre_ile(5)          # [I]


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    d, k, f = _ile(x, y)
    if d < 1:
        if f > .82: return .12 + .1 * (1 - d)                                         # [C] gué qui n'émerge qu'à marée basse
        h = .45 + 1.1 * ss(1, .3, d) * ss(.95, .6, f) + .15 * math.sin(x * .9) * math.cos(y * .8)
        return h
    return -.3 - 1.1 * ss(1, 1.6, d)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    d, k, f = _ile(x, y)
    if d >= 1: return 'lagon' if _polaire(x, y)[0] < RAYON else 'eau'
    if f > .82: return 'gue'
    if d > .78: return 'plage'
    return 'plaine'


def obstacle(x, y):
    if zone(x, y) != 'plaine': return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - POTEAU[0], y - POTEAU[1]) < 2.4 or math.hypot(x - CAMP[0], y - CAMP[1]) < 3.4: return True
    return False


def batiments(seed=5151):
    """[C?] tentes du campement pirate ; [I] yourtes de nomades, abris de pâtres"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(12000):
        c = rnd.choice((CAMP, CAMP, CAMP, YOURTES, YOURTES, centre_ile(rnd.randrange(N))))
        x, y = c[0] + rnd.gauss(0, 3.6), c[1] + rnd.gauss(0, 3.6)
        if obstacle(x, y): continue
        dc = math.hypot(x - CAMP[0], y - CAMP[1]); dy_ = math.hypot(x - YOURTES[0], y - YOURTES[1])
        t = 'tente' if dc < 7.5 else ('yourte' if dy_ < 7 else 'abri')
        if t == 'abri' and sum(1 for b in out if b['type'] == 'abri') >= 8: continue
        s = {'tente': .5, 'yourte': .55, 'abri': .5}[t]
        if any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .35 for px, py, ps in pris): continue
        pris.append((x, y, s))
        lv = 1 if min(dc, dy_) < 5 else (2 if min(dc, dy_) < 7.5 else 3)
        ang = math.atan2(CENTRE[1] - y, CENTRE[0] - x)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s, d=2 * s * .85, type=t, etages=1, niveau=lv, zone='plaine'))
        if len(out) >= 34: break
    return out


def arbres(seed=5104):
    """[C?] arbres très hauts et minces ; [I] peupliers élancés en files, buissons, hautes herbes"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(10000):
        x, y = rnd.uniform(-26, 26), rnd.uniform(-24, 28)
        z_ = zone(x, y)
        if z_ not in ('plaine', 'plage'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - POTEAU[0], y - POTEAU[1]) < 2.2 or math.hypot(x - CAMP[0], y - CAMP[1]) < 3.4: continue
        p = rnd.random()
        if z_ == 'plage':
            if p < .02: out.append((x, y, .5, 'buisson', 1))
        elif p < .09: out.append((x, y, .9 + .5 * rnd.random(), 'peuplier', 1))
        elif p < .22: out.append((x, y, .5 + .4 * rnd.random(), 'herbe', 1))
        elif p < .25: out.append((x, y, .5 + .3 * rnd.random(), 'buisson', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'poteau', zone(*POTEAU), 'camp', zone(*CAMP), 'yourtes', zone(*YOURTES), [zone(*centre_ile(k)) for k in range(N)])
    print('gues', [zone(CENTRE[0] + math.cos(-math.pi / 2 + (k + .5) * 2 * math.pi / N) * RAYON, CENTRE[1] + math.sin(-math.pi / 2 + (k + .5) * 2 * math.pi / N) * RAYON) for k in range(N)])
