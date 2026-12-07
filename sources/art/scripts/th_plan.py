"""Thriller Bark — plan de masse et plan de production (île 34 de la production, 32e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/thriller_bark.json. Sources (consultées le 06/12/2026) : Sportskeeda Wiki, « Thriller Bark in One
Piece » et « Florian Triangle One Piece ».
  [C] « le plus grand navire pirate du monde », ancienne île de West Blue, dans le Triangle de Florian (brouillard épais qui cache
      le soleil, Paradise, entre Water 7 et l'île des Hommes-Poissons).
  [C] grand mur extérieur qui entoure l'île, avec une porte qui s'ouvre et se ferme ; à l'intérieur, vieux mur de pierre en ruine
      à tours, le long d'une douve.
  [C] manoir de style gothique entouré d'une forêt morte ; la grande tour centrale est le mât du navire (« Mast Mansion ») ; un
      pont relie la tour au manoir ; quatre chaînes relient le mur extérieur au mât.
  [C] la forêt morte couvre la majeure partie de l'île ; cimetière au-delà de la forêt.
  [I] emplacements, formes, couleurs ; la porte est une simple double porte (la forme de bouche n'est pas reprise) ; tombes sans
      croix ni symbole ; brouillard rendu par une palette grise, pas par un effet.
Exclus : personnages, zombies, emblèmes, navires identifiables (aucune proue, aucune figure), symboles religieux, inscriptions.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Thriller Bark'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

ENCEINTE = (1.0, -1.0, 12.5)          # [C] mur intérieur en ruine à tours ; centre et rayon [I]
DOUVE = (13.2, 15.2)                  # [C] douve le long du mur ; largeur [I]
MAT = (7.0, -3.0)                     # [C] tour-mât centrale ; décalée à l'est pour dégager le badge [I]
MANOIR = (-5.5, 1.5)                  # [C] manoir gothique ; place [I]
CIMETIERE = (15.0, -18.0, 6.0)        # [C] cimetière au-delà de la forêt ; place [I]
PORTE_A = D(115)                      # [C] porte du mur extérieur ; orientation [I]
CHAINES = [D(-60), D(30), D(120), D(190)]   # [C] quatre chaînes mur extérieur → mât ; angles [I]
PONT_DOUVE = D(115)                   # [I] pont sur la douve dans l'axe de la porte


def _dc(x, y): return math.hypot(x - ENCEINTE[0], y - ENCEINTE[1])


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.2 + .35 * math.sin(x * .3 + .4) * math.cos(y * .27) + .2 * math.sin(x * .7 - y * .5)
    d = _dc(x, y)
    if DOUVE[0] < d < DOUVE[1] and angd(math.atan2(y - ENCEINTE[1], x - ENCEINTE[0]), PONT_DOUVE) > .09:
        k = min(d - DOUVE[0], DOUVE[1] - d); u = ss(0, .35, k)                          # douve : sous z=0, l'eau du jeu la remplit
        h = h * (1 - u) - .6 * u
    if d < ENCEINTE[2] - .5: h = 1.5 + .15 * math.sin(x * .5) * math.cos(y * .4)            # cour intérieure plane
    k = ss(.9, .985, q)                                                                      # flanc de coque : rive raide [C navire ; I]
    if q < .985: return h * (1 - k) + .9 * k
    return .9 + (-1.8 - .9) * ss(.985, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    d = _dc(x, y)
    if q > .94: return 'rempart'
    if DOUVE[0] < d < DOUVE[1]: return 'pont' if angd(math.atan2(y - ENCEINTE[1], x - ENCEINTE[0]), PONT_DOUVE) <= .09 else 'douve'
    if ENCEINTE[2] - .6 <= d <= DOUVE[0]: return 'mur'
    if d < ENCEINTE[2] - .6: return 'cour'
    if math.hypot(x - CIMETIERE[0], y - CIMETIERE[1]) < CIMETIERE[2]: return 'cimetiere'
    if angd(th, PORTE_A) < .2 and q > .8: return 'entree'
    return 'foret'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('cour', 'foret', 'entree'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - MAT[0], y - MAT[1]) < 3.4 or math.hypot(x - MANOIR[0], y - MANOIR[1]) < 5.2: return True
    if _pont_mat(x, y) < 1.2: return True
    return False


def _pont_mat(x, y):
    ax, ay = MANOIR; bx, by = MAT; vx, vy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(x - ax - vx * t, y - ay - vy * t)


def batiments(seed=3434):
    """[C?] dépendances du manoir (salle de bal, laboratoire) dans la cour ; [I] maisons abandonnées dans la forêt, loges de gardien"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ == 'foret' and rnd.random() < .993: continue
        t = {'cour': 'dependance', 'foret': 'masure', 'entree': 'loge'}.get(z_)
        if t is None: continue
        s = {'dependance': .9, 'masure': .6, 'loge': .6}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .45 for px, py, ps in pris): continue
        pris.append((x, y, s))
        lv = 1 if z_ == 'cour' and _dc(x, y) < 8 else (2 if z_ in ('cour', 'entree') else 3)
        ang = round(math.atan2(ENCEINTE[1] - y, ENCEINTE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .5), niveau=lv, zone=z_))
    return out


def arbres(seed=3404):
    """[C] forêt morte : arbres sans feuilles, troncs tordus ; quelques souches"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(12000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('foret', 'cour', 'cimetiere'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if obstacle(x, y) and z_ != 'cimetiere': continue
        p = {'foret': .135, 'cour': .015, 'cimetiere': .02}[z_]
        if rnd.random() < p: out.append((x, y, .9 + .6 * rnd.random(), 'mort' if rnd.random() < .8 else 'calcine', 1))
    return out


def tombes(seed=3414):
    """[C] cimetière ; [I] stèles arrondies et dalles sans croix ni symbole, en rangées"""
    rnd = random.Random(seed); cx, cy, cr = CIMETIERE; out = []
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = cx + i * .85 + rnd.uniform(-.12, .12), cy + j * .95 + rnd.uniform(-.12, .12)
            if math.hypot(x - cx, y - cy) < cr - .7 and zone(x, y) == 'cimetiere' and rnd.random() < .7:
                out.append((x, y, rnd.uniform(-.25, .25), rnd.choice(('stele', 'stele', 'dalle', 'obelisque'))))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', len(tombes()), 'tombes')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'mat', zone(*MAT), 'manoir', zone(*MANOIR), 'cim', zone(*CIMETIERE[:2]),
          'porte', zone(*at_coast(PORTE_A, .9)), [zone(*at_coast(a, .96)) for a in CHAINES])
