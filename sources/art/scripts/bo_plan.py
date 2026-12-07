"""Archipel des Boin — plan de masse et plan de production (île 48 de la production, 47e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/archipel_des_boin.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki, « Boin Archipelago in One Piece ».
  [C] groupe d'îles de Paradise dont les îles ressemblent à des fleurs ; plantes énormes et étranges (« Pop Greens »), plantes
      mangeuses d'hommes ; forêt de la Gourmandise (Bōshoku no Mori) avec une rivière de ramen, des pruniers et des tiges de maïs ;
      insectes énormes (non représentés) ; un seul habitant humain.
  [I] cinq îles en forme de fleur (une grande au centre, quatre petites), canaux entre elles ; plantes géantes en bulbe à
      mâchoires, fleurs géantes, maïs géant, pruniers ; la rivière couleur bouillon dans la forêt ; la cabane de l'habitant,
      abris abandonnés et plateformes de guet ; une fleur géante au cœur de l'île centrale (monument, niveau 4).
Exclus : personnages, animaux et insectes, emblèmes, inscriptions.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Archipel des Boin'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

FLEURS = [(0.0, 1.5, 17.0, 6, math.pi / 2), (-20.0, -13.0, 6.5, 5, .3), (19.5, -13.0, 6.5, 5, 1.1), (19.0, 15.0, 6.0, 5, .7), (-19.0, 15.0, 6.0, 5, 2.0)]   # (x, y, r, pétales, phase) [C : îles en forme de fleur]
COEUR = (0.0, 0.5)               # [I] fleur géante au cœur de l'île centrale (niveau 4)
CABANE = (6.5, 7.0)              # [C : un seul habitant] cabane [I]
RIVIERE = [(-13.5, -6.0), (-9.0, -4.0), (-6.5, 0.5), (-8.5, 5.0), (-6.0, 10.0), (-3.5, 16.0)]   # [C : rivière de ramen] tracé [I]
FORET = (-8.0, 3.0, 7.5)         # [C] forêt de la Gourmandise (centre, rayon) [I]


def _fleur(x, y):
    best = (9, -1)
    for k, (cx, cy, r, n, ph) in enumerate(FLEURS):
        a = math.atan2(y - cy, x - cx); rr = r * (.72 + .28 * abs(math.cos((a - ph) * n / 2)))
        d = math.hypot(x - cx, y - cy) / rr
        if d < best[0]: best = (d, k)
    return best


def dist_riviere(x, y):
    best = 99
    for (ax, ay), (bx, by) in zip(RIVIERE, RIVIERE[1:]):
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    d, k = _fleur(x, y)
    cote = ss(.99, .9, q)
    if d < 1:
        h = .6 + (2.2 if k == 0 else 1.4) * ss(1, .35, d) + .3 * math.sin(x * .8) * math.cos(y * .7)
        if k == 0: h -= (h - .4) * ss(1.6, .5, dist_riviere(x, y))             # lit de la rivière en pente douce (au-dessus de la mer)
        return h * cote + (-.4) * (1 - cote)
    return -.3 - 1.0 * ss(1, 1.4, d)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    d, k = _fleur(x, y)
    if d >= 1 or height(x, y) < 0: return 'canal'
    if d > .86: return 'berge'
    if k == 0 and dist_riviere(x, y) < 1.0: return 'riviere'
    if k == 0 and math.hypot(x - FORET[0], y - FORET[1]) < FORET[2]: return 'foret'
    if math.hypot(x - COEUR[0], y - COEUR[1]) < 3.2: return 'coeur'
    return 'prairie'


def obstacle(x, y):
    if zone(x, y) not in ('prairie', 'foret'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - COEUR[0], y - COEUR[1]) < 4.0 or dist_riviere(x, y) < 1.8: return True
    return False


def batiments(seed=4848):
    """[C : un seul habitant] sa cabane ; [I] abris abandonnés et plateformes de guet dans les arbres"""
    rnd = random.Random(seed); out = [dict(x=CABANE[0], y=CABANE[1], ang=math.pi, w=2.0, d=1.6, type='cabane', etages=1, niveau=1, zone='prairie')]
    pris = [(CABANE[0], CABANE[1], 1.2)]
    for essai in range(9000):
        k = rnd.randrange(len(FLEURS)); cx, cy, r, n, ph = FLEURS[k]
        a = rnd.uniform(0, 6.28); dd = r * rnd.uniform(.25, .7); x, y = cx + math.cos(a) * dd, cy + math.sin(a) * dd
        t = 'guet' if rnd.random() < .4 else 'abri'
        s = {'guet': .55, 'abri': .6}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + 1.2 for px, py, ps in pris): continue
        pris.append((x, y, s)); dm = math.hypot(x - CABANE[0], y - CABANE[1])
        lv = 1 if dm < 9 else (2 if k == 0 else 3)
        out.append(dict(x=x, y=y, ang=rnd.uniform(0, 6.28), w=2 * s, d=2 * s * .8, type=t, etages=1, niveau=lv, zone=zone(x, y)))
        if len(out) >= 18: break
    return out


def arbres(seed=4804):
    """[C] plantes géantes et étranges, pruniers et maïs de la forêt de la Gourmandise ; [I] fleurs géantes, plantes en bulbe à
    mâchoires, arbres de jungle"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(10000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
        z_ = zone(x, y)
        if z_ not in ('prairie', 'foret', 'berge'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .5 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - COEUR[0], y - COEUR[1]) < 3.8 or dist_riviere(x, y) < 1.3: continue
        p = rnd.random()
        if z_ == 'foret':
            if p < .13: out.append((x, y, .8 + .5 * rnd.random(), rnd.choice(("prunier", 'mais', 'mais', 'jungle')), 1))
        elif z_ == 'berge':
            if p < .03: out.append((x, y, .6 + .4 * rnd.random(), 'fleur', 1))
        elif p < .09:
            out.append((x, y, .8 + .6 * rnd.random(), rnd.choice(('fleur', 'fleur', 'bulbe', 'jungle', 'pop')), 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'coeur', zone(*COEUR), 'cabane', zone(*CABANE), [zone(*f[:2]) for f in FLEURS])
