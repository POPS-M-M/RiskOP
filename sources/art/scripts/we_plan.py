"""Weatheria — plan de masse et plan de production (île 42 de la production, 41e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/weatheria.json. Source (consultée le 06/12/2026) : One Piece Wiki (Fandom), « Weatheria ».
  [C] île volante, posée « sur une grande bulle », qui dérive sans cesse au gré du vent ; dernière position connue : au-dessus de
      l'archipel des Sabaody.
  [C] île de l'étude du temps et des outils qui créent le temps (Wind Knot) ; techniques à base de ballons et de bulles (navires à
      ballon, parapluies à ballon) ; les Weather Balls, son invention majeure, poussent dans un jardin de l'île.
  [I] plateau sur un socle de nuages, village de maisons rondes blanches, centre de recherche à coupole (niveau 4), mâts
      d'anémomètres, jardin des Weather Balls, quai des navires à ballon. La bulle sous l'île n'est pas montrée (voir la fiche).
Exclus : personnages, animaux, emblèmes, inscriptions, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Weatheria'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

ZP = 3.2                                # [I] plateau surélevé sur son socle de nuages
JARDIN = (-9.0, -1.0, 4.5)              # [C] jardin des Weather Balls ; place [I]
CENTRE = (9.0, -4.0)                    # [I] centre de recherche (niveau 4)
VILLAGE = (2.0, 8.0, 8.0)               # [I]
QUAI_A = D(60)                          # [C] navires à ballon ; quai [I]
MATS = [(-2.0, -15.0), (15.0, 6.0), (-16.0, 8.0), (6.0, -18.0), (-17.0, -9.0)]   # [I] mâts d'anémomètres


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = ZP + .35 * math.sin(x * .3 + .4) * math.cos(y * .27) + .2 * math.sin(x * .7 - y * .5)
    h += 1.2 * (1 - ss(0, 6, math.hypot(x - CENTRE[0], y - CENTRE[1])))
    k = ss(.84, .97, q)
    if q < .985: return h * (1 - k) + 1.6 * k
    return 1.6 + (-1.8 - 1.6) * ss(.985, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if q > .9: return 'nuage'
    if math.hypot(x - JARDIN[0], y - JARDIN[1]) < JARDIN[2]: return 'jardin'
    if math.hypot(x - CENTRE[0], y - CENTRE[1]) < 3.2: return 'centre'
    if angd(th, QUAI_A) < .22 and q > .76: return 'quai'
    if math.hypot(x - VILLAGE[0], y - VILLAGE[1]) < VILLAGE[2]: return 'village'
    return 'pre'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('village', 'pre', 'quai'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if any(math.hypot(x - mx, y - my) < 1.2 for mx, my in MATS): return True
    return False


def batiments(seed=4242):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28); z_ = zone(x, y)
        if z_ == 'pre' and rnd.random() < .994: continue
        t = {'village': 'ronde', 'pre': 'labo', 'quai': 'hangar'}.get(z_)
        if t is None: continue
        s = {'ronde': .62, 'labo': .7, 'hangar': .75}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .35 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - VILLAGE[0], y - VILLAGE[1])
        lv = 1 if d < 4 else (2 if z_ in ('village', 'quai') else 3)
        ang = round(math.atan2(VILLAGE[1] - y, VILLAGE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .4), niveau=lv, zone=z_))
    return out


def plants(seed=4202):
    """[C] Weather Balls cultivées en jardin ; [I] rangs de tiges portant des boules de temps"""
    rnd = random.Random(seed); cx, cy, cr = JARDIN; out = []
    for i in range(-5, 6):
        for j in range(-4, 5):
            x, y = cx + i * .75, cy + j * .9 + (i % 2) * .3
            if math.hypot(x - cx, y - cy) < cr - .4: out.append((x, y, rnd.choice(('beau', 'nuage', 'pluie', 'orage'))))
    return out


def arbres(seed=4212):
    """[I] arbres ronds épars sur le plateau"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(8000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28); z_ = zone(x, y)
        if z_ not in ('pre', 'village'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if rnd.random() < (.04 if z_ == 'pre' else .01): out.append((x, y, .7 + .4 * rnd.random(), 'rond', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    print(len(arbres()), 'arbres', len(plants()), 'plants', 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'centre', zone(*CENTRE), [zone(*m) for m in MATS])
