"""Dressrosa — plan de masse et plan de production (île 22, procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/dressrosa.json. Source (consultée le 06/12/2026) : One Piece Wiki « Dressrosa ».
  [C] île luxueuse d'inspiration espagnole ; énormes formations rocheuses le long des bords, ports entre elles ; plateau du Roi,
      immense repère en forme de couronne au milieu de l'île, palais royal au sommet (bâtiment de cinq étages sur une tour-enceinte
      de trois étages), maison des Jouets à sa base (comme des blocs de construction géants, quatre entrées) ; colline des Fleurs
      à côté, couverte de tournesols ; Acacia au sud-ouest, port et Colisée de la Corrida, plus grand bâtiment de l'île ; Sebio au sud,
      port ; Primula au nord-ouest ; Carta à l'est, ville-forêt avec port, en grande partie en ruines, maison sur une colline fleurie ;
      pont de fer au nord vers Green Bit ; bâtiments colorés et extravagants, motifs ondulés, toits en damier.
  [I] état choisi : avant la transformation de Pica (plateau d'origine, palais au sommet) ; positions exactes, tailles, nombre de
      maisons ; usine SMILE non montrée (souterraine à cette époque).
Exclus : personnages, jouets vivants, nains, emblème des Donquixote, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Dressrosa'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

PLATEAU = (3.0, 1.5, 6.0, 9.0)          # [C : plateau du Roi en couronne au milieu] centre, rayon, hauteur [I]
FLEURS = (-7.5, -4.0, 4.2)               # [C : colline des Fleurs à côté, tournesols]
COLISEE = (-15.0, 12.5, 5.2)             # [C : Colisée de la Corrida à Acacia, sud-ouest]
CARTA = (20.0, -2.0)                     # [C : Carta à l'est, ruines, maison sur colline fleurie]
PORTS = {'acacia': D(130), 'sebio': D(88), 'carta': D(2), 'primula': D(-140)}   # [C : ports entre les rochers ; angles I]
PONT_A = D(-90)                          # [C : pont de fer au nord vers Green Bit]
VILLES = {'acacia': (-14.0, 19.0), 'sebio': (4.0, 20.0), 'primula': (-16.0, -13.0), 'carta': (19.0, -2.0), 'centre': (2.0, 11.0)}


def rocher(th, q):
    """[C : énormes formations rocheuses le long des bords] hauteur des rochers de bord (0 hors rochers)"""
    if q < .84: return 0
    if min(angd(th, a) for a in list(PORTS.values()) + [PONT_A]) < .3: return 0
    k = ss(.84, .92, q) * (1 - ss(.97, 1.0, q))
    return k * (4.0 + 3.0 * abs(math.sin(th * 7 + 1)) + 1.5 * math.sin(th * 19))


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.1 + .35 * math.sin(x * .19 + 2) * math.cos(y * .21) + .2 * math.sin(x * .45 + y * .3)
    dp = math.hypot(x - PLATEAU[0], y - PLATEAU[1])
    if dp < PLATEAU[2]: return 1.0 + PLATEAU[3]                                         # plateau à flancs droits
    df = math.hypot(x - FLEURS[0], y - FLEURS[1])
    h += 2.6 * (1 - ss(FLEURS[2] * .4, FLEURS[2] + 2.5, df))
    dc = math.hypot(x - CARTA[0] - 2, y - CARTA[1] + 3)
    h += 1.8 * (1 - ss(1, 5, dc))
    h += rocher(th, q)
    port = min(angd(th, a) for a in PORTS.values()) < .2 or angd(th, PONT_A) < .12
    k = ss(.88, .985, q) if not port else ss(.92, .99, q); edge = .25 if port else -.4
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    for n, a in PORTS.items():
        if angd(th, a) < .2 and q > .86: return 'port'
    if rocher(th, q) > 1.2: return 'rochers'
    if q > .92: return 'plage'
    if math.hypot(x - PLATEAU[0], y - PLATEAU[1]) < PLATEAU[2] + .2: return 'plateau'
    if math.hypot(x - FLEURS[0], y - FLEURS[1]) < FLEURS[2]: return 'fleurs'
    if math.hypot(x - COLISEE[0], y - COLISEE[1]) < COLISEE[2] + .5: return 'colisee'
    if math.hypot(x - CARTA[0], y - CARTA[1]) < 7.5: return 'carta'
    if math.hypot(x - PLATEAU[0], y - PLATEAU[1]) < PLATEAU[2] + 2.6: return 'parvis'
    return 'ville'


def rue_d(x, y):
    """[I] avenues rayonnant du plateau vers les ports, rocade"""
    a = math.atan2(y - PLATEAU[1], x - PLATEAU[0]); d = math.hypot(x - PLATEAU[0], y - PLATEAU[1])
    ray = min(angd(a, b) for b in list(PORTS.values()) + [PONT_A]) * d
    ring = abs(d - 15.0)
    return min(ray, ring)


def quartier(x, y):
    best, nb = 99, None
    for n, (vx, vy) in VILLES.items():
        d = math.hypot(x - vx, y - vy)
        if d < best: best, nb = d, n
    return nb, best


def obstacle(x, y):
    if zone(x, y) not in ('ville', 'carta', 'port'): return True
    if rue_d(x, y) < 1.0 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: return True
    if math.hypot(x - CARTA[0] - 2, y - CARTA[1] + 3) < 2.0: return True
    return False


def batiments(seed=2222):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(16000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        s = .6 + .22 * rnd.random(); t = 'ruine' if z_ == 'carta' and rnd.random() < .6 else 'maison'
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .42 for px, py, ps in pris): continue
        if z_ == 'carta' and rnd.random() < .5: continue
        pris.append((x, y, s)); n, dq = quartier(x, y)
        dp = math.hypot(x - PLATEAU[0], y - PLATEAU[1])
        lv = 1 if (dp < 14 or (n in ('acacia', 'sebio') and dq < 8)) else (2 if dp < 20 or dq < 10 else 3)
        if z_ == 'carta': lv = 3 if t == 'maison' else 1
        ang = math.atan2(PLATEAU[1] - y, PLATEAU[0] - x) + math.pi + rnd.uniform(-.2, .2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .85, d=2 * s * .72, type=t, etages=1 + rnd.randrange(3), niveau=lv, zone=z_, quartier=n))
    return out


def arbres(seed=222):
    """[I] orangers et palmiers des places, forêt de Carta [C : ville-forêt]"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(8000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ not in ('ville', 'carta', 'plage', 'parvis') or rue_d(x, y) < 1.0: continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .35 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: continue
        p = {'ville': .02, 'carta': .3, 'plage': .02, 'parvis': .03}[z_]
        if rnd.random() < p: out.append((x, y, .7 + .4 * rnd.random(), 'palmier' if z_ == 'plage' or rnd.random() < .3 else 'oranger', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'colisee', zone(*COLISEE[:2]), 'fleurs', zone(*FLEURS[:2]), 'carta', zone(*CARTA))
