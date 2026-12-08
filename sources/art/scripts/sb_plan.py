"""Archipel des Sabaody — plan de masse et plan de production (île 18, procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/sabaody.json. Source (consultée le 06/12/2026) : One Piece Wiki « Sabaody Archipelago ».
  [C] forêt de mangroves géantes sortie de l'océan, pas une vraie île ; 79 arbres Yarukiman (les plus grandes mangroves du monde),
      chacun est un « grove » numéroté où l'on vit ; ponts construits entre les racines ; bulles produites par les arbres, tout
      fonctionne avec les bulles (chambres d'hôtel en bulles, Bon Chari) ; quartiers : 1-29 zone de non-droit, 30-39 parc
      Sabaody (grande roue, tour de chute, montagnes russes ; Sabao Dome au 33), 40-49 zone touristique, 50-59 zone portuaire,
      60-69 base de la Marine (grove 66), 70-79 hôtels ; maison des ventes aux enchères au grove 1 ; enduit (coating) des navires
      avec la résine des arbres ; dernière île de Paradise, près de la Red Line.
  [C?] numéros des groves peints en grand sur les arbres (de mémoire).
  [I] réduction des 79 groves à 8 groves représentatifs ; positions, formes, hauteurs, maisons, ponts de planches.
Exclus : personnages, Dragons Célestes, Poissons volants, emblème de la Marine, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Archipel des Sabaody'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

# grove : numéro, centre x, y, rayon du plateau, quartier, niveau des maisons [C : numéros et quartiers ; positions I]
GROVES = [
    (1, -15.0, -5.0, 7.9, 'encheres', 1),
    (13, -6.5, -19.0, 6.7, 'sans_loi', 1),
    (24, -20.0, 8.5, 5.8, 'sans_loi', 3),
    (33, 14.0, -12.5, 8.6, 'parc', 1),
    (44, 2.5, 1.5, 7.7, 'touristique', 1),
    (55, 13.0, 15.0, 7.4, 'port', 2),
    (66, -11.0, 18.5, 6.7, 'marine', 4),
    (73, 21.0, 1.5, 5.8, 'hotels', 2),
]
ZH = 1.25                        # [I] altitude des plateaux de racines
PONTS = [(1, 13), (1, 44), (1, 24), (13, 44), (44, 33), (44, 55), (44, 73), (33, 73), (55, 66), (66, 24), (44, 66), (73, 55)]   # [C : ponts entre les racines ; tracé I]
PORT_A = D(70)                   # [I] quais du grove 55 vers la mer


def grove(n): return [g for g in GROVES if g[0] == n][0]


def tronc(g):
    """[I] arbre au bord nord du plateau, pour laisser voir la ville du sud (vue du jeu)"""
    n, x, y, r, q, lv = g; return (x + .15 * r, y - .52 * r) if n != 33 else (x - .45 * r, y - .55 * r)


def grove_d(x, y):
    """distance normalisée au plateau le plus proche (<1 dedans) et ce grove"""
    best = (9, None)
    for g in GROVES:
        n, gx, gy, r, q, lv = g; w = 1 + .07 * math.sin(math.atan2(y - gy, x - gx) * 5 + n)
        k = math.hypot(x - gx, y - gy) / (r * w)
        if k < best[0]: best = (k, g)
    return best


def pont_d(x, y):
    m = 9
    for a, b in PONTS:
        _, ax, ay, *_ = grove(a); _, bx, by, *_ = grove(b); dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy)
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L / L)); m = min(m, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return m


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    k, g = grove_d(x, y)
    h = -.55 + .12 * math.sin(x * .7 + y * .4)                                  # fond de lagune sous l'eau
    if k < 1.2: h = h + (ZH + .55) * (1 - ss(.94, 1.16, k))                   # plateau de racines
    if q > .96: h = h + (-1.8 - h) * ss(.96, 1, q)
    return h


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    k, g = grove_d(x, y)
    if k < .96:
        tx, ty = tronc(g)
        if math.hypot(x - tx, y - ty) < 2.1: return 'tronc'
        return g[4]
    if k < 1.12: return 'racines'
    if pont_d(x, y) < .8: return 'pont'
    return 'lagune'


def obstacle(x, y, g):
    tx, ty = tronc(g); n, gx, gy, r, q, lv = g
    if math.hypot(x - tx, y - ty) < 3.0: return True
    if math.hypot(x - gx, y - gy) > r * .86: return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: return True
    if q == 'parc' and math.hypot(x - (gx + 2.5), y - (gy + 1.0)) < 4.6: return True    # grande roue, dôme, montagnes russes
    if q == 'encheres' and math.hypot(x - gx, y - (gy + 1.2)) < 3.2: return True       # maison des ventes
    if q == 'marine' and math.hypot(x - gx, y - gy) < 2.8: return True
    if q == 'port' and math.hypot(x - (gx + 2.0), y - (gy + 1.2)) < 3.4: return True    # cales d'enduit
    for a, b in PONTS:                                                                  # arrivées des ponts libres
        if g[0] in (a, b):
            o = grove(b if g[0] == a else a); ang = math.atan2(o[2] - gy, o[1] - gx)
            px, py = gx + math.cos(ang) * r, gy + math.sin(ang) * r
            if math.hypot(x - px, y - py) < 1.6: return True
    return False


TYPES = {'encheres': 'maison', 'sans_loi': 'taverne', 'touristique': 'boutique', 'port': 'atelier', 'marine': 'caserne', 'hotels': 'hotel', 'parc': 'stand'}


def batiments(seed=1818):
    rnd = random.Random(seed); out = []; pris = []
    for g in GROVES:
        n, gx, gy, r, q, lv = g
        for essai in range(3000):
            a = rnd.uniform(0, TAU); d = r * math.sqrt(rnd.random()); x, y = gx + math.cos(a) * d, gy + math.sin(a) * d
            t = TYPES[q]; s = {'hotel': 1.0, 'caserne': .95, 'atelier': .9, 'stand': .5}.get(t, .55 + .15 * rnd.random())
            if obstacle(x, y, g) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s, g) for b in (0, 1.57, 3.14, 4.71)): continue
            if any(math.hypot(x - px, y - py) < s + ps + .18 for px, py, ps in pris): continue
            pris.append((x, y, s))
            niv = lv
            if lv == 1 and d > r * .62 and rnd.random() < .5: niv = 2 if rnd.random() < .5 else 3     # [I] le bord des groves se construit aux niveaux 2 et 3
            if lv == 2 and rnd.random() < .25: niv = 3
            out.append(dict(x=x, y=y, ang=math.atan2(gy - y, gx - x) + math.pi + rnd.uniform(-.3, .3), w=2 * s * .9, d=2 * s * .75, type=t,
                            etages=1 + (rnd.random() < .45) + (t == 'hotel'), niveau=niv, zone=q, grove=n))
    return out


def arbres(seed=81):
    """[I] petites mangroves de la lagune et palmiers des bords de grove"""
    rnd = random.Random(seed); out = []
    for k in range(5000):
        x, y = rnd.uniform(-31, 31), rnd.uniform(-31, 31); z_ = zone(x, y); r, th, q = pol(x, y)
        if z_ == 'lagune' and q < .93 and rnd.random() < .02: out.append((x, y, .8 + .5 * rnd.random(), 'mangrove', 1))
        elif z_ == 'racines' and rnd.random() < .04: out.append((x, y, .7 + .3 * rnd.random(), 'palmier', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), [(g[0], zone(*g[1:3])) for g in GROVES])
